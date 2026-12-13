# R5 — the client rebased on Bitcoin v0.1.3: build, chain replay, conformance corpus

**Witnessed 13 December 2026 (UTC). Evidence level: EXECUTED on `bitcoin.exe` `3ec69f64…`, this
chain's client composed from Bitcoin v0.1.3 with the same nine chain-separation substitutions as
before, linked against OpenSSL 1.0.2u. NOT money.**

Three questions were put to the new build before any node runs it:

1. **Does it build reproducibly?** Yes. Four builds in three folders, from two compositions,
   gave the same bytes: `3ec69f64ed2251d790ada1c96f60a7d54066daedd5c71850b001f24f8ff41fa7`.
2. **Does it accept the whole chain as it stands?** Yes. Every block from 0 to 1,989 was accepted
   and stored, and the stored block file is byte-identical to the one the current client
   (`c3f15fc5…`) stored from the same input.
3. **Does it agree with the conformance corpus?** Yes, on every graded vector: 136/136 scripts,
   13/13 signatures, 25/25 block cases, and all 22 expected `main.cpp` error strings in its own
   `debug.log`.

---

## Inputs

| | |
|---|---|
| base | `bitcoin-0.1.3.rar`, 2,127,418 bytes, MD5 `9a73e0826d5c069091600ca295c6d224`, SHA256 `3d73b1a80ce775e0cec7f9476644a6bf9b361e99567fd143807ad1d1c81b1756`; the same name, size and MD5 as SourceForge's file list captured on 2009-11-28 |
| source | 43 files, pinned in `derivatives/bitcoin-v013/SOURCE-v0.1.3.sha256` |
| delta | `derivatives/bitcoin-v013/bitcoin-v0.1.3.patch`: the nine substitutions, ten lines in `main.cpp`, `net.h`, `irc.cpp` |
| toolchain | `derivatives/build-reconstruction/full_build_wsl.sh`, unchanged: gcc 13.2.0 (win32 threads), OpenSSL 1.0.2u, wxWidgets 2.8.12, Berkeley DB 4.8, Boost 1.42 |
| chain | genesis `00000000ad12…`, heights 0–1,989, tip `000000006bae595f…` (2026-12-12 11:58:56 UTC); exported from the seed's block store and checked block by block (genesis, links, proof of work, difficulty rule, median-time rule, merkle roots, no duplicate transaction); `chain.dat` SHA256 `0addd762bb0192e559ad215dc7a915e01b9dbe0c6fe3a52fe32cf1210d27e7de` |
| control | the current client `c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d` (releases v0.1.3 to v0.1.5), rebuilt from source and matching its published hash |

## 1. Build

| build | folder | composition | result |
|---|---|---|---|
| a | `v013-one` | v0.1.3 tree in place of the v0.1.1 tree | `3ec69f64…` |
| b | `v013-second-folder` | the same | `3ec69f64…` |
| c | `layout` | `make_chain.py --base v0.1.3`, committed layout | `3ec69f64…` |
| d | `layout` | the same, with the edited files keeping their CRLF line endings | `3ec69f64…` |

Build d is the composition that is committed. `make_chain.py --base v0.1.3` writes the same bytes on
Windows and on Linux; the patch produced on each was compared and is identical. The line endings of
the three edited files do not change the binary (c and d).

## 2. Chain replay

Both clients ran under Wine 9.0 in Linux namespaces with no network but loopback, and were served
the chain over their own v0.1 wire protocol by `derivatives/chain-replay/feed_v01.py`. The answer is
"yes" only if the client's own `blk0001.dat` holds exactly the blocks 0..N, each once and
byte-identical, and its `debug.log` names every height.

| client | run (UTC) | answer | blocks stored | block file SHA256 |
|---|---|---|---|---|
| `c3f15fc5…` (control) | 15:29:57–15:32:21 | yes | 1,990 of 1,990 | `d60f6f74a3c924665c1982a8b573e52eb34608c3c1f9c72afdee2cbba94215da` |
| `3ec69f64…` (rebased) | 15:32:32–15:34:29 | yes | 1,990 of 1,990 | `d60f6f74a3c924665c1982a8b573e52eb34608c3c1f9c72afdee2cbba94215da` |

Records: `chain-replay-*/RESULT.json`.

## 3. Conformance corpus

The same isolated setup, then `derivatives/vectors/replay/replay.py --chain 2026` against the
rebased client from 16:56:17 to 21:37:21 UTC. The harness mined a funding block and 100 blocks to
mature it, on a private copy inside the namespace (heights 1,990 to 2,095); that copy was discarded
with the run and nothing reached the public chain.

| suite | run | graded | agree |
|---|---:|---:|---:|
| scripts (EvalScript) | 136 | 136 | 136 |
| signatures (CHECKSIG, CHECKMULTISIG) | 16 | 13 | 13 |
| blocks | 25 | 25 | 25 |

All 22 expected rejection strings appear in the client's `debug.log`.

**The three signature vectors with no expected value** were all rejected, as the current client
rejects them: `der_trailing_byte`, `der_long_form_length`, `der_r_extra_leading_zero`. This is
OpenSSL 1.0.2u's strict DER, unchanged by the rebase.

**One signature vector was not run.** `der_negative_r` is built by removing the sign pad from the
signature's r, and a signature has that pad only when r's top bit is set. The signature made in this
run had no pad, so the recipe returned nothing and the harness skipped the vector. The current
client's verdict on it (rejects) is recorded in `checksig.json`; the rebased client has not been
shown it.

## Compatibility

v0.1.3 changes no consensus rule: `script.cpp`, `script.h`, `main.h`, `uint256.h`, `bignum.h`,
`key.h`, `sha.cpp` and `base58.h` are byte-identical to v0.1.1, and `main.cpp` differs by one
`printf` (`docs/V010_TO_V013.md`). The protocol version on the wire moves from 101 to 103. Nothing
in v0.1.3 branches on a peer's version except a check for 0, so a node announcing 103 and a node
announcing 101 exchange the same messages.

## Evidence

61 files under `r5-evidence/2026-12-13-v013-rebase/` (bytes kept locally, not committed), hashed in
[`SHA256SUMS`](SHA256SUMS) and [`EVIDENCE_MANIFEST.json`](EVIDENCE_MANIFEST.json):

```
cd r5-evidence/2026-12-13-v013-rebase && sha256sum -c ../../r5-findings/2026-12-13-v013-rebase/SHA256SUMS
```
