# Contributing

Thanks for your interest in the Original Bitcoin Laboratory. This is an **experimental research and
teaching artifact — not money** (see [`derivatives/netnode/SECURITY.md`](derivatives/netnode/SECURITY.md)).
Contributions that improve fidelity, reproducibility, tests, or documentation are welcome.

## Reporting issues and asking questions

Open an issue on the repository: <https://github.com/original-bitcoin-laboratory/genesis/issues>.
For anything that looks like a correctness or robustness problem, please include the exact command,
the chain (`nov08x` / `jan09x` / `bitcoin`), and enough detail to reproduce. Because nothing of value is at stake,
disclosure can be public.

## Development setup and tests

From the repository root, create and activate a Python 3.10+ virtual environment. Install the test
and reference dependencies in that environment. [Setup instructions](README.md#reproduce-the-executable-reconstruction)

```bash
python -m pip install -e ".[test,refs]"
```

- **Python node and P2P:** Run `python -m pytest -q` from `derivatives/netnode/` and again from
  `derivatives/p2p/`. Each suite runs with its own local imports.
- **Rust node:** Install the stable Rust toolchain, then run `cargo test` from
  `derivatives/validator-rs/`.
- **Whole lab:** From the repository root, `python scripts/reproduce.py` runs the Python suites, the
  conformance surface, and the artifact regeneration. Add `--rust` to run the Rust suite as well.
  A change should keep `python scripts/reproduce.py --rust` green.

## Pull requests

1. Branch from `main` and keep changes focused.
2. Add or update tests for any behavior change; a **fidelity** change must cite a `file:line` witness
   in the primary source or the conformance documentation.
3. Do not add the 2010-era *consensus* guardrails (overflow/size/script limits): the point is the
   undrifted origin, which stays defensible only because it is valueless (the running nodes add
   *operational* hardening instead). Fidelity fixes, tests, docs, and tooling are in scope.
4. Ensure `python scripts/reproduce.py --rust` passes (the Python lab plus the Rust suite), then open
   the PR describing what changed and the evidence for it.

## Scope

This project reconstructs the earliest Bitcoin as a runnable, verifiable artifact. It is not a
currency, a wallet for anything of value, or a production node, and contributions should preserve that
framing.
