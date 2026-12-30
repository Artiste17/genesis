import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


VERIFY = Path(__file__).resolve().parents[1] / "verify"


class AuditPublishedHashesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def run_script(self, name, *args, exit_code=0):
        result = subprocess.run(
            [sys.executable, str(VERIFY / name), *(str(arg) for arg in args)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return result.stdout

    def audit_fixture(self):
        docs = self.root / "docs"
        artifacts = self.root / "artifacts"
        docs.mkdir()
        artifacts.mkdir()
        fixture = b"synthetic artifact for the hash audit\n"
        (artifacts / "fixture.bin").write_bytes(fixture)
        return docs, artifacts, hashlib.sha256(fixture).hexdigest()

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX named pipes")
    def test_hash_audit_skips_named_pipes(self):
        docs, artifacts, digest = self.audit_fixture()
        (docs / "hashes.md").write_text(digest, encoding="utf-8")
        command = [
            sys.executable, str(VERIFY / "audit_published_hashes.py"),
            str(docs), "--artifacts", str(artifacts),
        ]

        for pipe in (artifacts / "input.bin", docs / "notes.md"):
            with self.subTest(pipe=pipe.name):
                os.mkfifo(pipe)
                try:
                    result = subprocess.run(
                        command, cwd=self.root, capture_output=True, encoding="utf-8", timeout=5,
                    )
                finally:
                    pipe.unlink()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertRegex(result.stdout, r"CONFIRMED against a local artifact\s*:\s*1\n")
                self.assertIn("no near-misses", result.stdout)

    def test_hash_audit_reports_unreadable_inputs(self):
        docs, artifacts, digest = self.audit_fixture()
        (docs / "hashes.md").write_text(digest, encoding="utf-8")
        broken_inputs = (docs / "missing-document.md", artifacts / "missing-artifact.bin")
        try:
            for path in broken_inputs:
                path.symlink_to(self.root / "missing-target")
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"cannot create symbolic links: {error}")

        result = subprocess.run(
            [sys.executable, str(VERIFY / "audit_published_hashes.py"),
             str(docs), "--artifacts", str(artifacts)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("audit incomplete", result.stderr)
        for path in broken_inputs:
            self.assertIn(path.name, result.stderr)
        self.assertNotIn("no near-misses", result.stdout)

    def test_hash_audit_confirms_sha256_independent_of_case(self):
        docs, artifacts, digest = self.audit_fixture()
        uppercase = digest.upper()
        mixed = digest[:32].upper() + digest[32:]
        for spelling, hashes in [
            ("uppercase", uppercase),
            ("mixed", mixed),
            ("all spellings", f"{digest}\n{uppercase}\n{mixed}"),
        ]:
            with self.subTest(spelling=spelling):
                (docs / "hashes.md").write_text(hashes, encoding="utf-8")
                log = self.run_script("audit_published_hashes.py", docs, "--artifacts", artifacts)
                self.assertIn("1 distinct 64-hex strings", log)
                self.assertRegex(log, r"CONFIRMED against a local artifact\s+: 1")
                self.assertIn("no near-misses", log)

    def test_hash_audit_flags_single_digit_typos_at_any_position(self):
        docs, artifacts, digest = self.audit_fixture()
        for index in (0, 7, 32, 63):
            replacement = "1" if digest[index] == "0" else "0"
            typo = digest[:index] + replacement + digest[index + 1:]
            for spelling, displayed in [
                ("lowercase", typo),
                ("uppercase", typo.upper()),
                ("mixed", typo[:32].upper() + typo[32:]),
            ]:
                with self.subTest(index=index, spelling=spelling):
                    (docs / "hashes.md").write_text(displayed, encoding="utf-8")
                    log = self.run_script(
                        "audit_published_hashes.py", docs, "--artifacts", artifacts, exit_code=1,
                    )
                    self.assertIn("1 NEAR-MISS(ES)", log)
                    self.assertIn(f"one hex digit differs at position {index + 1}", log)
                    self.assertIn(typo, log)
                    self.assertIn(digest, log)

    def test_hash_audit_leaves_two_early_differences_unverified(self):
        docs, artifacts, digest = self.audit_fixture()
        typo = "".join("1" if digit == "0" else "0" for digit in digest[:2]) + digest[2:]
        (docs / "hashes.md").write_text(typo.upper(), encoding="utf-8")
        log = self.run_script("audit_published_hashes.py", docs, "--artifacts", artifacts)
        self.assertRegex(log, r"no local artifact to check against\s+: 1")
        self.assertIn("no near-misses", log)

    def test_hash_audit_fails_on_a_long_prefix_near_miss(self):
        docs, artifacts, digest = self.audit_fixture()
        typo = digest[:-2] + "".join("1" if digit == "0" else "0" for digit in digest[-2:])
        (docs / "hashes.html").write_text(f"<code>{typo}</code>", encoding="utf-8")
        log = self.run_script(
            "audit_published_hashes.py", docs, "--artifacts", artifacts, exit_code=1,
        )
        self.assertIn("1 NEAR-MISS(ES)", log)
        self.assertIn("shared prefix", log)
        self.assertIn(typo, log)
        self.assertIn(digest, log)

    def test_hash_audit_does_not_count_shared_leading_zeros(self):
        docs, artifacts, _ = self.audit_fixture()
        # A file whose sha256 starts with zeros, as a ground-hashed file does. Found by counting.
        counter = 0
        while True:
            fixture = f"leading-zero fixture {counter}\n".encode()
            digest = hashlib.sha256(fixture).hexdigest()
            if digest[:4] == "0000" and digest[4] != "0":
                break
            counter += 1
        (artifacts / "zeros.bin").write_bytes(fixture)

        def differs_after(keep):
            return digest[:keep] + "".join("1" if digit == "0" else "0" for digit in digest[keep:])

        # Four zeros and four more digits in common: only four count, so this is no near-miss.
        (docs / "hashes.md").write_text(differs_after(8), encoding="utf-8")
        log = self.run_script("audit_published_hashes.py", docs, "--artifacts", artifacts)
        self.assertIn("no near-misses", log)

        # Four zeros and eight more digits in common: eight count, so this is a near-miss.
        (docs / "hashes.md").write_text(differs_after(12), encoding="utf-8")
        log = self.run_script(
            "audit_published_hashes.py", docs, "--artifacts", artifacts, exit_code=1,
        )
        self.assertIn("1 NEAR-MISS(ES)", log)
        self.assertIn("shared prefix 8 chars", log)
