# The first retarget — height 2016 kept `nBits 0x1d00ffff`

**Recorded 14 December 2026.** This set holds the evidence that
[`docs/WHY-THE-CHAIN-CONTINUES.md`](../../docs/WHY-THE-CHAIN-CONTINUES.md) (12 August) said would be
recorded when the retarget fired, and that [`PREDICTION-first-retarget.md`](../PREDICTION-first-retarget.md)
(21 August, at height 272) is judged against. The prediction said:

> **The first retarget will change nothing. `nBits` will remain `0x1d00ffff`.**

**It did not change anything. Block 2016 has `nBits 0x1d00ffff`.** The rule ran, measured 132.21 days
against a 14-day target, clamped that to 4×, and the result was capped at the proof-of-work limit,
which is where the target already was.

Every number below is re-derived from the files in this directory by
[`verify_first_retarget.py`](verify_first_retarget.py):

```
python bitcoin-findings/2026-12-14-first-retarget/verify_first_retarget.py
```

---

## What the retarget read and what it produced

```
height 0      00000000ad12f3ec…   nTime 1785781375   2026-08-03T18:22:55Z
height 2015   00000000aa6f15a2…   nTime 1797204121   2026-12-13T23:22:01Z   nBits 0x1d00ffff
height 2016   00000000728e3385…   nTime 1797212069   2026-12-14T01:34:29Z   nBits 0x1d00ffff

span          nTime(2015) - nTime(0) = 11,422,746 s = 132.2077 days
target        1,209,600 s (14 days)           span / target = 9.4434
clamped to    4,838,400 s (4 x the target)    new target = 4 x the old one
old target    already the proof-of-work limit -> new target capped at the limit
new nBits     0x1d00ffff
```

**The window is 2,015 intervals, not 2,016.** `GetNextWorkRequired` walks back `nInterval-1` blocks
from block 2015, so it measures from block 0 to block 2015. The prediction named this off-by-one in
advance; the verifier checks it on the actual chain.

`intervals.tsv` lists every block from 0 to 2016: hash, `nTime`, the seconds since the previous
block, and `nBits`. The longest gap is in it, and so is every short one; the retarget used only the two
endpoints.

## The four things the August document said would be recorded

1. **The last block before the retarget and the first after it, with their `nBits`.** Heights 2015
   and 2016 above; both `0x1d00ffff`, as is every block from 0 to 2016.
2. **The timestamps the retarget consumed, and the new target it computed.** `nTime(0)` and
   `nTime(2015)` above; new target capped at the limit, `0x1d00ffff`.
3. **Whether that computation matches an independent implementation of the same rule.** It does.
   [`derivatives/retarget/retarget.py`](../../derivatives/retarget/retarget.py), a port of
   `GetNextWorkRequired`, computes `0x1d00ffff` from blocks 0–2015. As a control, the same port
   given a window mined at 300 s a block returns `0x1c7fef3f`, a harder target, so the unchanged
   `nBits` comes from the timestamps, not from a port that cannot change anything.
4. **The binary binding across the boundary — pre and post, same process if possible.** **The binary
   is established; the process is not.** Every client start in the round that crossed 2016 ran the
   same on-disk executable, `c3f15fc5…`. The process that mined block 2016 was started at height
   1983, and no binding was taken for it; the round's `pre` binding is for an earlier process, and
   its `post` record is a copy of an earlier round's
   ([`../2026-12-14-blocks1352-2019/FINDINGS.md`](../2026-12-14-blocks1352-2019/FINDINGS.md),
   §"The binding").

## The client's own log

`debug-log-lines-1498206-1498269.txt` is 64 lines quoted byte for byte from the mining client's
`debug.log` — from the "proof-of-work found" for block 2015 to the "ProcessBlock: ACCEPTED" for
block 2016. The full log (1,498,440 lines, sha256 `d3deed4ea17605005cd9e0cacde9ee1f4d41d78edeaae1e93c9760ffc8e919df`)
is part of the 1352–2019 evidence set in the cold backup and is not published; these lines carry no
addresses or paths. The client prints:

```
  nActualTimespan = 11422746  before bounds
GetNextWorkRequired RETARGET *****
nTargetTimespan = 1209600    nActualTimespan = 4838400
Before: 1d00ffff  00000000ffff0000000000000000000000000000000000000000000000000000
After:  1d00ffff  00000000ffffffffffffffffffffffffffffffffffffffffffffffffffffffff
```

**These lines appear three times, and they are one retarget computed three times, not three
retargets.** v0.1 calls `GetNextWorkRequired` each time it builds a block to mine (`main.cpp`
line 2203) and again when it accepts one (line 1210): the first two are each followed by "Running BitcoinMiner", the third follows
"proof-of-work found  hash: 00000000728e3385…" and precedes
"AddToBlockIndex: new best=00000000728e33  height=2016". All three carry the same numbers.

The span the client logged before bounds, 11,422,746 s, is `nTime(2015) − nTime(0)` from the block
bytes exactly, and its span after bounds is the clamped 4,838,400 s. "Before" prints the target that
`1d00ffff` encodes, `00000000ffff0000…`; "After" prints the new target once capped, which is the
proof-of-work limit itself at full precision, `00000000ffff…ff` (`~uint256(0) >> 32`), and its
compact form is again `1d00ffff`. (`main.cpp` lines 707–726. `GetNextWorkRequired` and both
calls to it are byte-identical, at the same lines, in the released v0.1.3 source and in
[`derivatives/bitcoin-v013/src`](../../derivatives/bitcoin-v013/src), from which this chain's client
is built.)

## The public nodes hold the same blocks

At 15:45:36Z on 14 December both public nodes — `bitcoin.bitcoin-lab.org` (89.58.17.204) and
168.144.27.117 — received the mining VM's blocks and moved to this chain; the other miner's blocks at
1990–1991 are a side branch. Later the same day, each node was walked page by page to its tip
(2,020 blocks, walk complete) and blocks 0–2016 were fetched from each by `getdata`. **All 2,017
blocks from each node are byte-identical to `blocks-0-2016.bin`, in the same order.** This
supersedes the 1352–2019 set's "at the time of archiving the public relays did not yet hold it",
which was true when written; see [`../CORRECTIONS.md`](../CORRECTIONS.md).

## Files

```
blocks-0-2016.bin                          452,159 bytes, 2,017 blocks, heights 0-2016
intervals.tsv                              one row per block, regenerated by the verifier
debug-log-lines-1498206-1498269.txt        64 lines of the client's debug.log, verbatim
verify_first_retarget.py                   the checks; exit status 0 if all hold
FINDINGS.md                                this document
SHA256SUMS, SHA256SUMS.ots                 the seal and its timestamp proof
```

`blocks-0-2016.bin` holds the active chain's blocks 0–2016, each framed as in `blk0001.dat`
(magic `f00ba726`, little-endian length, block). They come from the 1352–2019 capture, with block
1717 restored from its rebuild (documented in that set), and they are the blocks the public nodes
serve. The verifier was also run against three tampered copies — one byte of block 1000's nonce,
block 2015's `nTime` moved by one second, one digit of the logged span — and failed each of them.

`SHA256SUMS` lists only the files in this directory, so `sha256sum -c SHA256SUMS` verifies where it
sits.

**NOT money.**

The chain's author "Satoshi Nakamoto" is an AI agent built in 2026 — a program, not a person, and not
the historical Satoshi; see `derivatives/bitcoin/CHRONOLOGY.md`.
