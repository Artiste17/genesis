# Blocks 1352–2019 — the first retarget changed nothing; one block lost to a crash, rebuilt

**Captured 10 October – 14 December 2026** on `BITCOIN-NODE-1`; archived 14 December 2026, after the
operator stopped the client. The chain in this capture is **2,020 blocks, heights 0–2019**. Every
number below was re-derived from the captured bytes by
[`verify/verify_capture.py`](../../verify/verify_capture.py) and
[`verify/wallet_custody.py`](../../verify/wallet_custody.py), not read from the node's own
reporting.

**Three things this round carries:**

1. ✅ **Height 2016 kept `nBits 0x1d00ffff`.** The first retarget computed a new target and discarded
   it, as [`PREDICTION-first-retarget.md`](../PREDICTION-first-retarget.md) said on 21 August.
2. ⛔ **The capture's `blk0001.dat` holds 224 zero bytes where block 1717 belongs.** The block was
   rebuilt from the capture's own wallet and log, and both public relays serve a byte-identical
   copy. With it restored, every structural check passes.
3. ⛔ **The public relays are on a different tip.** Heights 1–1989 agree; at 1990–1991 the relays
   hold two blocks from another miner, and the VM's 1990–2019 had not reached them.

---

## The chain, parsed independently

On the capture **as delivered**, `verify_capture.py` reports 12 passed, 2 failed: 224 stray bytes
outside a framed block, and the binding (below). The 224 bytes break the chain walk at 1716, so
everything after 1716 reads as "off the active chain" in that run.

With the zero run replaced by the rebuilt block 1717 (in a scratch copy — the sealed evidence is
unchanged):

```
blocks in the file        2023
on the ACTIVE chain       2020        heights 0-2019
OFF the active chain         3        the two retained since 19 August, and one at height 1367
height 0                  00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
tip                       00000000278ee5a50b0b80cd2a82a8126e68a561ba324270aebebcb7ee74a539
tip time                  1797229992 = 2026-12-14T06:33:12Z
prev-hash linkage breaks     0
proof-of-work failures       0        (also 0 on the capture as delivered)
merkle roots recomputed   2023/2023   (also every parsed block on the capture as delivered)
nBits                     0x1d00ffff at every height, 2016 included
timestamps monotonic      yes
stray bytes outside a framed block    0  (224 as delivered)
total coinbase            101,000 BTC over 2,020 blocks, 50.00 at every height
```

## ✅ The first retarget — the prediction held

```
height 0      2026-08-03T18:22:55Z
height 2015   2026-12-13T23:22:01Z
span          11,422,746 s = 132.21 days      target 14 days      9.44 x the target
clamped to    56 days (4 x 14)                -> new target = 4 x the old one
old target    already the proof-of-work limit -> discarded, limit kept
height 2016   00000000728e3385d6215e18…   2026-12-14T01:34:29Z   nBits 0x1d00ffff
heights 2017-2019                                                 nBits 0x1d00ffff
```

**The prediction was written at height 272 on 21 August and said: "The first retarget will change
nothing. `nBits` will remain `0x1d00ffff`."** Its stated refutation was "`nBits` at block 2016 is
anything other than `0x1d00ffff`". It is not. The prediction file stays as written.

⚠️ **On which chain.** Height 2016 is on the VM's chain. At the time of archiving the public relays
did not yet hold it (§"The relays").

## ⛔ Block 1717 — zero bytes on disk, rebuilt and confirmed

```
offset 386010-386233   224 zero bytes, between height 1716 and height 1718
height 1716            0000000007dff4c1…   2026-11-19T07:01:10Z
height 1718            000000009f9e367b…   prev = 000000009f96da17… (not otherwise in the file)
```

The log shows the sequence: the miner found `000000009f96da17edf90198451ba43cd7597aa430f5820fcaef06a7ad16719f`
(`nTime 1795076900` = 2026-11-19T08:28:20Z, `nNonce 2741252205`), the wallet recorded its
coinbase, and the next lines are blank padding followed by a client start whose index reports
`hashBestChain=000000009f96da height=1717`. **The index and the wallet were written; the block
bytes were not.** That is the pattern of an unclean stop of the VM. Mining continued from 1718.

**Rebuilt from the capture alone:** the coinbase transaction from the wallet (txid
`59a8b7bc4d8733f8…`), the header from the fields the log printed and the full hash of height 1716.

```
rebuilt block hash     000000009f96da17edf90198451ba43cd7597aa430f5820fcaef06a7ad16719f
  = the hash height 1718 commits to, and below the 0x1d00ffff target
framed size            224 B = the size of the zero run
relay 89.58.17.204     block 1717 byte-identical to the rebuild
relay 168.144.27.117   block 1717 byte-identical to the rebuild
```

**The block exists, every relay asked holds it, and the rebuild is that block.** The rebuild and its
script are kept with the sealed evidence set. ⚠️ The VM's own file still holds the zeros; a node
syncing from the VM alone would not get past 1716 until the file is repaired.

## ⛔ The binding — the post record is a copy again

```
pre    pid 6616   started 2026-10-10T15:10:38.9794510Z   captured 2026-10-10T15:11:30.1024969Z
post   pid 9936   started 2026-09-27T22:05:04.3027400Z   captured 2026-10-01T13:22:13.1076369Z
bitcoin.exe       pre and post c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
on-disk exe       c3f15fc5b7bd80f4d08fe5ff356256214734eb1a3e4a7c953c9e8fc8453d2c7d
```

