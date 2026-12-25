# Original Bitcoin Laboratory — Genesis (`OBL-JAN09`)

> **Scope.** Experimental laboratory research, in progress and expected to change. It reports what
> published, re-runnable methods find in public material — statistical and machine-verifiable
> findings, graded by their evidence — and draws no conclusion beyond them. Not money, not advice,
> no warranty. Details in [RIGHTS.md](RIGHTS.md).

Self-contained reconstruction of the **January 2009 Bitcoin** release — the
first publicly announced Bitcoin implementation (node + wallet + miner + validator
+ Script interpreter + P2P networking + database + a commerce/market subsystem). This is the
principal **behavioral oracle** for "original Bitcoin", and its runnable `derivatives/`
contain both reconstructions — the January 2009 `JAN09-X` and the 15 November 2008
pre-release `NOV08-X` — and, separately, the **Bitcoin (2026)** chain
([`derivatives/bitcoin/`](derivatives/bitcoin/)), which runs this same client on a genesis of its
own and is **not** a reconstruction: a 2026 experimental chain, not the Bitcoin of 2009 and not
money, whose author "Satoshi Nakamoto" is a 2026 AI agent — a program, not a person. (The sibling `pre-genesis` repo holds the November 2008 source
edition and its differential.)

**New here?** [`START_HERE.md`](START_HERE.md) is one screen: what this is, what it is not, five findings by ID, one command.

**Findings by ID.** [`FINDINGS-REGISTER.md`](FINDINGS-REGISTER.md) lists every finding with its evidence grade and the artifact it rests on; cite
the ID (`OBL-F-0001` …). [`CONSTITUTION-REGISTER.md`](CONSTITUTION-REGISTER.md) is the parallel series for
consensus rules (`OBL-C-0001` …): origin commits, whether their messages describe the change, the argument
the record carries, and the executed witness. `scripts/check_register.py` keeps every reference to an ID resolvable.
[`docs/CONSENSUS-ATLAS.md`](docs/CONSENSUS-ATLAS.md) is the atlas behind those rows: one section per rule, the origin
commit's message verbatim and the lines its diff adds, dated from the repository's own record. Notes that read the record
for one question each: [`docs/MAX-BLOCK-SIZE-RETROFITTED.md`](docs/MAX-BLOCK-SIZE-RETROFITTED.md),
[`docs/BITCOIN-GIT-HISTORY-PROVENANCE.md`](docs/BITCOIN-GIT-HISTORY-PROVENANCE.md), [`docs/WHAT-THE-ORIGIN-PERMITTED.md`](docs/WHAT-THE-ORIGIN-PERMITTED.md),
[`docs/ORDINAL-TIME.md`](docs/ORDINAL-TIME.md), [`docs/SECONDARY-SOURCES-CHECKED.md`](docs/SECONDARY-SOURCES-CHECKED.md).
[`REPRODUCTIONS.md`](REPRODUCTIONS.md) is the ledger of every attempt by another party to rebuild or review this
work, with its access and its label; what each found is corrected, dated, under `docs/EVIDENCE_POLICY.md`.

## Quick start

On Linux, macOS, or WSL, verify the archives against `manifests/EXPECTED_CHECKSUMS.json` from the repository root.

```bash
python3 scripts/verify-artifacts.py
```

In Windows PowerShell, run `python scripts/verify-artifacts.py` from the repository root.

The checkout includes the registered archives. If an archive is missing, run
`make fetch` to download it from the Nakamoto Institute CDN, then verify it.

