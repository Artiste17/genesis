import hashlib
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
