"""The DNS seed: the DNS codec round-trips a query + A-record response; the UDP server answers a
real query with the healthy IPs; and the crawler, over the real netnode wire, marks a live node
reachable (right magic), rejects a wrong-magic node, harvests its gossiped address, and reports it
healthy. Evidence: NEW-EXP (not money)."""

import asyncio
import pathlib
import struct
import sys

_HERE = pathlib.Path(__file__).resolve().parent
for _p in (_HERE.parent / "model", _HERE.parent / "p2p", _HERE.parent / "nov08x",
           _HERE.parent / "netnode", _HERE):
    sys.path.insert(0, str(_p))

from dnsmsg import (TYPE_A, TYPE_AAAA, _question_bytes, build_response, parse_a_records,  # noqa: E402
                    parse_records, parse_query)
from server import serve                                            # noqa: E402
from crawler import Crawler, probe                                  # noqa: E402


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


# ---- DNS codec --------------------------------------------------------------

def test_dns_codec_roundtrips_query_and_a_records():
    query = struct.pack(">HHHHHH", 0xABCD, 0x0100, 1, 0, 0, 0) + _question_bytes("seed.x.test", TYPE_A)
    txid, qname, qtype = parse_query(query)
    assert txid == 0xABCD and qname == "seed.x.test" and qtype == TYPE_A
    resp = build_response(txid, qname, ["10.0.0.1", "10.0.0.2"], ttl=42)
    assert parse_a_records(resp) == ["10.0.0.1", "10.0.0.2"]


def test_dns_codec_roundtrips_aaaa_records():
    resp = build_response(0x1234, "seed.x.test", ["2001:db8::1", "2001:db8::2"],
                          ttl=42, qtype=TYPE_AAAA)
    assert parse_records(resp, TYPE_AAAA) == ["2001:db8::1", "2001:db8::2"]
    assert parse_records(resp, TYPE_A) == []                       # not A records


def test_dns_empty_answer_is_noerror_not_nxdomain():
    """No peers of that family must be NOERROR-with-no-records, so a dual-stack resolver retries
    the other family instead of concluding the name does not exist."""
    resp = build_response(0x1234, "seed.x.test", [], qtype=TYPE_AAAA)
    _txid, flags, _qd, an, _ns, _ar = struct.unpack(">HHHHHH", resp[:12])
    assert an == 0
    assert flags & 0x000F == 0                                     # rcode 0 = NOERROR


# ---- UDP DNS server answers a real query ------------------------------------

async def _server_scenario():
    ips = ["1.2.3.4", "5.6.7.8", "9.9.9.9"]
    transport = await serve("127.0.0.1", 0, "seed.x.test", lambda: ips, max_answers=12)
    port = transport.get_extra_info("sockname")[1]
    loop = asyncio.get_event_loop()
    fut = loop.create_future()

    class _Client(asyncio.DatagramProtocol):
        def datagram_received(self, data, addr):
            if not fut.done():
                fut.set_result(data)

    ct, _ = await loop.create_datagram_endpoint(_Client, remote_addr=("127.0.0.1", port))
    ct.sendto(struct.pack(">HHHHHH", 0x1111, 0x0100, 1, 0, 0, 0) + _question_bytes("seed.x.test", TYPE_A))
    resp = await asyncio.wait_for(fut, 2.0)
    ct.close()
    transport.close()
    return set(parse_a_records(resp)), set(ips)


def test_dns_server_answers_with_healthy_ips(tmp_path):
    got, expected = _run(_server_scenario())
    assert got == expected                                          # every healthy IP served (order shuffled)


async def _dual_stack_scenario():
    """One mixed healthy set; A must return only the IPv4 peers and AAAA only the IPv6 ones."""
    hosts = ["1.2.3.4", "5.6.7.8", "2001:db8::1", "2001:db8::2"]
    transport = await serve("127.0.0.1", 0, "seed.x.test", lambda: hosts, max_answers=12)
    port = transport.get_extra_info("sockname")[1]
    loop = asyncio.get_event_loop()

    async def ask(qtype):
        fut = loop.create_future()

        class _C(asyncio.DatagramProtocol):
            def datagram_received(self, data, addr):
                if not fut.done():
                    fut.set_result(data)

        ct, _ = await loop.create_datagram_endpoint(_C, remote_addr=("127.0.0.1", port))
        ct.sendto(struct.pack(">HHHHHH", 0x2222, 0x0100, 1, 0, 0, 0)
                  + _question_bytes("seed.x.test", qtype))
        data = await asyncio.wait_for(fut, 2.0)
        ct.close()
        return set(parse_records(data, qtype))

    v4, v6 = await ask(TYPE_A), await ask(TYPE_AAAA)
    transport.close()
    return v4, v6


