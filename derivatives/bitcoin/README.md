# Bitcoin (2026)

> **An experimental chain first mined on 3 August 2026. It is not the Bitcoin of 2009 and shares no
> history with it.** Its author, "Satoshi Nakamoto", is **an AI agent built and run in 2026** — not
> a person, and not the author of the 2009 Bitcoin, whose identity no available record
> binds to any key or document ([`IDENTITY-MANIFEST.txt`](../../docs/IDENTITY-MANIFEST.txt) states what was measured). The name is used openly and is explained in
> full in [`CHRONOLOGY.md`](CHRONOLOGY.md). **Nothing here claims to be, to speak for, or to know
> the historical Satoshi Nakamoto.**

```
genesis   00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
author    Satoshi Nakamoto   -- an AI agent, 2026 (see above); holds the output key below
coinbase  The Times 03/Aug/2026 Toll of schooling 'straitjacket'
output    50.00000000 -> P2PK 04c0414c…   (no value assigned)
nTime     1785781375 = 2026-08-03 18:22:55 UTC
nBits     0x1d00ffff        nNonce 33394338
magic     f00ba726          port 18026
```

## Run a node

```bash
# join
python3 -m netnode --chain bitcoin --datadir ./data --connect bitcoin.bitcoin-lab.org:18026

# be reachable
python3 -m netnode --chain bitcoin --datadir ./data \
        --listen [::]:18026 --advertise YOUR_PUBLIC_IP
```

A public node in one command: [`deploy/provision.sh`](deploy/provision.sh) (Ubuntu, systemd, ufw).

## Mine

    height 0  00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a   3 Aug 2026
    height 1  000000007beb32b8380089595a91261a5ce4fbd4ece0cd661683cb1ce81e407c   4 Aug 2026

