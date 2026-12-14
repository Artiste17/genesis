"""Loopback gossip and the per-peer log (14 Dec 2026).

Both public Bitcoin (2026) nodes dialled 127.0.0.1:18026 -- themselves -- in the same second, after a
remote peer gossiped its own loopback address; and neither could say which peer had delivered two
blocks, because the node logged nothing about a peer except that it dropped. These tests pin both
fixes, and that local multi-node setups (every peer on loopback) keep working."""

import asyncio
import json
import pathlib
import socket
import sys

_HERE = pathlib.Path(__file__).resolve().parent
for _p in (_HERE.parent / "model", _HERE.parent / "p2p", _HERE.parent / "nov08x", _HERE):
    sys.path.insert(0, str(_p))

from wire import frame                                  # noqa: E402
from p2p import version_payload                         # noqa: E402
from livenode import Node, encode_addrs, is_loopback    # noqa: E402
from chains import CHAINS, mine_next                    # noqa: E402


def _run(coro):
    loop = asyncio.SelectorEventLoop() if sys.platform == "win32" else asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        pending = asyncio.all_tasks(loop)
        for t in pending:
            t.cancel()
        if pending:
            loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
        loop.close()


def test_is_loopback():
    for h in ("127.0.0.1", "127.5.6.7", "::1", "::ffff:127.0.0.1", "0.0.0.0", "::", "localhost"):
        assert is_loopback(h), h
    for h in ("89.58.17.204", "168.144.27.117", "2a0a:4cc0::1", "10.0.0.1", "bitcoin.bitcoin-lab.org"):
        assert not is_loopback(h), h


def test_loopback_on_our_own_port_is_us():
    n = Node.__new__(Node)
    n.port, n._self_ids = 18026, set()
    assert _run(n._is_self("127.0.0.1", 18026))
    assert _run(n._is_self("::1", 18026))
    assert not _run(n._is_self("127.0.0.1", 18027))     # another local node on another port


class _FakeWriter:
    def __init__(self, peername):
        self._peer, self.out = peername, []

    def get_extra_info(self, key, default=None):
        return self._peer if key == "peername" else default

    def write(self, b):
        self.out.append(b)

    async def drain(self):
        pass

    def close(self):
        pass


async def _gossip(d, peername, addrs):
    cfg = CHAINS["jan09x"]
    logs = []
    n = Node(cfg, d, log=logs.append)
    dialled = []
    n._dial = lambda h, p: dialled.append((h, int(p)))
    r = asyncio.StreamReader()
    r.feed_data(frame("version", version_payload(), cfg.magic) +
                frame("addr", encode_addrs(addrs), cfg.magic))
    r.feed_eof()
    w = _FakeWriter(peername)
    await n._session(r, w, initiate=False)
    return n.peers.addrs(), dialled, logs


def test_a_remote_peer_cannot_teach_us_a_loopback_address(tmp_path):
    known, dialled, logs = _run(_gossip(str(tmp_path / "R"), ("203.0.113.5", 4444),
                                        [("127.0.0.1", 18009), ("198.51.100.7", 18009)]))
    assert ("127.0.0.1", 18009) not in known and ("127.0.0.1", 18009) not in dialled
    assert ("198.51.100.7", 18009) in known and ("198.51.100.7", 18009) in dialled
    assert any("peer dropped 203.0.113.5:4444" in m for m in logs)      # the drop names the peer


def test_a_peer_on_loopback_may_still_name_another_local_node(tmp_path):
    known, dialled, _ = _run(_gossip(str(tmp_path / "L"), ("127.0.0.1", 5555),
                                     [("127.0.0.1", 18010)]))
    assert ("127.0.0.1", 18010) in known and ("127.0.0.1", 18010) in dialled


async def _restart_with_stored_self(d):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    pathlib.Path(d).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(d) / "peers.json").write_text(json.dumps(
        {"not_money": True, "tried": [["127.0.0.1", port, 1.0], ["198.51.100.7", 18009, 1.0]], "new": []}))
    logs = []
    n = Node(CHAINS["jan09x"], d, listen=("127.0.0.1", port), log=logs.append)
    n._dial = lambda h, p: None
    await n.start()
    known = n.peers.addrs()
    await n.stop()
    return port, known, logs


def test_a_stored_loopback_entry_on_our_own_port_is_forgotten(tmp_path):
    port, known, logs = _run(_restart_with_stored_self(str(tmp_path / "S")))
    assert ("127.0.0.1", port) not in known and ("198.51.100.7", 18009) in known
    assert any("forgot 1 stored loopback" in m for m in logs)


async def _two_nodes_logged(dir_a, dir_b):
    cfg = CHAINS["jan09x"]
    la, lb = [], []
    a = Node(cfg, dir_a, listen=("127.0.0.1", 0), log=la.append)
    gen_nbits = a.chain.by_hash[a.chain.genesis].nBits
    for _ in range(3):                                   # fresh blocks: timestamped now
        raw = mine_next(a.tip, a.height + 1, gen_nbits, a.chain.check_block,
                        cfg.rules.get_block_value(a.height))
        assert a.chain.process_block(raw)[0] == "accepted"
        a.store.append(raw)
        a.state.activate_best()
    await a.start()
    b = Node(cfg, dir_b, listen=("127.0.0.1", 0), log=lb.append)
    await b.start(connect=[("127.0.0.1", a.port)])
    for _ in range(250):
        if b.height == a.height:
            break
        await asyncio.sleep(0.02)
    res = (a.height, b.height, a.port, list(la), list(lb))
    await a.stop()
    await b.stop()
    return res


def test_a_fresh_block_is_logged_with_the_peer_that_sent_it(tmp_path):
    ha, hb, port_a, la, lb = _run(_two_nodes_logged(str(tmp_path / "A"), str(tmp_path / "B")))
    assert ha == hb == 3
    got = [m for m in lb if m.startswith("block ") and f"from 127.0.0.1:{port_a}" in m]
    assert len(got) == 3 and "tip now height=3" in got[-1]
    assert any(m.startswith("connected in from 127.0.0.1:") for m in la)
