"""Run the archived corpus replay with vectors from this checkout."""

from collections import Counter
from pathlib import Path
import sys

import run_corpus


EXPECTED_EXCEPTIONS = Counter([
    ("evalscript", "JAN09-B", "bignum_add", False),
    ("checksig", "JAN09", "der_trailing_byte", None),
    ("checksig", "JAN09", "der_long_form_length", None),
    ("checksig", "JAN09", "der_r_extra_leading_zero", None),
    ("checksig", "JAN09", "der_negative_r", None),
])


def main() -> int:
    # Supply the checkout path without editing the archived runner.
    run_corpus.VEC = Path(__file__).resolve().parents[3] / "derivatives" / "vectors"
    run_corpus.results.clear()
    run_corpus.main()

    actual = Counter(
        (suite, mode, label, ok)
        for suite, modes in run_corpus.results.items()
        for mode, rows in modes.items()
        for label, ok, _detail in rows
        if ok is not True
    )
    if actual == EXPECTED_EXCEPTIONS:
        return 0

    for kind, cases in (
        ("Unexpected", actual - EXPECTED_EXCEPTIONS),
        ("Missing expected", EXPECTED_EXCEPTIONS - actual),
    ):
        for (suite, mode, label, ok), count in cases.items():
            verdict = "N/A" if ok is None else "DIFFER"
            print(f"{kind} {verdict}: {suite} / {mode} / {label} ({count})", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
