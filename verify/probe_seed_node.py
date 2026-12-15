"""Ask the public seed node, over the wire, how much of this chain it actually has.

WHY
---
The public seed at bitcoin.bitcoin-lab.org:18026 is the one piece of this project that is
OPERATED rather than merely published. After each mining round the honest question is not "is the
host up" but "is it serving the blocks we just captured".

A TCP connect cannot answer that, and neither can a version handshake: v0.1's `version` message
carries nVersion, nServices, nTime and addrMe -- and NO block height. nBestHeight was added to the
protocol later. So the height is obtained the way a 2009 client obtains it: ask for an inventory.

  1. version handshake (v0.1 header is 20 B, magic || 12-byte command || length -- NO checksum,
     which arrived with protocol 209)
  2. getblocks with a locator containing only the genesis hash
  3. count the block hashes in the `inv` that comes back

WHAT A FAILURE MEANS, stated up front so it cannot be misread
-------------------------------------------------------------
If the handshake succeeds and the inv does not, that is evidence about THIS SCRIPT'S wire format,
not about the seed. Report it that way. A silent or malformed answer is never proof a service is
broken -- the same discipline as an HTTP 200 from a bot wall, or a crashing tool read as a negative
result.
"""
import hashlib
import socket
import struct
import sys
import time

HOST = "bitcoin.bitcoin-lab.org"
PORT = 18026
MAGIC = bytes.fromhex("f00ba726")
GENESIS = bytes.fromhex(
    "00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a")[::-1]  # internal order


def msg(command, payload):
    return MAGIC + command.encode().ljust(12, b"\x00") + struct.pack("<I", len(payload)) + payload


def caddress(services=1, ip="0.0.0.0", port=PORT):
    return (struct.pack("<Q", services) + b"\x00" * 10 + b"\xff\xff"
            + socket.inet_aton(ip) + struct.pack(">H", port))


def version_payload():
    return (struct.pack("<i", 209)          # nVersion
            + struct.pack("<Q", 1)          # nServices = NODE_NETWORK
            + struct.pack("<q", int(time.time()))
            + caddress())                   # addrMe


def varint(n):
    if n < 0xfd:
        return struct.pack("<B", n)
    if n <= 0xffff:
        return b"\xfd" + struct.pack("<H", n)
    return b"\xfe" + struct.pack("<I", n)


def read_message(sock):
    hdr = b""
    while len(hdr) < 20:
        chunk = sock.recv(20 - len(hdr))
        if not chunk:
            return None, None
        hdr += chunk
    if hdr[:4] != MAGIC:
        return "BAD-MAGIC", hdr[:4]
    cmd = hdr[4:16].rstrip(b"\x00").decode(errors="replace")
    size = struct.unpack("<I", hdr[16:20])[0]
    body = b""
    while len(body) < size:
        chunk = sock.recv(min(65536, size - len(body)))
        if not chunk:
            break
        body += chunk
    return cmd, body


