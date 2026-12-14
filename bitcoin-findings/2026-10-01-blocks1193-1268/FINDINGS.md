# Blocks 1193–1268 — a second bracketed round, and the wallet pair differs again

**Captured 27 September – 1 October 2026** on `BITCOIN-NODE-1`; archived 14 December 2026. The chain
in this capture is **1,269 blocks, heights 0–1268**. Every number below was re-derived from the
captured bytes by [`verify/verify_capture.py`](../../verify/verify_capture.py) and
[`verify/wallet_custody.py`](../../verify/wallet_custody.py), not read from the node's own
reporting.

✅ **14 checks passed, 0 failed.** One live process is bound at both ends of the run, as in the
previous round.

---

## The chain, parsed independently

```
blocks in the file        1271
on the ACTIVE chain       1269        heights 0-1268
OFF the active chain         2        the same two retained since 19 August
height 0                  00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
tip                       00000000bc394d1060ed19e167fcd39468ca01fc6121bea8c373d90724d96d13
tip time                  1790857886 = 2026-10-01T12:31:26Z
prev-hash linkage breaks     0
proof-of-work failures       0        every header hash below its own nBits target
merkle roots recomputed   1271/1271   from each block's own transactions
nBits                     0x1d00ffff at every height
timestamps monotonic      yes         0 non-monotonic on the active chain
stray bytes outside a framed block    0
total coinbase            63,450 BTC over 1,269 blocks, 50.00 at every height
```

## Append-only

```
previous capture      268058 B  sha256 e71c6257ae04c9aaaf999e760439a13e5b8fd429e463f5a6679b0efbdc095d8c
this capture          285006 B
appended               16948 B
sha256(this[:268058]) e71c6257ae04c9aaaf999e760439a13e5b8fd429e463f5a6679b0efbdc095d8c
```

**The block-1192 capture is a byte-exact prefix of this one.** Nothing earlier was rewritten.

## ✅ The binding

```
pid                pre 9936                           post 9936
process started    pre 2026-09-27T22:05:04.3027400Z   post 2026-09-27T22:05:04.3027400Z
captured           pre 2026-09-27T22:07:07.6651409Z   post 2026-10-01T13:22:13.1076369Z
bitcoin.exe        pre  c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
                   post c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
on-disk exe        c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
fields differing   captured_utc, phase
```

```
process started   2026-09-27T22:05:04Z   2 min 26 s BEFORE the round's first block
pre captured      2026-09-27T22:07:07Z
first block       h=1193  2026-09-27T22:07:30Z
last block        h=1268  2026-10-01T12:31:26Z
post captured     2026-10-01T13:22:13Z   51 min AFTER the round's last block
```

**One process, pid 9936, brackets the run**, and the two records are distinct files
(`d0d6e541…` pre, `b07c322a…` post) that differ only in `captured_utc` and `phase`. This round's
`pre` is not the previous round's `post` (`f3b0dceb…`). The log records no client start between
the pre binding and the end of the run.

⚠️ As before: this says the executable bound at the start is the one bound at the end, with no
restart between. Which blocks were mined is what the chain file says.

## Cadence

```
this round       76 blocks    1192 tip 2026-09-24T06:42:20Z -> 1268 tip 2026-10-01T12:31:26Z
                              173.82 h, 137.2 min/block -- including the 87.42 h before h1193
within the run   75 blocks    h1193 -> h1268, 86.40 h, 69.1 min/block
whole chain    1268 blocks    1410.1 h, 66.7 min/block
```

The 87.42 h before h1193 is the time between the previous capture and this run's start, with the
client not running. Inside the run the longest gaps were 5.57 h (h1238), 5.02 h (h1224) and
4.03 h (h1230); the shortest was 159 s (h1260).

## The external miner produced nothing, for a fourth round

```
heights paying the AGENT genesis key   [0, 221, 222, 253, 269, 298, 322, 479, 530, 628, 732]
```

**Unchanged.** Four consecutive rounds without a block from it — 407 blocks across them, and 536
since its last one at height 732 on 6 September. Every one of the ten carries a `CHRN` marker in
its coinbase scriptSig; height 0 carries the genesis headline; no other block carries a text marker.

## Custody

```
coinbase outputs with a 65-byte key   1269
distinct payees                       1259
payees appearing more than once          1   (the agent key, 11 times)
wallet: valid points on secp256k1     1259   (each copy, counted independently)
        of those, coinbase payees     1258
        not yet used                     1   (the node's default receiving address)
        payee heights covered         1..1268, except the eleven that pay the agent key
agent genesis key in the wallet       NO     (both copies)
```

⚠️ **The two wallet copies in this capture are NOT byte-identical** — the third time in five rounds.
The difference is 390 bytes across 98 of 139 pages, at page offsets 0 and 4–6: the Berkeley DB
page-header log sequence number. **With the 8-byte LSN masked on every page the two files are
byte-identical**, so no key material differs. One copy carries the "not logged" LSN on every page;
the other references a log file, which travelled with the capture.

## Independent confirmation

Both public relays were probed **per host** over the chain's own P2P protocol on 14 December 2026:

```
both relays   advertised the same 1,991 block hashes, heights 1-1991
              heights 1-1268 identical to this capture -- SAME CHAIN
```

## The first retarget

Height 2016 lay 748 blocks beyond this capture. It has since been mined; the outcome is recorded in
[`../2026-12-14-blocks1352-2019/FINDINGS.md`](../2026-12-14-blocks1352-2019/FINDINGS.md).

## The log

```
lines                      936248
ProcessBlock: ACCEPTED     1269     <- CUMULATIVE, and counts blocks RECEIVED too
exceptions                    0
REORGANIZE                    0
InvalidChainFound             0
error lines                 310     273 peer-dropped sockets, 27 dead-2009-host IP probes,
                                    10 dead-2009-host IRC bootstraps
```

These are **claims of the log**. Every consensus statement above comes from parsing the chain file.

## Limits, stated plainly

- **A bracketing process is a statement about the client, not about the blocks.**
- The debug log's counters are **claims of that surface**, not evidence about the chain.
- **The relay comparison confirms the blocks, not the process that made them.**
- **The external miner's silence is four rounds of data**, not a statement about whether it returns.
- Wallet files, the debug log, the datadir and the run's screenshots are **Tier 1 / internal** and
  live only in the cold backup. Nothing in this directory contains key material or a capture image.

## Files

The evidence set is sealed under the cold backup's own `SHA256SUMS` for evidence set
"2026-10-01-blocks1193-1268" (32 files, seal `5096e4fbbd2e3d8a…`). This directory carries the two
binding records, this document, and their own `SHA256SUMS`.

**NOT money.**

The chain's author "Satoshi Nakamoto" is an AI agent built in 2026 — a program, not a person, and not
the historical Satoshi; see `derivatives/bitcoin/CHRONOLOGY.md`.
