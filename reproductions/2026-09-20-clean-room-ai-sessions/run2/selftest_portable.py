"""Run the archived clean-room self-test with vectors from this checkout."""

import builtins
import os
from pathlib import Path
import runpy


ARCHIVED_CHECKSIG = "/home/claude/genesis/derivatives/vectors/checksig.json"


def main() -> int:
    selftest = Path(__file__).with_name("selftest.py")
    checksig = (
        Path(__file__).resolve().parents[3]
        / "derivatives"
        / "vectors"
        / "checksig.json"
    )

    source = selftest.read_text(encoding="utf-8")
    if source.count(ARCHIVED_CHECKSIG) != 1:
        raise RuntimeError(
            "Expected exactly one archived checksig.json path in selftest.py"
        )
    if not checksig.is_file():
        raise FileNotFoundError(f"Missing vector file: {checksig}")

    original_open = builtins.open

    def open_from_checkout(file, *args, **kwargs):
        if isinstance(file, (str, os.PathLike)) and os.fspath(file) == ARCHIVED_CHECKSIG:
            file = checksig
        return original_open(file, *args, **kwargs)

    builtins.open = open_from_checkout
    try:
        runpy.run_path(str(selftest), run_name="__main__")
    finally:
        builtins.open = original_open
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
