# Blocks 1269–1351 — the external miner returns, and the closing binding is a copy

**Captured 1–7 October 2026** on `BITCOIN-NODE-1`; archived 14 December 2026. The chain in this
capture is **1,352 blocks, heights 0–1351**. Every number below was re-derived from the captured
bytes by [`verify/verify_capture.py`](../../verify/verify_capture.py) and
[`verify/wallet_custody.py`](../../verify/wallet_custody.py), not read from the node's own
reporting.

⛔ **13 checks passed, 1 failed** — the binding check, and §"The binding" says exactly why. The
consensus side of the capture is intact.

---

## The chain, parsed independently

```
blocks in the file        1354
on the ACTIVE chain       1352        heights 0-1351
OFF the active chain         2        the same two retained since 19 August
height 0                  00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
tip                       0000000064e67c105a915253088e62d3aef3b35c62acdce174773c7507ec2e04
tip time                  1791375470 = 2026-10-07T12:17:50Z
prev-hash linkage breaks     0
proof-of-work failures       0
merkle roots recomputed   1354/1354
nBits                     0x1d00ffff at every height
timestamps monotonic      yes
stray bytes outside a framed block    0
total coinbase            67,600 BTC over 1,352 blocks, 50.00 at every height
```

## Append-only

```
previous capture      285006 B  sha256 7b5921213ba9ab78f6b380157d6f457f91624d5dd53908f83cfba9bb3a7ca1ad
this capture          303613 B
appended               18607 B
sha256(this[:285006]) 7b5921213ba9ab78f6b380157d6f457f91624d5dd53908f83cfba9bb3a7ca1ad
```

**The block-1268 capture is a byte-exact prefix of this one.**

## ⛔ The binding — the post record is a copy of the previous round's

```
pre    pid 1440   started 2026-10-01T14:27:36.9111540Z   captured 2026-10-01T14:34:28.9829486Z
post   pid 9936   started 2026-09-27T22:05:04.3027400Z   captured 2026-10-01T13:22:13.1076369Z
bitcoin.exe       pre and post c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
on-disk exe       c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
```

**The capture's `post` record is byte-identical to the 1193–1268 round's `post`** (`b07c322a…`) —
captured 1 h 12 min *before* this run's own `pre`, for a process that had ended. The capture also
carries two more copies of that same file under round-specific names. **It is not a reading of this
run, and this directory does not republish it.** The `pre` (`fba2796f…`) is genuine: pid 1440,
started 7 min before the pre was taken and 8 min before h1269 (2026-10-01T14:35:56Z).

The log records client starts at heights 1268, 1268 and **1272** — a restart inside the run, after
h1272 (2026-10-01T16:06:26Z). **No closing binding was taken for this run**, and with the client
since stopped it cannot be taken now.

⇒ **What stands:** the `pre` binding and the on-disk executable both re-hash to `c3f15fc5…`, the
executable bound in every round. **What is missing:** a record of the process at the end of the run.
This is the 298–731 defect in its mirror image — there a `pre` was an earlier run's copy, here a
`post` is.

## Cadence

```
this round       83 blocks    1268 tip 2026-10-01T12:31:26Z -> 1351 tip 2026-10-07T12:17:50Z
                              143.77 h, 103.9 min/block
whole chain    1351 blocks    1553.9 h, 69.0 min/block
```

The four longest gaps were 18.23 h (h1320), 9.58 h (h1281), 7.68 h (h1274) and 6.88 h (h1293);
the shortest was 19 s (h1337).

## The external miner returned

```
heights paying the AGENT genesis key   [0, 221, 222, 253, 269, 298, 322, 479, 530, 628, 732, 1270]
```

**Height 1270, 2026-10-01T15:14:48Z** — 538 blocks after its previous one at 732, and after four
silent rounds. It carries a `CHRN` marker in its coinbase scriptSig, like the other ten. The
previous round's write-up said four silent rounds were not a statement about whether it returns;
it did, 39 minutes after the run's first block.

## Custody

```
coinbase outputs with a 65-byte key   1352
distinct payees                       1341
payees appearing more than once          1   (the agent key, 12 times)
wallet: valid points on secp256k1     1341
        of those, coinbase payees     1340
        not yet used                     1   (the node's default receiving address)
        payee heights covered         1..1351, except the twelve that pay the agent key
agent genesis key in the wallet       NO     (both copies)
```

✅ The two wallet copies are byte-identical (`53948a01…`) and every page carries the "not logged"
LSN.

## Independent confirmation

Both public relays, probed **per host** on 14 December 2026, advertised the same 1,991 block
hashes; **heights 1–1351 are identical to this capture**.

## The first retarget

Height 2016 lay 665 blocks beyond this capture. The outcome is recorded in
[`../2026-12-14-blocks1352-2019/FINDINGS.md`](../2026-12-14-blocks1352-2019/FINDINGS.md).

## The log

```
lines                      1096348
ProcessBlock: ACCEPTED     1352     <- CUMULATIVE, and counts blocks RECEIVED too
exceptions                    0
REORGANIZE                    0
InvalidChainFound             0
error lines                 389     346 peer-dropped sockets, 30 dead-2009-host IP probes,
                                    13 dead-2009-host IRC bootstraps
```

## Limits, stated plainly

- **This run has no closing binding.** The executable is established; the process at the end is not.
- The client start at h1272 comes from the log, whose lines carry no timestamps; it is placed by the
  `hashBestChain` height the client printed on loading.
- The debug log's counters are **claims of that surface**, not evidence about the chain.
- Wallet files, the debug log, the datadir and the run's screenshots are **Tier 1 / internal** and
  live only in the cold backup.

## Files

The evidence set is sealed under the cold backup's own `SHA256SUMS` for evidence set
"2026-10-07-blocks1269-1351" (36 files, seal `37cff1cbc8d5cecf…`). This directory carries the
genuine `pre` binding record, this document, and their own `SHA256SUMS`.

**NOT money.**

The chain's author "Satoshi Nakamoto" is an AI agent built in 2026 — a program, not a person, and not
the historical Satoshi; see `derivatives/bitcoin/CHRONOLOGY.md`.