def local_chain():
    """Every block hash on the ACTIVE chain of the newest capture we hold, heights 0..n.

    ⛔ ASSEMBLED BY LINKAGE, NOT BY FILE ORDER. This function used to walk blk0001.dat in file
       order and call the k-th block "height k". That held for every round through blocks 64-121
       because those captures had zero blocks off the active chain. The 122-295 capture has two --
       losing blocks from 19 Aug, when a second miner began competing -- and from the first one
       onward every height was shifted by one. The probe then reported

           !! FORK: heights [220..224] differ. The seed is NOT on our chain.

       on a capture whose heights 1-295 are identical to the seed's, tip included. A verifier that
       raises a false alarm about the one property this project most needs to trust is worse than
       one that stays quiet. Orphans are now excluded from the chain and reported separately.
    """
    import glob
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    # Where the captured chain files live. Defaults to this directory; point OBL_EVIDENCE_DIR at a
    # folder of findings sets to use a longer chain.
    root = os.environ.get("OBL_EVIDENCE_DIR", here)
    cands = glob.glob(os.path.join(root, "**", "blk0001.dat"), recursive=True)
    if not cands:
        return None, None, 0
    path = max(cands, key=os.path.getsize)
    data = open(path, "rb").read()
    off, blocks = 0, []
    while off + 8 <= len(data):
        if data[off:off + 4] != MAGIC:
            off += 1
            continue
        ln = struct.unpack("<I", data[off + 4:off + 8])[0]
        hdr = data[off + 8:off + 88]
        h = hashlib.sha256(hashlib.sha256(hdr).digest()).digest()[::-1].hex()
        prev = hdr[4:36][::-1].hex()
        blocks.append((h, prev))
        off += 8 + ln

    by_prev = {}
    for h, prev in blocks:
        by_prev.setdefault(prev, []).append(h)
    gen = GENESIS[::-1].hex()

    def depth(h):
        k = 0
        while by_prev.get(h):
            h = by_prev[h][0]
            k += 1
        return k

    chain, cur = [gen], gen
    while by_prev.get(cur):
        nxt = by_prev[cur]
        if len(nxt) > 1:
            nxt = sorted(nxt, key=depth, reverse=True)
        chain.append(nxt[0])
        cur = nxt[0]
    return os.path.relpath(path, root), chain, len(blocks) - len(chain)


def compare(advertised, complete=True):
    """Is the seed on OUR chain, and how far ahead or behind?

    `complete` is False when the inventory walk did not reach a confirmed tip: the shared heights
    are still compared, but "behind" and "level" cannot be judged from a lower bound.
    """
    rel, ours, off_chain = local_chain()
    if not ours:
        print("  (no local capture found to compare against)")
        return
    print()
    print("  COMPARED AGAINST OUR NEWEST CAPTURE")
    print("    %s — %d blocks on the ACTIVE chain, heights 0-%d"
          % (rel, len(ours), len(ours) - 1))
    if off_chain:
        print("    %d block(s) in the file are OFF the active chain and are excluded"
              % off_chain)
    shared = ours[1:]                       # the seed advertises from height 1
    common = min(len(shared), len(advertised))
    mismatch = [i + 1 for i in range(common) if shared[i] != advertised[i]]
    if mismatch:
        print("    !! FORK: heights %s differ. The seed is NOT on our chain." % mismatch[:5])
        return
    print("    heights 1-%d identical      SAME CHAIN, no fork" % common)
    if len(advertised) > len(shared):
        extra = len(advertised) - len(shared)
        print("    seed is AHEAD by %d block(s) — heights %d-%d we have not captured yet"
              % (extra, len(shared) + 1, len(advertised)))
        for i in range(len(shared), len(advertised)):
            print("      height %-3d %s" % (i + 1, advertised[i]))
        print("    => the VM kept mining after the snapshot. Expected; capture again to catch up.")
    elif not complete:
        print("    seed height NOT MEASURED (walk incomplete) -- ahead/behind not judged")
    elif len(advertised) < len(shared):
        print("    seed is BEHIND by %d block(s) — it has not received our newest blocks"
              % (len(shared) - len(advertised)))
    else:
        print("    seed is EXACTLY level with our capture")


PAGE_WAIT = 15      # seconds of silence that end the wait for one page
MAX_PAGES = 10000   # 2,000 hashes a page covers 20 million blocks


def block_invs(body):
    """The MSG_BLOCK hashes of an `inv` payload, in internal byte order."""
    if body[0] < 0xfd:
        n, off = body[0], 1
    elif body[0] == 0xfd:
        n, off = struct.unpack("<H", body[1:3])[0], 3
    else:
        n, off = struct.unpack("<I", body[1:5])[0], 5
    return [body[off + i * 36 + 4: off + i * 36 + 36]
            for i in range(n) if struct.unpack("<I", body[off + i * 36: off + i * 36 + 4])[0] == 2]


