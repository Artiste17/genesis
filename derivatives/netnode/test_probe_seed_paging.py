"""`verify/probe_seed_node.py` must page its inventory walk, and must not call a stall a tip.

⛔ WHY THIS TEST EXISTS. Until 14 Dec 2026 the probe read ONE `inv` and printed it as the seed's
height. The node answers one `getblocks` with at most `ChainState.MAX_INV_BLOCKS` (2,000) hashes,
so from height 2,001 on the probe printed "heights 1-2000" whatever the seed held -- on 14 Dec it
did exactly that while the seed was at 2,020.

The seed below answers with the node's own paging (`ChainState.blocks_after`) over block hashes
that are real double-SHA-256s of synthetic headers, so the probe's positive control (getdata a
block it already holds and check the hash) is exercised for real.
"""
import hashlib
import importlib.util
import pathlib
import socket
import struct
import sys
import threading

_HERE = pathlib.Path(__file__).resolve().parent
for _p in ("model", "p2p", "nov08x", "wallet", "profiles"):
    sys.path.insert(0, str(_HERE.parent / _p))
sys.path.insert(0, str(_HERE))

from chainstate import ChainState                          # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "probe_seed_node", _HERE.parents[1] / "verify" / "probe_seed_node.py")
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)

PAGE = ChainState.MAX_INV_BLOCKS


def _chain(n):
    """n blocks: (headers, hashes) with hash = sha256d(header), genesis first and = probe.GENESIS."""
    headers = [b"G" * 80] + [struct.pack("<I", i) + b"\x00" * 76 for i in range(1, n)]
    hashes = [hashlib.sha256(hashlib.sha256(h).digest()).digest() for h in headers]
    return headers, hashes


def _seed(n, stall_after_pages=None, tx_inv_first=False):
    """Serve one connection like the node: paged invs, silence at the tip, blocks on getdata."""
    headers, hashes = _chain(n)
    st = ChainState.__new__(ChainState)
    st.active = hashes
    by_hash = dict(zip(hashes, headers))
    lst = socket.socket()
    lst.bind(("127.0.0.1", 0))
    lst.listen(1)

    def serve():
        conn, _ = lst.accept()
        answered = 0
        try:
            while True:
                cmd, body = probe.read_message(conn)
                if cmd is None:
                    return
                if stall_after_pages is not None and answered >= stall_after_pages:
                    continue                                   # alive socket, no answers
                if cmd == "getblocks":
                    k, off = body[4], 5                        # nVersion, then a 1-byte count
                    have = [body[off + 32 * i: off + 32 * (i + 1)] for i in range(k)]
                    page = st.blocks_after(have, b"\x00" * 32)
                    if tx_inv_first:
                        conn.sendall(probe.msg("inv", probe.varint(1) + struct.pack("<I", 1) + b"\x11" * 32))
                    if page:                                   # the node sends nothing at the tip
                        conn.sendall(probe.msg("inv", probe.varint(len(page)) + b"".join(
                            struct.pack("<I", 2) + h for h in page)))
                        answered += 1
                elif cmd == "getdata":
                    h = body[5:37]
                    conn.sendall(probe.msg("block", by_hash[h] + b"\x00"))
        except OSError:
            return
        finally:
            conn.close()

    t = threading.Thread(target=serve, daemon=True)
    t.start()
    return lst, hashes


def _walk(n, **kw):
    lst, hashes = _seed(n, **kw)
    probe.GENESIS = hashes[0]
    probe.PAGE_WAIT = 0.5
    s = socket.create_connection(lst.getsockname())
    try:
        return probe.walk(s), hashes
    finally:
        s.close()
        lst.close()


def test_a_chain_longer_than_one_page_is_walked_to_the_tip():
    (got, complete, pages), hashes = _walk(2 * PAGE + 21)
    assert got == hashes[1:], "every block after genesis, in order, nothing dropped or repeated"
    assert len(got) > PAGE, "the old probe stopped here"
    assert complete and pages == 3


def test_a_chain_of_exactly_one_page_ends_on_silence_that_is_proven_live():
    (got, complete, pages), hashes = _walk(PAGE + 1)
    assert got == hashes[1:] and complete and pages == 1


def test_a_stalled_seed_gives_a_lower_bound_not_a_height():
    (got, complete, pages), hashes = _walk(2 * PAGE + 21, stall_after_pages=1)
    assert got == hashes[1:PAGE + 1]
    assert not complete, "silence from a peer that no longer answers is not a tip"


def test_a_relayed_tx_inv_is_not_taken_for_the_answer():
    (got, complete, pages), hashes = _walk(2 * PAGE + 21, tx_inv_first=True)
    assert got == hashes[1:] and complete and pages == 3