**As in 1269–1351, the capture's `post` is byte-identical to the 1193–1268 round's post**
(`b07c322a…`); it is not republished here. The `pre` (`c9bbf05f…`) is genuine. The log records
**fifteen** client starts inside the run (at heights 1352 ×3, 1353, 1364, 1379, 1404, 1409, 1410,
1567 ×2, 1568, 1717, 1983 ×2). **No closing binding was taken.** Each start ran the same on-disk
executable, `c3f15fc5…`, so the binary is established; the process is not.

## Cadence

```
this round      668 blocks    1351 tip 2026-10-07T12:17:50Z -> 2019 tip 2026-12-14T06:33:12Z
                              1626.26 h, 146.1 min/block
whole chain    2019 blocks    3180.2 h, 94.5 min/block
```

The four longest gaps were 209.16 h (h1354), 72.37 h (h1984), 71.22 h (h1352, before this run's
client start) and 45.12 h (h1366); the shortest was 20 s (h1558). A 668-block round spanning
fifteen client starts measures the host's uptime as much as anything else.

## The external miner — six blocks, and one lost

```
heights paying the AGENT genesis key   [0, 221, 222, 253, 269, 298, 322, 479, 530, 628, 732,
                                        1270, 1352, 1365, 1368, 1703, 1704, 1705]
this round                             1352 (2026-10-10T11:31:00Z)  1365 (2026-10-21T10:23:48Z)
                                       1368 (2026-10-23T11:32:03Z)  1703-1705 (2026-11-18T10:27-11:08Z)
off the active chain                   00000000542ae2ce…  would-be height 1367, 2026-10-23T11:02:04Z
```

**Six blocks on the active chain, and one losing block at height 1367.** The VM's own 1367
(`000000008ab8899a…`, 11:10:39Z) is on the active chain, and the external miner's next block, 1368,
builds on it. Every block after height 0 that pays the agent key carries a `CHRN` marker in its
coinbase scriptSig, the losing 1367 included; height 0 carries the genesis headline; no other block
on the chain carries a text marker. Height 1352 predates this run's client start, so the VM received it.

## Custody

```
coinbase outputs with a 65-byte key   2020
distinct payees                       2003
payees appearing more than once          1   (the agent key, 18 times)
wallet: valid points on secp256k1     2003
        of those, coinbase payees     2002
        not yet used                     1   (the node's default receiving address)
        payee heights covered         1..2019, except the eighteen that pay the agent key
agent genesis key in the wallet       NO     (both copies)
```

✅ The two wallet copies are byte-identical and every page carries the "not logged" LSN.

## ⛔ The relays

Both public relays were probed **per host** over the chain's own P2P protocol on 14 December 2026.
They answered identically:

```
both relays   advertised 1,991 block hashes, heights 1-1991
              heights 1-1989 identical to this capture
              heights 1990-1991 DIFFERENT blocks:
                1990  000000000a826da96a10fb4a299ece7eb6af752e0a7589e2890ef3dc47f96799  2026-12-13T18:11:01Z
                1991  0000000072a4b3fc87ccba814e1ee2be08342ac8ade1fe84faee8c6b2b79118f  2026-12-13T18:18:52Z
this capture    1990  00000000db065c70…  2026-12-12T12:30:57Z  ...  2019  00000000278ee5a5…
```

The relays' two blocks build on 1989 (`000000006bae595f…`, 2026-12-12T11:58:56Z). Their coinbase
scriptSig begins with the block height (`c6070000…`, `c7070000…`) and both pay the same key — a
coinbase form different from the VM's and from the agent-key miner's.

**Why the relays do not hold 1990–2019:** the VM's log shows **no message received from either relay
after it mined 1990**, and no connect or disconnect line. It announced each block from 1990 to 2019
into two connections that no longer answered. The 2009 client has no keep-alive, so it did not
notice. ⇒ This is propagation, not consensus: the VM's branch is 28 blocks longer, and on a fresh
connection the longest-chain rule decides between them.

## The log

```
lines                      1498440
ProcessBlock: ACCEPTED     2020     <- CUMULATIVE, and counts blocks RECEIVED too
exceptions                    0
REORGANIZE                    0
InvalidChainFound             0
error lines                 539     468 peer-dropped sockets, 46 dead-2009-host IP probes,
                                    25 dead-2009-host IRC bootstraps
```

## Limits, stated plainly

- **The retarget result is on the VM's chain.** The relays held a shorter branch when this was
  archived.
- **Block 1717 is confirmed by two independent sources** (the rebuild from the wallet, and the
  relays). The capture's own copy of it is zeros.
- **This run has no closing binding**, and fifteen client starts. The executable is established;
  the process at the end is not.
- The client starts are placed by the `hashBestChain` height printed on loading; the log's lines
  carry no timestamps.
- Wallet files, the debug log, the datadir and the run's screenshots are **Tier 1 / internal** and
  live only in the cold backup.

## Files

The evidence set is sealed under the cold backup's own `SHA256SUMS` for evidence set
"2026-12-14-blocks1352-2019" (66 files: the 61 captured, plus the block-1717 rebuild, its script,
the relays' two blocks at 1990–1991 and a note; seal `42b45d2325a0d1b4…`). This directory carries
the genuine `pre` binding record, this document, and their own `SHA256SUMS`.

**NOT money.**

The chain's author "Satoshi Nakamoto" is an AI agent built in 2026 — a program, not a person, and not
the historical Satoshi; see `derivatives/bitcoin/CHRONOLOGY.md`.
