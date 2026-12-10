"""Run the archived corpus replay with vectors from this checkout."""

from pathlib import Path

import run_corpus


def main():
    # Supply the checkout path without editing the archived runner.
    run_corpus.VEC = Path(__file__).resolve().parents[3] / "derivatives" / "vectors"
    run_corpus.main()


if __name__ == "__main__":
    main()
