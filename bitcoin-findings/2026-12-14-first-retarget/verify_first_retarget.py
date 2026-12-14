"""Check the first difficulty retarget of Bitcoin (2026) from the files in this directory.

    python bitcoin-findings/2026-12-14-first-retarget/verify_first_retarget.py

Reads `blocks-0-2016.bin` (blocks 0-2016 of the active chain, each framed as in blk0001.dat:
magic f00ba726, little-endian length, block), and checks:

  - block 0 is this chain's genesis, and every block names the one before it
  - every block's proof of work meets its own nBits, and its merkle root is recomputed from its
    transactions
  - nBits is 0x1d00ffff at every height, 2016 included
  - `intervals.tsv` is regenerated from the blocks byte for byte
  - the span the retarget measures, nTime(2015) - nTime(0), and the new nBits that
    `derivatives/retarget/retarget.py` (a port of GetNextWorkRequired) computes from blocks 0-2015
  - the client's own log lines (`debug-log-lines-1498206-1498269.txt`) state the same span, the
    same clamped span, and the same nBits before and after, for the block whose hash is block 2016
  - control: the same port, given a window mined at 300 s a block, returns a harder target, so the
    unchanged nBits comes from the timestamps, not from a port that cannot change anything

Exit status 0 if every check holds, 1 otherwise. Standard library only, plus retarget.py.
`python ... --write` regenerates intervals.tsv instead of comparing it.
"""
import hashlib
import importlib.util
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAGIC = bytes.fromhex("f00ba726")
GENESIS = "00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a"
BITS = 0x1d00ffff
LOG = HERE / "debug-log-lines-1498206-1498269.txt"

_spec = importlib.util.spec_from_file_location(
    "retarget", HERE.parents[1] / "derivatives" / "retarget" / "retarget.py")
retarget = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(retarget)


def sha256d(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def varint(b, i):
    n = b[i]
    if n < 0xfd:
        return n, i + 1
    if n == 0xfd:
        return struct.unpack_from("<H", b, i + 1)[0], i + 3
    if n == 0xfe:
        return struct.unpack_from("<I", b, i + 1)[0], i + 5
    return struct.unpack_from("<Q", b, i + 1)[0], i + 9


def txids(block):
    """The txids of a v0.1 block's transactions, and the offset just past the last one."""
    n, i = varint(block, 80)
    out = []
    for _ in range(n):
        start = i + 4                                     # nVersion
        i = start
        nin, i = varint(block, i)
        for _ in range(nin):
            i += 36                                       # prevout
            k, i = varint(block, i)
            i += k + 4                                    # scriptSig, nSequence
        nout, i = varint(block, i)
        for _ in range(nout):
            i += 8                                        # nValue
            k, i = varint(block, i)
            i += k                                        # scriptPubKey
        i += 4                                            # nLockTime
        out.append(sha256d(block[start - 4:i]))
    return out, i


def merkle_root(ids):
    level = list(ids)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha256d(level[k] + level[k + 1]) for k in range(0, len(level), 2)]
    return level[0]


def target(bits):
    return (bits & 0xffffff) << (8 * ((bits >> 24) - 3))


