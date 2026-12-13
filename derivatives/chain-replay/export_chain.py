#!/usr/bin/env python3
"""Turn a node's block store into this chain's best chain, height-ordered, and check every block on the way.

Input: a netnode datadir's blocks.dat (4-byte little-endian length, then the block, in arrival order).
Output: a chain file in the same record format, one record per height from the genesis block to the tip of the
longest chain, and a JSON record of what was checked. Checks, block by block:
  - height 0 is this chain's genesis block (by hash);
  - each block links to its parent;
  - each hash meets its target, and each target follows the difficulty rule (a retarget every 2016 blocks,
    with the original off-by-one);
  - each time exceeds the median of the 11 before it;
  - each block lists no transaction twice and rebuilds its merkle root.

    python3 export_chain.py DATADIR/blocks.dat chain.dat chain.json
"""
import datetime
import hashlib
import json
import struct
import sys

GENESIS = bytes.fromhex('00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a')[::-1]
POW_LIMIT = 0x00000000ffff0000000000000000000000000000000000000000000000000000


def dsha(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def read_varint(b, i):
    x = b[i]
    if x < 0xfd:
        return x, i + 1
    if x == 0xfd:
        return struct.unpack_from('<H', b, i + 1)[0], i + 3
    if x == 0xfe:
        return struct.unpack_from('<I', b, i + 1)[0], i + 5
    return struct.unpack_from('<Q', b, i + 1)[0], i + 9


def bits_to_target(bits):
    exp, mant = bits >> 24, bits & 0x007fffff
    return mant >> (8 * (3 - exp)) if exp <= 3 else mant << (8 * (exp - 3))


def target_to_bits(t):
    size = (t.bit_length() + 7) // 8
    compact = t << (8 * (3 - size)) if size <= 3 else t >> (8 * (size - 3))
    if compact & 0x00800000:
        compact >>= 8
        size += 1
    return compact | (size << 24)


def tx_ids(block):
    n, i = read_varint(block, 80)
    ids = []
    for _ in range(n):
        start = i
        i += 4
        nin, i = read_varint(block, i)
        for _ in range(nin):
            i += 36
            ln, i = read_varint(block, i)
            i += ln + 4
        nout, i = read_varint(block, i)
        for _ in range(nout):
            i += 8
            ln, i = read_varint(block, i)
            i += ln
        i += 4
        ids.append(dsha(block[start:i]))
    if i != len(block):
        raise ValueError('trailing bytes after the last transaction')
    if len(set(ids)) != len(ids):
        raise ValueError('a transaction is listed twice')
    return ids


def merkle_root(ids):
    layer = list(ids)
    while len(layer) > 1:
        if len(layer) % 2:
            layer.append(layer[-1])
        layer = [dsha(layer[i] + layer[i + 1]) for i in range(0, len(layer), 2)]
    return layer[0]


def read_records(path):
    with open(path, 'rb') as f:
        data = f.read()
    out, i = [], 0
    while i + 4 <= len(data):
        n, = struct.unpack_from('<I', data, i)
        if i + 4 + n > len(data):
            break                                               # a truncated last record is not a block
        out.append(data[i + 4:i + 4 + n])
        i += 4 + n
    return out


def best_chain(records):
    """Longest chain from the genesis block (all blocks here are difficulty 1 until the first retarget, and v0.1
    picks its best chain by height)."""
    by_hash = {dsha(b[:80]): b for b in records}
    if GENESIS not in by_hash:
        raise SystemExit('the store holds no genesis block of this chain')
    children = {}
    for h, b in by_hash.items():
        children.setdefault(b[4:36], []).append(h)
    height, best = {GENESIS: 0}, GENESIS
    stack = [GENESIS]
    while stack:
        h = stack.pop()
        for c in children.get(h, []):
            height[c] = height[h] + 1
            if height[c] > height[best]:
                best = c
            stack.append(c)
    chain = [best]
    while chain[-1] != GENESIS:
        chain.append(by_hash[chain[-1]][4:36])
    chain.reverse()
    return [by_hash[h] for h in chain], len(by_hash) - len(chain)


def check(blocks):
    times, bits = [], None
    for h, b in enumerate(blocks):
        hdr = b[:80]
        version, prev, merkle, ntime, nbits, nonce = struct.unpack('<i32s32sIII', hdr)
        if h > 0:
            if prev != dsha(blocks[h - 1][:80]):
                raise SystemExit('height %d does not link to height %d' % (h, h - 1))
            if h % 2016 == 0:
                span = min(max(times[h - 1] - times[h - 2016], 1209600 // 4), 1209600 * 4)
                want = target_to_bits(min(bits_to_target(bits) * span // 1209600, POW_LIMIT))
            else:
                want = bits
            if nbits != want:
                raise SystemExit('height %d: nBits %08x, the difficulty rule gives %08x' % (h, nbits, want))
            med = sorted(times[-11:])[len(times[-11:]) // 2]
            if ntime <= med:
                raise SystemExit('height %d: time not above the median of the previous 11' % h)
        target = bits_to_target(nbits)
        if target > POW_LIMIT or int.from_bytes(dsha(hdr), 'little') > target:
            raise SystemExit('height %d: proof of work does not meet its target' % h)
        if merkle_root(tx_ids(b)) != merkle:
            raise SystemExit('height %d: transactions do not rebuild the merkle root' % h)
        times.append(ntime)
        bits = nbits
    return times


def main():
    store, out, record = sys.argv[1:4]
    blocks, off_chain = best_chain(read_records(store))
    times = check(blocks)
    blob = b''.join(struct.pack('<I', len(b)) + b for b in blocks)
    with open(out, 'wb') as w:
        w.write(blob)
    info = {
        'genesis': GENESIS[::-1].hex(),
        'tip_height': len(blocks) - 1,
        'tip_hash': dsha(blocks[-1][:80])[::-1].hex(),
        'tip_time_utc': datetime.datetime.fromtimestamp(times[-1], datetime.timezone.utc).isoformat(),
        'blocks_in_store_off_the_best_chain': off_chain,
        'chain_file_sha256': hashlib.sha256(blob).hexdigest(),
        'checked': 'genesis by hash; parent links; proof of work; difficulty rule; median-time rule; merkle roots; '
                   'no transaction listed twice',
    }
    with open(record, 'w', encoding='utf-8', newline='\n') as w:
        json.dump(info, w, indent=1)
        w.write('\n')
    print(json.dumps(info, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
