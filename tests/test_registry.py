import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_checksum_registry_is_jan09_pair_and_v013():
    data = json.loads((ROOT / "manifests" / "EXPECTED_CHECKSUMS.json").read_text())
    assert data["schema"] == 1
    by_profile = {}
    for a in data["artifacts"]:
        by_profile.setdefault(a["profile"], []).append(a["path"])
    assert sorted(by_profile) == ["OBL-JAN09", "OBL-V013"]
    assert len(by_profile["OBL-JAN09"]) == 2
    assert by_profile["OBL-V013"] == ["artifacts/v013/bitcoin-0.1.3.rar"]


def test_v013_matches_the_2009_sourceforge_row():
    # the size and MD5 SourceForge's file API published for bitcoin-0.1.3.rar (capture of 2009-11-28)
    data = json.loads((ROOT / "manifests" / "EXPECTED_CHECKSUMS.json").read_text())
    (v013,) = [a for a in data["artifacts"] if a["profile"] == "OBL-V013"]
    assert v013["expected"]["md5"] == "9a73e0826d5c069091600ca295c6d224"
    assert (ROOT / v013["path"]).stat().st_size == 2127418


def test_jan09_pair_has_published_sha256():
    data = json.loads((ROOT / "manifests" / "EXPECTED_CHECKSUMS.json").read_text())
    assert all("sha256" in a["expected"] for a in data["artifacts"])


def test_all_artifact_urls_use_https():
    data = json.loads((ROOT / "manifests" / "EXPECTED_CHECKSUMS.json").read_text())
    assert all(a["url"].startswith("https://") for a in data["artifacts"])

def test_provenance_manifest_matches():
    manifest = ROOT / "manifests" / "PROVENANCE_SHA256SUMS"
    raw = manifest.read_bytes()
    # sha256sum -c reads a CR as part of the filename, so a CRLF manifest fails for anyone checking it.
    assert b"\r" not in raw, "The provenance checksum manifest must use LF line endings"
    entries = raw.decode("utf-8").splitlines()
    assert entries, "The provenance checksum manifest is empty"

    listed = set()
    for entry in entries:
        expected, _, mode_and_path = entry.partition(" ")
        # sha256sum uses an asterisk for binary mode and a space for text mode.
        assert mode_and_path[:1] in ("*", " ") and len(mode_and_path) > 1, entry
        filename = mode_and_path[1:]
        actual = hashlib.sha256((ROOT / "provenance" / filename).read_bytes()).hexdigest()
        assert actual == expected.lower(), f"SHA-256 mismatch for {filename}"
        listed.add(filename)

    # Every provenance file is covered, so a file added without a hash cannot pass unnoticed.
    present = {path.name for path in (ROOT / "provenance").iterdir() if path.is_file()}
    assert listed == present, f"not in the manifest: {sorted(present - listed)}"