def test_dns_server_splits_families_by_query_type():
    v4, v6 = _run(_dual_stack_scenario())
    assert v4 == {"1.2.3.4", "5.6.7.8"}
    assert v6 == {"2001:db8::1", "2001:db8::2"}


# ---- crawler over the real netnode wire -------------------------------------

async def _crawl_scenario(datadir):
    from chains import CHAINS
    from livenode import Node
    cfg = CHAINS["jan09x"]
    node = Node(cfg, datadir, listen=("127.0.0.1", 0), advertise_host="127.0.0.1")
    await node.start()
    port = node.port
    reachable, addrs = await probe("127.0.0.1", port, cfg.magic, timeout=2.0)
    wrong, _ = await probe("127.0.0.1", port, b"ZZZZ", timeout=1.5)   # wrong chain magic
    crawler = Crawler(cfg.magic, cfg.port, [("127.0.0.1", port)], public_only=False)   # local test: loopback is the network
    healthy = await crawler.crawl_once()
    await node.stop()
    return reachable, addrs, wrong, ("127.0.0.1", port) in healthy


def test_crawler_finds_reachable_nodes_and_rejects_wrong_magic(tmp_path):
    reachable, addrs, wrong, healthy = _run(_crawl_scenario(str(tmp_path / "N")))
    assert reachable is True                                        # right magic → handshake succeeded
    assert any(h == "127.0.0.1" for h, _p in addrs)                # harvested its gossiped address
    assert wrong is False                                          # wrong magic → not counted reachable
    assert healthy is True                                         # crawl marked it healthy


def test_a_public_seed_neither_learns_nor_serves_loopback_or_private_addresses():
    """14 Dec 2026: seed.bitcoin-lab.org answered 127.0.0.1. The crawler had learned it from gossip,
    and from the seeder's own host it answered, so it was 'healthy' at every crawl."""
    from crawler import is_public
    for h in ("127.0.0.1", "::1", "10.1.2.3", "172.16.0.11", "192.168.1.5", "169.254.1.1",
              "100.64.0.1", "0.0.0.0", "fe80::1", "fd00::1", "::ffff:127.0.0.1"):
        assert not is_public(h), h
    for h in ("143.110.255.205", "178.62.236.102", "2400:6180:100:d0:0:1:7141:b001"):
        assert is_public(h), h
    c = Crawler(b"TEST", 18009, [("143.110.255.205", 18009)])          # public_only by default
    c.healthy = {("127.0.0.1", 18009), ("10.0.0.7", 18009), ("143.110.255.205", 18009),
                 ("::1", 18009), ("2400:6180:100:d0:0:1:7141:b001", 18009)}
    assert c.healthy_ips() == ["143.110.255.205"]
    assert sorted(c.healthy_hosts()) == ["143.110.255.205", "2400:6180:100:d0:0:1:7141:b001"]


def test_a_public_seed_does_not_learn_a_gossiped_loopback_address():
    import crawler as cr
    async def fake_probe(host, port, magic, timeout):
        return True, [("127.0.0.1", 18009), ("192.168.0.9", 18009), ("178.62.236.102", 18009),
                      ("seed.example.org", 18009)]
    real = cr.probe
    cr.probe = fake_probe
    try:
        c = Crawler(b"TEST", 18009, [("143.110.255.205", 18009)])
        asyncio.run(c.crawl_once())
    finally:
        cr.probe = real
    assert ("127.0.0.1", 18009) not in c.known and ("192.168.0.9", 18009) not in c.known
    assert ("178.62.236.102", 18009) in c.known and ("seed.example.org", 18009) in c.known