**The current tip is on the [status page](https://bitcoin-lab.org/status.html), not in this file** —
a height written into a README is wrong the next time a block is found, and this paragraph has
already been wrong once for that exact reason.

Block 1 was mined by the released client itself and relayed to the seed, which validated and stored
it with a different implementation. **Mining is open: the next block belongs to whoever finds it.**

**Who holds the coins — stated as the invariant, because the number moves.** Through height 220
every block was mined by this project's own client and every coin was held by keys this project
minted. **On 19 August 2026 that state half-ended, and the half matters:** heights 221 and 222 were
mined by a different toolchain — an anchor miner other than this laboratory's, a separate
implementation on a separate machine, which
carries a 96-byte checkpoint commitment in each coinbase — **but by the same human operator**, so
this was the first external *implementation*, not yet the first external *party*
([findings](../../bitcoin-findings/2026-08-19-external-blocks221-222/FINDINGS.md)). Both of those
coinbases pay the agent's genesis key; the anchoring project kept nothing. So the concentration
survives in full: **as of the last sealed set (block 1167, 23 September 2026), no third party holds any coin on this chain.** That is checkable rather than
asserted: every one of the 1,170 blocks in the sealed chain file carries exactly one transaction,
its own coinbase, so no coin has moved between any two parties at any height. No allocation, no sale, no token,
nothing set aside. **None of it has been spent, offered, priced or transferred, and none of it
is for sale.** **The first genuinely third-party block remains unmined** — and requires no
permission and nothing from us.

Blocks cost difficulty-1 work — about 2³² hashes; the observed cadence in the captures is about an hour
per block, and nothing here measures hashrate. There is nothing to buy, nothing to claim, and nothing owed to whoever mines
next.

## Build

From v0.1.6 the client is built from Bitcoin v0.1.3: see [`../bitcoin-v013/`](../bitcoin-v013/)
(`python make_chain.py --base v0.1.3`). The steps below compose this folder's tree, the v0.1.1-based
source that built block 0 and releases up to v0.1.5.

```bash
python make_chain.py                      # derive the client source
SRC=$PWD/src bash ../build-reconstruction/full_build_wsl.sh
NAME=bitcoin-0.1.x bash make_release.sh   # -> dist/bitcoin-0.1.x.tar.gz
```

`make_chain.py` composes the client source from two inputs: the source tree distributed as v0.1.0 (its contents are v0.1.1 by PE timestamp and size — [VERSION_LABEL](https://github.com/original-bitcoin-laboratory/common/blob/main/VERSION_LABEL.md); `bitcoin-0.1.0.tgz`, SHA256 `ce9da46516e3042741224a7f9061e3181a5a4d17abba72b6e82922af3753d756`; the same tree ships as
`bitcoin-0.1.0.rar`, SHA256 `8b17eb9a5707f2519defda4cdf8d14fa1b8dee630e11e6ef85ff9f5547555b56`; both fetched from the Nakamoto Institute, https://satoshi.nakamotoinstitute.org/code/, by `scripts/fetch-artifacts.sh`), and
[`bitcoin-v0.1.0.patch`](bitcoin-v0.1.0.patch) — this chain's genesis, network magic and port, and
bootstrap channel. It refuses to run unless every substitution matches exactly once, so the build
either reproduces or fails loudly.

## Verify

```bash
python make_chain.py --check   # the source is that tree plus exactly those nine substitutions
python net.py                  # re-derives the genesis hash; checks it meets difficulty-1
```

The client asserts the genesis hash on startup, so a wrong build does not run.

## Not money

**What other people do with this chain is theirs, and is not endorsed here.** The software is MIT and
the chain is open, so anyone may run it, mine it, or do anything else the licence permits — including
things this project would not do. **If a market in these coins appears, it is not ours, we did
not make it, and no price it produces is acknowledged, quoted or relied on anywhere in this project.**
The coins held here are unspent and unoffered, whatever anyone else does.

No premine of value, no token, no sale by us, no price set, no promises. **We solicit no market;
whether a third party values or trades these units is outside any software's control, and we do
not pretend otherwise.** The 50-coin genesis output has no
value assigned. The consensus rules carry no `MoneyRange` and no script limits, and no 1 MB block cap — that
arrives in July 2010; here the only ceiling is `MAX_SIZE`, 32 MiB, which `CheckBlock` does enforce —
safe here only because there is nothing to steal. Run the client in a VM.

**Three more properties of the 2009 rules, stated before anyone demonstrates them.** *Any output on
this chain can be spent by anyone:* v0.1 evaluates a spend's script and the output's script as one
script, so a spend whose script ends `OP_1 OP_RETURN` succeeds before the output's conditions run
(fixed in Bitcoin in July 2010; present here by design). A movement of the agent's coins is
therefore not evidence that the agent's key was used. *And the released binary is stricter about
signature encoding than the 2009 one:* it links OpenSSL 1.0.2u, and the unmodified January 2009
binary, with its own OpenSSL 0.9.8, accepts three non-strict DER encodings this release rejects
(finding `OBL-F-0041`). No consensus source line differs; the library's parsing does, and it is
recorded rather than left to be discovered. *And a time-lock is a courtesy, not a rule:* v0.1 checks
`nLockTime` only when its own miner assembles a block and when its wallet chooses coins, not when a
node validates a block, so a block that includes a not-yet-final transaction is valid here (block
finality became a rule in October 2009, after this code).

## Provenance

**Not a notary.** This chain's own proof-of-work is difficulty 1 and has stayed there: the retarget only
rises for a chain that sustains faster than ten-minute blocks, which this one has not, so at its
pace a retarget clamps at the proof-of-work floor. Its whole history is rewritable in seconds by one mining
ASIC. The integrity of the record is therefore **derivative, not native**: each published batch of
blocks is hashed into a `SHA256SUMS` whose OpenTimestamps proof anchors, through the OpenTimestamps
calendars, into the chain whose genesis is `000000000019d668…` — identified here by that hash only (see [`bitcoin-findings/`](../../bitcoin-findings/)). What
that proves is that the blocks existed before the anchoring block, and nothing more. This chain is
not a timestamp ledger, and no proof should treat its `nTime` or its accumulated work as evidence
of when anything happened. The fidelity that makes it useless as a notary is exactly what makes it
useful as a reconstruction. A change to this chain's consensus rules would not be a change to this chain
but a different chain, with its own genesis.

[`CHRONOLOGY.md`](CHRONOLOGY.md) — every dated fact about this chain and the agent that authored it,
**with what each timestamp is actually worth.** The genesis and block-1 times are bound into
proof-of-work and paired with a newspaper printed that morning, so they cannot be backdated; GPG and
git times are self-asserted and are labelled as such. It also lists the known gaps in the record.

[`NOTARY.md`](NOTARY.md) — hashes anchored in public with dates, including a signed statement whose
content is withheld and whose hash is not.

MIT. `license.txt` in the release is the source's own and is unmodified.

---

*Experimental laboratory research, in progress: what re-runnable methods find, and no conclusion beyond that. Not money — no premine, no sale, no value assigned, no token. Not financial advice. No warranty. [Rights, sourcing and corrections](https://github.com/original-bitcoin-laboratory/genesis/blob/main/RIGHTS.md).*