def peer_still_answers(sock, h):
    """POSITIVE CONTROL for the tip signal: does the peer return a block we already hold?

    The seed sends nothing when it has no blocks to offer, so silence is its only tip signal --
    and a stalled peer is silent too. A block we already have costs nothing and cannot change the
    count; getting it back proves the peer was answering when it stayed silent. A late `inv`
    instead means the page was slow, not absent, so the walk was cut short.
    """
    sock.sendall(msg("getdata", varint(1) + struct.pack("<I", 2) + h))
    try:
        for _ in range(16):
            cmd, body = read_message(sock)
            if cmd is None or cmd == "BAD-MAGIC" or cmd == "inv":
                return False
            if cmd == "block" and hashlib.sha256(hashlib.sha256(body[:80]).digest()).digest() == h:
                return True
    except socket.timeout:
        return False
    return False


def walk(sock):
    """getblocks from genesis, then from the last hash of each page, until the seed has nothing new.

    Returns (hashes, complete, pages). ⛔ Until 14 Dec 2026 this script read ONE inv and printed
    it as "heights 1-N". A seed answers one getblocks with at most 2,000 hashes (the original
    client sends at most 500), so from height 2,001 on the probe reported 2,000 whatever the seed
    held -- on 14 Dec it printed "heights 1-2000" while the seed was at 2,020. `complete` is True
    only when the seed answered with nothing new, or fell silent and then proved it was still
    answering; otherwise the count is a lower bound.
    """
    hashes, seen, pages = [], set(), 0
    locator = GENESIS
    sock.settimeout(PAGE_WAIT)
    for _ in range(MAX_PAGES):
        sock.sendall(msg("getblocks", struct.pack("<i", 209) + varint(1) + locator + b"\x00" * 32))
        try:
            while True:
                cmd, body = read_message(sock)
                if cmd is None or cmd == "BAD-MAGIC":
                    return hashes, False, pages
                if cmd == "inv" and block_invs(body):     # a relayed tx inv is not an answer
                    break
        except socket.timeout:
            return hashes, bool(hashes) and peer_still_answers(sock, hashes[-1]), pages
        pages += 1
        page = [h for h in block_invs(body) if h not in seen]
        if not page:
            return hashes, True, pages
        seen.update(page)
        hashes += page
        locator = page[-1]
    return hashes, False, pages


def main():
    print("seed          %s:%d" % (HOST, PORT))
    try:
        ip = socket.gethostbyname(HOST)
        print("resolves to   %s" % ip)
    except Exception as exc:
        print("DNS FAILED    %s" % exc)
        return 1

    s = socket.create_connection((HOST, PORT), timeout=25)
    print("tcp           connected")
    s.sendall(msg("version", version_payload()))

    got_version = False
    deadline = time.time() + 30
    while time.time() < deadline:
        cmd, body = read_message(s)
        if cmd is None:
            break
        if cmd == "BAD-MAGIC":
            print("WRONG NETWORK  peer magic %s, expected %s" % (body.hex(), MAGIC.hex()))
            return 1
        print("  <- %-10s %d B" % (cmd, len(body)))
        if cmd == "version":
            v, svc, t = struct.unpack("<iQq", body[:20])
            print("     peer protocol version %d, services %d, clock %s UTC"
                  % (v, svc, time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t))))
            got_version = True
            s.sendall(msg("verack", b""))
            break
    if not got_version:
        s.close()
        print("  no version reply within 30 s")
        return 1

    hashes, complete, pages = walk(s)
    s.close()
    if not pages:
        print()
        print("  handshake OK, no inv returned.")
        print("  ⚠ That is evidence about THIS SCRIPT'S getblocks encoding, NOT about the seed:")
        print("    the seed answered on the correct magic with a valid version message, so it is")
        print("    live and on this network. Height simply was not obtained.")
        return 0
    blocks = [h[::-1].hex() for h in hashes]
    print()
    print("  INVENTORY: %d block hashes advertised over %d page(s) (heights 1-%d)"
          % (len(blocks), pages, len(blocks)))
    if not complete:
        print("  ⚠ The walk did not reach a confirmed tip, so %d is a LOWER BOUND, not the seed's"
              % len(blocks))
        print("    height. Only heights 1-%d are compared below." % len(blocks))
    compare(blocks, complete)
    return 0


if __name__ == "__main__":
    sys.exit(main())
