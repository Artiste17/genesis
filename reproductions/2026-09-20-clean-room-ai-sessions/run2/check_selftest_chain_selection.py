"""Verify the OBL-C-0008 row printed by the portable clean-room self-test.

Run this script with Python from any working directory. Expectations come from
the archived self-test and REPORT-run2.md. This check is outside the archive.
"""

import os
from pathlib import Path
import re
import subprocess
import sys


HEADER = re.compile(r"rule +(?P<probe>probe) +(?P<jan09b>JAN09-B) +(?P<jan09>JAN09 \(v0\.1\))")
RULE = "chain selection (OBL-C-0008)"
PROBE = "height 122/work 262 against tip height 125/work 250"
EXPECTED = ("reorganise to the heavier branch", "keep the longer branch")


def check_chain_selection(output: str) -> None:
    lines = output.splitlines()
    header = HEADER.fullmatch(lines[0]) if lines else None
    if header is None:
        raise ValueError("the portable self-test table header is missing or out of order")

    probe_col, jan09b_col, jan09_col = (header.start(name) for name in ("probe", "jan09b", "jan09"))
    matches = [
        line for line in lines[1:]
        if line[:probe_col].strip() == RULE and line[probe_col:jan09b_col].strip() == PROBE
    ]
    if len(matches) != 1:
        raise ValueError(f"expected one {RULE} row for {PROBE}, found {len(matches)}")

    line = matches[0]
    # The archived formatter puts an optional bracketed note after the last column.
    observed = (line[jan09b_col:jan09_col].strip(), line[jan09_col:].partition("   [")[0].strip())
    if observed != EXPECTED:
        raise ValueError(
            f"{RULE} outcomes differ from the record.\n"
            f"  Expected JAN09-B {EXPECTED[0]!r}, JAN09 {EXPECTED[1]!r}\n"
            f"  Observed JAN09-B {observed[0]!r}, JAN09 {observed[1]!r}"
        )


def main() -> int:
    portable = Path(__file__).resolve().with_name("selftest_portable.py")
    result = subprocess.run(
        [sys.executable, str(portable)],
        stdout=subprocess.PIPE,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    if result.returncode:
        return result.returncode

    try:
        check_chain_selection(result.stdout)
    except ValueError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1

    print(f"PASS {RULE}: JAN09-B {EXPECTED[0]!r}, JAN09 {EXPECTED[1]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
