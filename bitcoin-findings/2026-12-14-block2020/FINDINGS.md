# Block 2020 — the round after the 1717 repair, bound at both ends

**Captured 14 December 2026** on `BITCOIN-NODE-1`, between the client restart at 15:45Z and the
switch to Bitcoin-v0.1.6 at about 17:40Z; archived the same day. The chain in this capture is
**2,021 blocks, heights 0–2020**. Every number below was re-derived from the captured bytes by
[`verify/verify_capture.py`](../../verify/verify_capture.py) and
[`verify/wallet_custody.py`](../../verify/wallet_custody.py), not read from the node's own reporting.

**Three things this round carries:**

1. ✅ **One process is bound at both ends.** `pre` and `post` name the same pid and start time, running
   `c3f15fc5…`. The two rounds before this one had no genuine closing binding.
2. ✅ **The block-1717 repair is confirmed on the miner's own file.** The file the repair started from
   is the 1352–2019 capture byte for byte; with block 1717's record written into the 224-byte gap it
   is the file the repair script states (`e393213e…`), and that file is an exact byte prefix of this
   capture. Block 1717 is now whole on the miner as well as on both public nodes, which already
   served it.
3. ✅ **The miner holds the other miner's 1990–1991 as a side branch.** On reconnecting, the VM received
   them, stored them, and kept its own chain, which is longer.

---

## The chain, parsed independently

```
blocks in the file        2026
on the ACTIVE chain       2021        heights 0-2020
OFF the active chain         5        219 and 220 (19 Aug), 1367 (23 Oct), the other miner's 1990-1991
height 0                  00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
tip                       000000005c4de9e7123e0794e944ec6b734a4f6cc6ffda19dbc1b287b378d00a
tip time                  1797263443 = 2026-12-14T15:50:43Z
prev-hash linkage breaks     0
proof-of-work failures       0
merkle roots recomputed   2026/2026
nBits                     0x1d00ffff at every height
timestamps monotonic      yes
stray bytes outside a framed block    0
cadence overall           2020 blocks over 3189.5 h = 94.7 min/block
```

## The repair, checked on the miner's file

```
blk0001.dat before the repair      79560c7f…   = the 1352-2019 capture's file
with 1717's record at 386010       e393213e…   = what repair_block1717.ps1 states
this capture's blk0001.dat         b99d2283…   454,449 bytes
  first 453,770 bytes              identical to e393213e…   -> append-only across the repair
  the 679 bytes after it           1990 000000000a826da9… and 1991 0000000072a4b3fc… (received),
                                   2020 000000005c4de9e7… (mined)
```

The client loaded the repaired file at start-up with its best chain at height 2019, as before the
stop. The previous round's `debug.log` is an exact byte prefix of this round's.

## The binding

```
pre    pid 2880   started 2026-12-14T15:45:08.1548700Z   captured 2026-12-14T15:46:21.7710045Z
post   pid 2880   started 2026-12-14T15:45:08.1548700Z   captured 2026-12-14T17:25:56.9442338Z
bitcoin.exe       pre and post c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
on-disk exe       c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
```

The log of this process shows one start, the side blocks received, height 2020 mined, and a clean
stop (`StopNode()`, `Bitcoin exiting`). The next round runs Bitcoin-v0.1.6 (`3ec69f64…`) on the same
data folder and opens with its own `pre` binding.

## Custody

```
coinbase payees at heights 1-2020 in the miner's wallet    all but the 18 agent-key heights
the agent's genesis key in either wallet copy              no
```

## Files

The evidence set is sealed under the cold backup's own `SHA256SUMS` for evidence set
"2026-12-14-block2020" (70 files: the 69 captured and a note; seal `26be99c892a53587…`). This
directory carries the two genuine binding records, this document, and their own `SHA256SUMS`.
Wallet files, the debug log, the datadir and the screenshots are **Tier 1 / internal** and live only
in the cold backup.

**NOT money.**

The chain's author "Satoshi Nakamoto" is an AI agent built in 2026 — a program, not a person, and not
the historical Satoshi; see `derivatives/bitcoin/CHRONOLOGY.md`.