The January archives live in `artifacts/jan09/` and are not edited. Since 20 September 2026 the two archives are committed there
(5 MB, MIT-licensed by their author), so the base every `JAN09-SOURCE` claim rests on is reachable from this
repository and not only from a third party's host; the verifier checks them, before anything reads them, against the
digests their custodians published (the Nakamoto Institute's catalogue and a 2012 recovery thread), which tie the
bytes to those publications and not to a 2009 server: `provenance/SOURCEFORGE_PUBLISHED_HASHES.md` records that no
server-published hash exists for the v0.1.0 code, so the custodian-free check is reproduction, not a digest. Verified
values: MD5/SHA-1 (SNI catalogue) plus SHA-256 matching the 2012 Hal Finney
recovery thread — `bitcoin-0.1.0.rar` = `8b17eb9a…`, `bitcoin-0.1.0.tgz` =
`ce9da465…`.

> **These files are named `bitcoin-0.1.0` by the hosts that serve them, but their contents are
> v0.1.1** — Satoshi gives its exact byte size in a 10 January 2009 email, and its `bitcoin.exe`
> carries a **10 January** PE link stamp, two days after v0.1.0 was announced. We keep the filename
> because the published hashes are under it. **No consensus rule differs**; the whole delta is
> `irc.cpp` and `serialize.h`. Evidence: [`common/VERSION_LABEL.md`](https://github.com/original-bitcoin-laboratory/common/blob/main/VERSION_LABEL.md).

## Reproduce the executable reconstruction

`derivatives/` is a faithful reconstruction of v0.1.0's rules, made to **run** in two declared postures —
faithfully as written (`OP_NOTEQUAL` disabled), and, for the isolated experimental networks, with
**"nothing disabled"** (both are declared and verified in `derivatives/profiles/`, below): the full Script
engine (Python MODEL + C++ PORT), sighash, `OP_CHECKSIG`/`CHECKMULTISIG` on real secp256k1,
lab-executed constructions (escrow / hash‑lock / assurance), a UTXO `ConnectInputs`/`ConnectBlock`
ledger, a wallet, the P2P wire + chain sync, persistence, the neutral descendant matrix
(BTC + BSV **executed**), a model of v0.1's commerce subsystem (signed listings + atoms reputation), a
script **debugger**, a **full‑stack console**, and two live counterfactual networks —
**NOV08‑X** and **JAN09‑X**.

Which rule posture a run uses — the **faithful** reconstruction (v0.1 as written, its one disabled opcode
`OP_NOTEQUAL` preserved) or the experimental **"nothing disabled"** posture, which rewrites the
`OP_NOTEQUAL` *token* to `OP_EQUAL OP_NOT` as a model-level macro (v0.1 has no such enum value or wire
byte, so this is not a reopened on-wire opcode) — is declared
and machine‑verified in [`derivatives/profiles/`](derivatives/profiles/): each profile's vocabulary is
checked against the source opcode inventory and the live engine, so the distinction cannot silently
drift.

**Requirements.** Python 3.10+ with `cryptography` and `pytest` (the faithful crypto + test runner). The
`refs` extra installs the two reference implementations the descendant matrix is executed against
(`python-bitcoinlib`, `bitcoinx`; the latter also enables the ~7× `libsecp256k1` verifier); without them
the reproducer's artifact step finds the regenerated matrix differs from the committed one and **fails**,
which is the honest result (an earlier reproducer rewrote the files and reported a pass; an outside run
found it, 20 September 2026). The Rust node needs a stable Rust toolchain (`cargo`); the optional C++ port
differentials need `g++` and the OpenSSL headers. Create a virtual environment, activate it, and install into it
with `python -m venv .venv && . .venv/bin/activate && python -m pip install -e ".[test,refs]"` (on Windows,
activate with `.venv\Scripts\activate`; the dependencies are listed in `pyproject.toml`). Run the commands below
in that activated environment.

```bash
python scripts/reproduce.py                    # every Python suite + regenerated artifacts compared to the committed bytes
                                               #   (add --rust for the Rust node, --cpp for the C++/OpenSSL port, --strict to fail on skips)
python scripts/verify_genesis.py --historical  # Bitcoin's 3 January 2009 genesis, in pure Python, plus the two laboratory blocks
```

> **Run the suites through `reproduce.py`, not a bare `pytest` from the repository root.** Each
> subsystem under `derivatives/` is a standalone tree that imports its siblings by directory, and two
> of them deliberately share a test-file basename. `reproduce.py` runs each suite in its own working
> directory, which is what those imports expect; invoking `pytest` across the whole repo instead
> raises an import/collection error that is an artefact of the layout, not a failing test. To run one
> subsystem directly, `cd` into it first (e.g. `cd derivatives/persist && python -m pytest -q`).

The unmodified 2009 `bitcoin.exe` was also run and hash‑verified against these
reconstructions — the **historical** genesis is reproduced by the unmodified 2009 binary (block 0 of its
`blk0001.dat`; `r3-findings/run1/`, level `JAN09-EXECUTED`); the headless consensus port (`derivatives/node`)
independently reconstructs the same genesis from source. Two such binaries,
network‑isolated in VirtualBox Internal Network VMs, then **produced and relayed a block**: one mined block 1 at real difficulty 1 on
that genesis and the other received and accepted it, both `blk0001.dat` byte‑identical — verified from the raw
block bytes (`r3-findings/2026-07-31-twonode-mined-block/`, level `JAN09-EXECUTED`). The same two binaries went
on to **sustained bidirectional mining and relay** (a 14‑block chain including genesis, best‑chain height 13,
both nodes byte‑identical) and then a
**chain reorganisation** — partitioned until their equal‑difficulty chains diverged by one block, the shorter
node fired Satoshi's `*** REORGANIZE ***`, orphaned its own valid block, and adopted the longer chain, both
converging on one tip (`r4-findings/2026-08-01-sustained-relay/` and `r4-findings/2026-08-02-reorg-partition/`,
level `JAN09-EXECUTED`). Finally they **relayed a spend of a matured coinbase** — matured under the
client's own rule of **120 confirmations, not 100** (`main.h` sets `COINBASE_MATURITY = 100`, but
`main.cpp:544` withholds a generated coin for twenty blocks beyond it). Transaction `f4309c…` was
created on node B and accepted by node A across the wire, then mined into block
`00000000b4ca03f9…` at height 122 (`r4-findings/2026-08-06-relayed-spend/`, level `JAN09-EXECUTED`).
**That closes the R-series**: value transfer on the unmodified 2009 client is executed, not modelled.
The Python and Rust
nodes regenerate the *experimental-network* genesis blocks, which they check differ from the historical
hash. Findings, the honest claim, and scope live in the umbrella:
[`common/README.md`](https://github.com/original-bitcoin-laboratory/common/blob/main/README.md) · [`common/CLAIMS.md`](https://github.com/original-bitcoin-laboratory/common/blob/main/CLAIMS.md).
These chains are **not money**: no premine, no sale, and **no value assigned** (stamped in the
coinbase) — a research microscope, not a coin. The maintainers solicit no market; whether third
parties value the units is outside any software's control, but nothing here invites it.

## Run a node — and join the live experimental network

The consensus and node exist **twice**, cross‑checked byte‑for‑byte on shared vectors (a differential
check, not full independence — one author, Python‑generated vectors): a Python node
([`derivatives/netnode/`](derivatives/netnode/) — validation, mempool, wallet, RPC, a ~7×
libsecp256k1 verifier, a DNS seed) and a standalone Rust node
([`derivatives/validator-rs/`](derivatives/validator-rs/), 30 tests — **both** chains).

Two live anchors run both reconstructions — **JAN09‑X** (`seed.bitcoin-lab.org:18009`) and
**NOV08‑X** (`seed.bitcoin-lab.org:18008`, its own genesis + leading‑zero‑bits PoW). Join either and
watch your node sync + independently re‑validate every block:

```bash
git clone https://github.com/original-bitcoin-laboratory/genesis
cd genesis/derivatives
python -m netnode --chain jan09x --datadir ./data-jan09 --connect seed.bitcoin-lab.org:18009   # JAN09-X (Jan 2009 edition)
python -m netnode --chain nov08x --datadir ./data-nov08 --connect seed.bitcoin-lab.org:18008   # Nov 2008
python -m netnode --chain jan09x --datadir ./data-jan09 --print-tip                            # the height and tip your node reached
```

Outbound TCP to 18008/18009 has to be open (sandboxes and office networks tend to block it; the symptom
is a silent timeout). The seed runs with no `--min-difficulty` floor, so leave the flag unset to match it
(`derivatives/netnode/PARTICIPATE.md`; the floor is an open item in `docs/AUDIT_SCOPE.md`). The anchor's own
tip is published as plain JSON on this repository's `status` branch.

A third chain lives here too, and is **not** one of the reconstructions: **Bitcoin**
([`derivatives/bitcoin/`](derivatives/bitcoin/)) — its own genesis, its own network, its own signed
release. It runs Satoshi's January 2009 client and does not interoperate with the two above. It is
a 2026 experimental chain, not the Bitcoin of 2009 and not money; its author "Satoshi Nakamoto" is
an AI agent built in 2026 — a program, not a person, and not the historical Satoshi.

```bash
python -m netnode --chain bitcoin --datadir ./data-bitcoin --connect bitcoin.bitcoin-lab.org:18026
```

New here? [`derivatives/netnode/PARTICIPATE.md`](derivatives/netnode/PARTICIPATE.md) is the participant
guide — generate, mine, send and receive coins, plus the full opcode vocabulary and the contract forms the
node validates (P2PK, P2PKH, escrow, hash‑lock, HTLC‑style refund, assurance) and how to put them on‑chain.
To operate a node or seed: [`derivatives/netnode/RUN.md`](derivatives/netnode/RUN.md).

Full invitation + how to run your own node or seed: [`docs/ANNOUNCE.md`](docs/ANNOUNCE.md). For an
independent reviewer: [`docs/AUDIT_SCOPE.md`](docs/AUDIT_SCOPE.md). **Not money.**

## Verify the signed release

Releases are **GPG‑signed** (key `B0145F74B78CF1DA`, fingerprint
`B128 526A F85A E4A8 F22B 949F B014 5F74 B78C F1DA`; public key at
[`docs/parthod0x-signing-key.asc`](docs/parthod0x-signing-key.asc)). See the latest under
[**Releases**](https://github.com/original-bitcoin-laboratory/genesis/releases) and the checklist in
[`docs/RELEASE_SIGNING.md`](docs/RELEASE_SIGNING.md). A signature authenticates *a distribution*;
the reproducible recipe (`scripts/verify_genesis.py`) *regenerates* the artifact from a stated input —
inspectability rather than authentication, and the check that lasts, with no key and no node to trust.

Two things extend that check. Anyone can **re-derive the historical genesis in a browser, offline** —
[`docs/verify-genesis.html`](docs/verify-genesis.html) (live at
[bitcoin-lab.org/verify-genesis.html](https://bitcoin-lab.org/verify-genesis.html)) rebuilds the 3 January
2009 block from its source bytes with a self-contained SHA-256, nothing to install. A companion
**full-node verifier** — [`docs/verify.html`](docs/verify.html) (live at
[bitcoin-lab.org/verify.html](https://bitcoin-lab.org/verify.html)) — goes further: it re-validates a
**block, script, or spend** you paste in (proof-of-work, the merkle commitment, the script interpreter,
ECDSA) by running the node's own Rust validator compiled to **WebAssembly**, entirely on your device
(regenerate it with `derivatives/validator-rs/tools/build_wasm_verifier.py`). And the source of truth
is preserved on independent, content-addressed roots — Software Heritage, IPFS, and Radicle
([`docs/PRESERVATION.md`](docs/PRESERVATION.md)) — so it stays retrievable even if a host disappears.

The same treatment is applied to the genesis block *before* it.
[`docs/NOV08_GENESIS.md`](docs/NOV08_GENESIS.md) reads the block hardcoded into the 15 November 2008
pre-release field by field, and re-derives its hash — `000006b1…` — from a **76-byte** header, four
bytes shorter than January's, because `GetHash()` there runs `Hash(BEGIN(hashPrevBlock), END(nNonce))`
and `nVersion` is excluded from the preimage. The finding is that November's coinbase is the bare
integer `247422313`: **no headline, no proof of time**, stamped 10 September 2008 — seven weeks before
the whitepaper was public — on roughly 1/14,700th of January's work. The evidentiary constitution,
like the monetary one, is January-born.

The same treatment is applied to what came *after* the first release.
[`docs/V010_TO_V013.md`](docs/V010_TO_V013.md) diffs v0.1.0 against **v0.1.3** of 13 January 2009 —
the next codebase that survives — file by file, with the archive's provenance traced to two
independent mirrors and a SHA256 recorded for it that neither publishes. Of 26 source files, 8
changed and 18 are byte-identical; **no consensus rule moved**, and `serialize.h` changed only its
protocol version, 101 to 103. Four days after publishing, the work was keeping nodes connected
rather than changing what a node believes.

## Layout

```text
docs/         charter, evidence policy, status
provenance/   whitepaper + provenance sources
manifests/    expected checksums + generated manifests
profiles/     frozen OBL-JAN09 profile
scripts/      acquisition / verification / inventory tooling
artifacts/    acquired archive bytes (gitignored)
derivatives/  all modified / instrumented / modernized code
  bitcoin/    the Bitcoin (2026) chain (experimental, not the 2009 Bitcoin, not money): its genesis, the ten-line patch, deploy
```

## Boundaries

- `artifacts/` holds acquired historical bytes and is not edited.
- `derivatives/` holds every patch, port, harness, UI, or experiment; a
  derivative is not described as canonical original code.
- The program-wide roadmap lives in the lab umbrella (`common/ROADMAP.md`);
  see `docs/PROJECT_CHARTER.md` for method and evidence rules.

## License

MIT © 2026 parthod0x — the licence applies to new laboratory material only; historical artifacts
retain their original notices and licences, and the original Bitcoin source retains Satoshi Nakamoto's.
See `LICENSE` for the named copyright holder.

---

**Rights, sourcing and corrections:** see [RIGHTS.md](RIGHTS.md) — what this project uses,
where it comes from, how named people are treated, and how to ask for a correction.
