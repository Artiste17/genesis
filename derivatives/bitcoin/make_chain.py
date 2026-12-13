#!/usr/bin/env python3
"""
make_chain.py -- compose this chain's client source.

Two inputs: the v0.1.0 source tree (bitcoin-0.1.0.tgz, SHA256 ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756;
the same tree ships as bitcoin-0.1.0.rar, SHA256 8b17eb9a5707f2519defda4cdf8d14fa1b8dee630e11e6ef85ff9f5547555b56;
both verified in `manifests/EXPECTED_CHECKSUMS.json`) and the nine substitutions below -- this chain's genesis, its
network magic and port, and its bootstrap channel.

Each substitution must match exactly once or this refuses to run, so the source either composes
reproducibly or fails loudly. Everything not listed is the tree as it stands.

  python make_chain.py            # write the patch + the composed tree
  python make_chain.py --check    # verify only: inputs match, all 9 substitutions locate

Two bases, the same nine substitutions:

  (default)        the tree above -> src/ and bitcoin-v0.1.0.patch here. This is the source that built
                   block 0, pinned by manifests/CHAIN_SOURCE_MANIFEST.json; it does not change.
  --base v0.1.3    bitcoin-0.1.3.rar (SHA256 3d73b1a80ce775e0cec7f9476644a6bf9b361e99567fd143807ad1d1c81b1756),
                   extracted to extracted/bitcoin-0.1.3 -> ../bitcoin-v013/src and
                   ../bitcoin-v013/bitcoin-v0.1.3.patch. The client from v0.1.6 on. Every input file is
                   checked against ../bitcoin-v013/SOURCE-v0.1.3.sha256 first, exact set, so the tool that
                   extracted the archive cannot change the result.

Both write the same bytes on every operating system: edited files keep the 2009 CRLF line endings,
and the patch is written with CRLF.

Not money. Experimental.
"""
import sys, shutil, hashlib, difflib
from pathlib import Path
try:                                    # Windows console defaults to cp1252
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
BASE = "v0.1.3" if "--base" in sys.argv and sys.argv[sys.argv.index("--base") + 1:][:1] == ["v0.1.3"] else "v0.1.1"
if "--base" in sys.argv and BASE != "v0.1.3":
    sys.exit("--base takes one value: v0.1.3 (omit it for the genesis-source tree)")
if BASE == "v0.1.3":
    V013  = HERE.parent / "bitcoin-v013"
    SRC   = HERE.parent.parent / "extracted" / "bitcoin-0.1.3" / "src"   # never written to
    OUT   = V013 / "src"
    PATCH = V013 / "bitcoin-v0.1.3.patch"
    PINS  = V013 / "SOURCE-v0.1.3.sha256"
else:
    SRC  = HERE.parent.parent / "extracted" / "bitcoin" / "src"     # the verified source tree (never written to)
    OUT  = HERE / "src"                                              # the derived tree
    PATCH= HERE / "bitcoin-v0.1.0.patch"
    PINS = None

# ---- this chain's identity ------------------------------------------------------------------
GENESIS_HASH = "00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a"
MERKLE_ROOT  = "aaa5bdfd6c4075a646db9975aab8515781c67fdd73b02df1773a4e1e21a38085"
HEADLINE     = "The Times 03/Aug/2026 Toll of schooling 'straitjacket'"
NTIME        = 1785781375          # 2026-08-03 18:22:55 UTC -- the day the headline was published
NNONCE       = 33394338            # found at difficulty-1 (nBits 0x1d00ffff); lowest such nonce
# the coinbase output key, byte-reversed: CBigNum parses big-endian and pushes little-endian, so the
# literal below is the pubkey 04c0414c...f834 with its bytes reversed.
PUBKEY_CBIGNUM = "34F8A2CE5FD92F8E7E829BA92A219268222F0C3CE59731BAD727852E60A04C79BA5E814A595E045786F9DD45FA1FDC7035A0436EB0438570309800CCFD4C41C004"
MAGIC        = "{ 0xf0, 0x0b, 0xa7, 0x26 }"   # NOV08-X f00ba708, JAN09-X f00ba709, this f00ba726 (2026)
PORT         = 18026
IRC_CHANNEL  = "#bitcoin26"

