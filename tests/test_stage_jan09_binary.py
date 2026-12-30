import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(os.name != "posix" or not shutil.which("bash"), reason="requires Bash on Unix")
def test_stage_binary_with_cdpath_set(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy2(ROOT / "scripts" / "stage-jan09-binary.sh", scripts)
    source = tmp_path / "extracted" / "bitcoin"
    source.mkdir(parents=True)
    binary = b"fixture for the staging script"
    (source / "bitcoin.exe").write_bytes(binary)

    (tmp_path / "python").symlink_to(sys.executable)
    path = os.environ.get("PATH", os.defpath)
    result = subprocess.run(
        ["bash", "scripts/stage-jan09-binary.sh"],
        cwd=tmp_path,
        env={**os.environ, "CDPATH": ".", "PATH": f"{tmp_path}{os.pathsep}{path}"},
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    staged = tmp_path / "r3-stage"
    assert (staged / "bitcoin.exe").read_bytes() == binary
    assert (staged / "SHA256SUMS").read_text(encoding="utf-8") == (
        f"{hashlib.sha256(binary).hexdigest()}  bitcoin.exe\n"
    )