def main():
    failures = []

    def check(ok, what):
        print("  %-4s %s" % ("ok" if ok else "FAIL", what))
        if not ok:
            failures.append(what)

    data = (HERE / "blocks-0-2016.bin").read_bytes()
    blocks, i = [], 0
    while i < len(data):
        if data[i:i + 4] != MAGIC:
            break
        n = struct.unpack_from("<I", data, i + 4)[0]
        blocks.append(data[i + 8:i + 8 + n])
        i += 8 + n
    print("blocks-0-2016.bin  %d bytes, %d framed blocks" % (len(data), len(blocks)))
    check(i == len(data), "every byte of the file is inside a framed block")
    check(len(blocks) == 2017, "heights 0-2016: 2,017 blocks")

    hashes, times, bits, prev_ok, pow_ok, merkle_ok = [], [], [], True, True, True
    for k, b in enumerate(blocks):
        h = sha256d(b[:80])
        ver, prev, mroot, t, nb, nonce = struct.unpack_from("<I32s32sIII", b, 0)
        if k and prev != hashes[-1]:
            prev_ok = False
        if int.from_bytes(h, "little") > target(nb):
            pow_ok = False
        ids, end = txids(b)
        if merkle_root(ids) != mroot or end != len(b):
            merkle_ok = False
        hashes.append(h)
        times.append(t)
        bits.append(nb)
    check(hashes[0][::-1].hex() == GENESIS, "block 0 is the genesis block %s..." % GENESIS[:16])
    check(prev_ok, "every block names the one before it")
    check(pow_ok, "every block's hash meets its own nBits")
    check(merkle_ok, "every merkle root recomputes from the block's transactions")
    check(all(x == BITS for x in bits), "nBits 0x%08x at every height, 2016 included" % BITS)

    rows = ["height\thash\tntime\tntime_utc\tseconds_since_previous\tnbits"]
    for k, (h, t, nb) in enumerate(zip(hashes, times, bits)):
        utc = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        gap = "-" if k == 0 else str(t - times[k - 1])
        rows.append("%d\t%s\t%d\t%s\t%s\t0x%08x" % (k, h[::-1].hex(), t, utc, gap, nb))
    tsv = ("\n".join(rows) + "\n").encode()
    if "--write" in sys.argv:
        (HERE / "intervals.tsv").write_bytes(tsv)
        print("  wrote intervals.tsv")
    else:
        check((HERE / "intervals.tsv").read_bytes() == tsv, "intervals.tsv regenerates byte for byte")

    span = times[2015] - times[0]
    clamped = min(max(span, retarget.N_TARGET_TIMESPAN // 4), retarget.N_TARGET_TIMESPAN * 4)
    limit = retarget.set_compact(BITS)[0]
    new = retarget.get_next_work_required(times[:2016], limit)
    new_bits = retarget.get_compact(new)
    print()
    print("  nTime(0)     %d   %s" % (times[0], rows[1].split("\t")[3]))
    print("  nTime(2015)  %d   %s" % (times[2015], rows[2016].split("\t")[3]))
    print("  span         %d s = %.4f days = %.4f x the %d s target"
          % (span, span / 86400, span / retarget.N_TARGET_TIMESPAN, retarget.N_TARGET_TIMESPAN))
    print("  clamped to   %d s (4 x the target)" % clamped)
    print("  block 2016   %s   nBits 0x%08x" % (hashes[2016][::-1].hex(), bits[2016]))
    print("  retarget.py  new nBits 0x%08x" % new_bits)
    print()
    check(retarget.intervals_measured(retarget.chain(times[:2016])) == 2015,
          "the window the rule walks is 2,015 intervals: nTime(2015) - nTime(0)")
    check(new_bits == bits[2016] == BITS, "retarget.py's new nBits equals block 2016's nBits, 0x%08x" % BITS)

    log = LOG.read_bytes().decode("ascii")
    before = [int(x.split("=")[1].split()[0]) for x in log.splitlines() if "before bounds" in x]
    after = [int(x.split("nActualTimespan =")[1]) for x in log.splitlines()
             if x.startswith("nTargetTimespan")]
    compacts = [x.split()[1] for x in log.splitlines() if x.startswith(("Before:", "After:"))]
    check(len(before) == len(after) == 3, "the log shows three computations for height 2016")
    check(set(before) == {span}, "the log's span before bounds equals nTime(2015) - nTime(0)")
    check(set(after) == {clamped}, "the log's span after bounds equals the clamped span")
    check(set(compacts) == {"%08x" % BITS}, "the log's nBits before and after are both %08x" % BITS)
    check("hash: %s" % hashes[2016][::-1].hex() in log, "the log's found block is block 2016")

    fast = retarget.get_compact(retarget.get_next_work_required(retarget.window_at_spacing(300), limit))
    check(fast != BITS, "control: a window at 300 s a block gives nBits 0x%08x, not 0x%08x" % (fast, BITS))

    print()
    print("ALL CHECKS PASS" if not failures else "%d CHECK(S) FAILED" % len(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