# ---- the nine changes, as exact (file, old, new) --------------------------------------------
EDITS = [
    ("main.cpp",
     'const uint256 hashGenesisBlock("0x000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f");',
     f'const uint256 hashGenesisBlock("0x{GENESIS_HASH}");'),

    ("main.cpp",
     'char* pszTimestamp = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks";',
     f'char* pszTimestamp = "{HEADLINE}";'),

    ("main.cpp",
     'CBigNum("0x5F1DF16B2B704C8A578D0BBAF74D385CDE12C11EE50455F3C438EF4C3FBCF649B6DE611FEAE06279A60939E028A8D65C10B73071A6F16719274855FEB0FD8A6704")',
     f'CBigNum("0x{PUBKEY_CBIGNUM}")'),

    ("main.cpp", "block.nTime    = 1231006505;",  f"block.nTime    = {NTIME};"),
    ("main.cpp", "block.nNonce   = 2083236893;",  f"block.nNonce   = {NNONCE};"),

    ("main.cpp",
     'assert(block.hashMerkleRoot == uint256("0x4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b"));',
     f'assert(block.hashMerkleRoot == uint256("0x{MERKLE_ROOT}"));'),

    ("net.h",
     "static const char pchMessageStart[4] = { 0xf9, 0xbe, 0xb4, 0xd9 };",
     f"static const char pchMessageStart[4] = {MAGIC};"),

    ("net.h",
     "static const unsigned short DEFAULT_PORT = htons(8333);",
     f"static const unsigned short DEFAULT_PORT = htons({PORT});"),

    ("irc.cpp",
     'Send(hSocket, "JOIN #bitcoin\\r");\n        Send(hSocket, "WHO #bitcoin\\r");',
     f'Send(hSocket, "JOIN {IRC_CHANNEL}\\r");\n        Send(hSocket, "WHO {IRC_CHANNEL}\\r");'),
]


def sha256(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_inputs():
    """--base v0.1.3: the extracted tree must be exactly the pinned files, byte for byte."""
    want = {}
    for line in PINS.read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        want[rel[len("src/"):]] = h
    have = {p.relative_to(SRC).as_posix(): sha256(p) for p in SRC.rglob("*") if p.is_file()}
    missing = sorted(set(want) - set(have))
    extra = sorted(set(have) - set(want))
    differ = sorted(k for k in set(want) & set(have) if want[k] != have[k])
    if missing or extra or differ:
        sys.exit(f"REFUSING: {SRC} is not the pinned v0.1.3 tree\n  missing {missing}\n  extra {extra}\n  differ {differ}")
    print(f"inputs      : {len(want)} files match {PINS.name}  ✓")


def main(check_only):
    if not SRC.is_dir():
        sys.exit(f"the verified source tree is missing: {SRC}")
    if PINS is not None:
        verify_inputs()

    originals, patched, diffs = {}, {}, []
    for name in sorted({f for f, _, _ in EDITS}):
        originals[name] = (SRC / name).read_text(encoding="utf-8", errors="surrogateescape")
        patched[name] = originals[name]

    for name, old, new in EDITS:
        n = patched[name].count(old)
        if n != 1:
            sys.exit(f"REFUSING: in {name}, expected exactly 1 match, found {n}:\n  {old[:90]}…\n"
                     f"  (is {SRC} the verified {BASE} tree?)")
        patched[name] = patched[name].replace(old, new)

    print(f"source tree : {SRC}")
    for name in sorted(originals):
        print(f"  {name:10s} sha256 {sha256(SRC / name)}")
    print(f"\nall {len(EDITS)} substitutions located exactly once  ✓")

    for name in sorted(originals):
        d = list(difflib.unified_diff(originals[name].splitlines(keepends=True),
                                      patched[name].splitlines(keepends=True),
                                      fromfile=f"a/src/{name}", tofile=f"b/src/{name}"))
        diffs.extend(d)
        changed = sum(1 for l in d if l.startswith(("+", "-")) and not l.startswith(("+++", "---")))
        print(f"  {name:10s} {changed//2} line(s) changed")

    if check_only:
        print("\n--check: nothing written.")
        return 0

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    # The same bytes on every machine. Each edited file keeps the line endings it has in the 2009
    # archive (CRLF), so only the substituted text differs, and the patch is written with CRLF too.
    # Until 13 Dec 2026 this wrote in text mode, so the output followed the composing machine: CRLF on
    # Windows, LF on Linux. The genesis-key manifest pins the Windows bytes (patch 4f63070c...), which
    # this now produces everywhere; the compiled binary is the same either way.
    for name, text in patched.items():
        raw = (SRC / name).read_bytes()
        eol = "\r\n" if b"\r\n" in raw else "\n"
        if originals[name].replace("\n", eol).encode("utf-8", "surrogateescape") != raw:
            sys.exit(f"REFUSING: {name} has mixed line endings; cannot keep them exactly")
        (OUT / name).write_bytes(text.replace("\n", eol).encode("utf-8", "surrogateescape"))
    PATCH.write_bytes("".join(diffs).replace("\n", "\r\n").encode("utf-8"))

    print(f"\nwrote {OUT}  (the derived tree -- build this)")
    print(f"wrote {PATCH.name}  ({len(diffs)} diff lines -- the entire delta)")
    print(f"\nchain identity: genesis {GENESIS_HASH}")
    print(f"                magic {MAGIC.strip('{} ').replace('0x','').replace(', ','')}   port {PORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
