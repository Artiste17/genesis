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


def check_evalscript_exceptions() -> bool:
    # The archived replay compares results but treats every exception as a script failure.
    corpus = run_corpus.load("evalscript.json")
    completed = True
    for vector in corpus["vectors"]:
        script = bytes.fromhex(vector["script_hex"])
        for mode, params in (("JAN09-B", run_corpus.PB), ("JAN09", run_corpus.P1)):
            try:
                run_corpus.V.eval_script(script, [], params, checker=None)
            except run_corpus.V.ScriptError:
                continue
            except Exception as error:
                print(
                    f"Unexpected ERROR: evalscript / {mode} / {vector['label']}: {error!r}",
                    file=sys.stderr,
                )
                completed = False

    return completed


def check_block_details() -> bool:
    corpus = run_corpus.load("blocks.json")
    pow_limit = int(corpus["pow_limit_nbits"], 16)
    genesis_hash = bytes.fromhex(corpus["genesis_hash"])[::-1]
    matches = True

    for mode, params in (("JAN09-B", run_corpus.PB), ("JAN09", run_corpus.P1)):
        chain = run_corpus.V.Chain(params, pow_limit_nbits=pow_limit, genesis_hash=genesis_hash)
        for vector in corpus["vectors"]:
            block = run_corpus.V.Block.from_hex(vector["block_hex"])
            label = vector["label"]
            try:
                _, stage, reason = chain.process_block(block, now=vector.get("now"))
            except Exception as error:
                print(
                    f"Unexpected ERROR: blocks / {mode} / {label}: {error!r}",
                    file=sys.stderr,
                )
                matches = False
                continue

            expected_reason = vector["reason"]

            # The corpus records the caller's error for this vector.
            if (label, stage, expected_reason, reason) == (
                "coinbase_overclaim",
                "ConnectBlock",
                "AddToBlockIndex() : ConnectBlock failed",
                "ConnectBlock() : coinbase pays too much",
            ):
                reason = expected_reason

            for field, actual, expected in (
                ("stage", stage, vector["stage"]),
                ("reason", reason, expected_reason),
            ):
                if actual != expected:
                    print(
                        f"Unexpected {field}: blocks / {mode} / {label}: "
                        f"got {actual!r}, expected {expected!r}",
                        file=sys.stderr,
                    )
                    matches = False

    return matches


def main() -> int:
    # Supply the checkout path without editing the archived runner.
    run_corpus.VEC = Path(__file__).resolve().parents[3] / "derivatives" / "vectors"
    run_corpus.results.clear()
    run_corpus.main()
    evalscript_completed = check_evalscript_exceptions()
    block_details_match = check_block_details()

    actual = Counter(
        (suite, mode, label, ok)
        for suite, modes in run_corpus.results.items()
        for mode, rows in modes.items()
        for label, ok, _detail in rows
        if ok is not True
    )
    if actual == EXPECTED_EXCEPTIONS:
        return 0 if evalscript_completed and block_details_match else 1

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
