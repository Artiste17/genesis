#!/usr/bin/env python3
"""Read what a client build stored and logged during a replay, and compare it with the chain it was given.

The decisive evidence is the client's own block file, datadir/blk0001.dat: a v0.1.x client appends each block it
accepts as message start, 4-byte size, block (CBlock::WriteToDisk). The answer is "yes" only if:
  - that file holds exactly the blocks of heights 0..N, each once and byte-identical;
  - every 'new best' line of its debug.log names the block at its height, and heights 1..N all appear;
  - the run used the expected binary and chain file (by sha256), isolation was verified before the program
    started, and the feeder reported a complete feed.

    python3 analyse.py OUT --chain chain.dat --chain-sha256 HEX --exe-sha256 HEX [--magic f00ba726] [--write R.json]
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys

BEST = re.compile(rb'AddToBlockIndex: new best=([0-9a-f]{14})\s+height=(\d+)')


def dsha(b):
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def read(path, mode='rb'):
    with open(path, mode) as f:
        return f.read()


def records(data, magic=None):
    out, i = [], 0
    while i < len(data):
        if magic:
            if data[i:i + 4] != magic:
                if data[i:].strip(b'\x00') == b'':
                    break
                raise ValueError('blk0001.dat: no record start at offset %d' % i)
            i += 4
        n, = struct.unpack_from('<I', data, i)
        out.append(data[i + 4:i + 4 + n])
        i += 4 + n
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('--chain', required=True)
    ap.add_argument('--chain-sha256', required=True)
    ap.add_argument('--exe-sha256', required=True)
    ap.add_argument('--magic', default='f00ba726')
    ap.add_argument('--write')
    a = ap.parse_args()

    chain_bytes = read(a.chain)
    real = records(chain_bytes)
    real_hash = [dsha(b[:80]) for b in real]
    height_of = {h: i for i, h in enumerate(real_hash)}
    stored = records(read(os.path.join(a.out, 'datadir', 'blk0001.dat')), bytes.fromhex(a.magic))
    heights, foreign, altered = [], 0, 0
    for b in stored:
        h = dsha(b[:80])
        if h not in height_of:
            foreign += 1
            continue
        heights.append(height_of[h])
        altered += b != real[height_of[h]]

    log = read(os.path.join(a.out, 'debug.log'))
    best = [(m.group(1).decode(), int(m.group(2))) for m in BEST.finditer(log)]
    best_bad = [x for x in best if x[1] >= len(real) or not real_hash[x[1]][::-1].hex().startswith(x[0])]
    seen = {h for _, h in best}
    inputs = dict((ln.split()[1].lstrip('*'), ln.split()[0])
                  for ln in read(os.path.join(a.out, 'inputs.sha256'), 'r').splitlines() if ln.strip())
    iso = read(os.path.join(a.out, 'isolation.txt'), 'r')
    status = json.loads(read(os.path.join(a.out, 'feeder-status.json'), 'r')) \
        if os.path.isfile(os.path.join(a.out, 'feeder-status.json')) else {}

    run_checks = {
        'binary_is_the_expected_one': inputs.get('bitcoin.exe') == a.exe_sha256,
        'chain_given_is_the_checked_one': inputs.get('chain.dat') == a.chain_sha256 == hashlib.sha256(chain_bytes).hexdigest(),
        'isolation_verified_before_the_program_started': '== verdict: isolated' in iso and 'REACHABLE' not in iso,
        'feeder_reported_complete': status.get('result') == 'complete',
    }
    content_checks = {
        'chain_blocks_each_stored_once': sorted(heights) == list(range(len(real))),
        'no_foreign_or_altered_record': not foreign and not altered,
        'log_names_only_chain_blocks': not best_bad,
        'log_reaches_every_height': set(range(1, len(real))) <= seen <= set(range(len(real))),
    }
    result = {
        'answer': 'yes' if all(run_checks.values()) and all(content_checks.values()) else 'no',
        'run_checks': run_checks,
        'content_checks': content_checks,
        'blocks_offered': len(real),
        'tip_height': len(real) - 1,
        'tip_hash': real_hash[-1][::-1].hex(),
        'client_block_file': {'records': len(stored), 'not_in_chain': foreign, 'altered': altered,
                              'sha256': hashlib.sha256(read(os.path.join(a.out, 'datadir', 'blk0001.dat'))).hexdigest()},
        'client_debug_log': {'new_best_lines': len(best), 'sha256': hashlib.sha256(log).hexdigest(),
                             'distinct_error_lines': sorted({ln.strip().decode('latin-1')[:120] for ln in log.splitlines()
                                                             if b'ERROR' in ln or b'FAILED' in ln})[:40]},
        'inputs_sha256': inputs,
        'feeder': status,
        'environment': [ln for ln in read(os.path.join(a.out, 'environment.txt'), 'r').splitlines() if ln.strip()],
    }
    text = json.dumps(result, indent=1)
    print(text)
    if a.write:
        with open(a.write, 'w', encoding='utf-8', newline='\n') as w:
            w.write(text + '\n')
    return 0 if result['answer'] == 'yes' else 1


if __name__ == '__main__':
    sys.exit(main())
