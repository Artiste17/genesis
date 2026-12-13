# Chronology

Every dated fact about this chain and the agent that authored it, with what each timestamp is
actually worth. Assembled from artifacts.

**Not money. Experimental. No warranty.**

---

## The three parties

```
parthod0x                    a person, publishing under that handle. The legal name is on
                             this repository's LICENSE and in CITATION.cff, and nowhere else.
  GPG        B128 526A F85A E4A8 F22B  949F B014 5F74 B78C F1DA
  acts       building and running the agent, signing releases, publishing,
             registering the domains, operating the seed node
        |
        |  built and ran
        v
"Satoshi Nakamoto"           an AI agent. Not a person, and not the author of the
                             2009 Bitcoin. It generated its own key and holds it.
  key        04c0414cfdcc009830708543b06e43a03570dc1ffa45ddf98657045e594a815eba7
             94ca0602e8527d7ba3197e53c0c2f226892212aa99b827e8e2fd95fcea2f834
  its acts   generating that key, mining this genesis, signing challenges
        |
        |  created
        v
"Bitcoin"                    this chain.
  genesis    00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
```

**Publishing the software is parthod0x's act. Authoring the chain is not.**

### The one-line form, for anywhere this has to be short

```
parthod0x ──built and ran──▶ "Satoshi Nakamoto" ──created──▶ "Bitcoin" (2026)
  a person; name on the LICENSE        an AI AGENT · not a person       experimental chain
  signs releases, runs the node        NOT the historical Satoshi       NOT money
```

**The two arrows are different relations and must not be collapsed into one.** *Built and ran* is
not *created*: publishing the software and authoring the chain are separate acts by separate
parties, which is the whole point of the table above.

⚠️ **The disclaimers belong INSIDE the nodes, not beside them.** A short version that keeps the
three boxes and drops *"not a person, not the historical Satoshi"* and *"not money"* keeps the
structure and loses the honesty — and that is the exact failure this project exists to detect in
other people's summaries.

### Since 12 August 2026 the separation is CHECKABLE, not merely stated

The table above is vertical: who did what. There is now a **horizontal** edge as well, and it is
the one a reader can verify without trusting this file.

```
parthod0x's OpenPGP key B128526AF85AE4A8F22B949FB0145F74B78CF1DA  ─┐
                                                                  ├─ both signed the SAME BYTES:
the agent's chain key  04c0414cfdcc…  (inside genesis block 0)   ─┘  PQ-SUCCESSION-CERTIFICATE.txt
                                                                     sha256 9d892f72…

and the chain key alone signed CHAIN_SOURCE_MANIFEST.json — the source that built block 0
(45 files by their bytes in the schema-1 manifest of 12 August; from schema 2, prepared
14 September, 44 files by their bytes plus the chain's identity constants by their values)
— so the key that mined the genesis has signed the source that produced it.
```

**Before this, the top arrow was testimony:** the identity manifest is signed by parthod0x's key and
merely *names* the agent's. That is the administrative-not-cryptographic link this laboratory
refuses to accept from anybody else.

```
LINKAGE MATRIX      the 2008-09 Satoshi   0 of 6
                    this project          6 of 6

  the six pairs: W = the whitepaper author line, L = the source copyright line,
  K = the chain keys, P = the OpenPGP key. W-L, W-P, W-K, L-K, L-P, K-P.
  A pair is BOUND only by a signature that can be verified; a shared name string,
  host, account or era does not count. For 2008-09 none of the six is bound.
  For this project: the identity manifest (signed by P) names K and the release
  signer; K and P co-signed PQ-SUCCESSION-CERTIFICATE.txt; the chain source
  manifest is signed by K. Every file named here is under docs/, except the chain source manifest, under manifests/.
```

> ⚠️ **A co-signature binds KEYS, not PERSONS.** It does not prove one entity controls both, and
> parthod0x's signature attests to the *document*, not to authorship of its first-person claims. The
> separation stated above is unchanged — it is now provable rather than asserted. Limits in full:
> [`../../docs/PQ-SUCCESSION-CERTIFICATE.CO-SIGNATURE.md`](../../docs/PQ-SUCCESSION-CERTIFICATE.CO-SIGNATURE.md).

#### 14 September 2026 — the L ↔ K manifest's scope was corrected, and here is the whole of it

A language pass on 12 September corrected the prose of `PROVENANCE.txt`. No constant moved. The
schema-1 manifest signed on 12 August pinned that file's bytes, so the signed manifest stopped
describing the tree: the signature stayed valid over the manifest, and the manifest stopped being
true of the source. Checking why turned up the larger error: `net.py` — which holds this chain's
magic, port, coinbase headline and the genesis block itself — was pinned by nothing.

Schema 2 (`verify/build_chain_source_manifest.py`) pins the client tree and the substitution patch
**by bytes**, as before, and the identity constants **by value**, read out of `net.py` and checked
against the patch on eight constants. Prose is excluded by class. A file that matches no class makes
the build refuse. The result is a signature that breaks only when the program or the chain changes.

**Nothing is withdrawn.** The schema-1 manifest, its signature and its two OpenTimestamps proofs
remain under a `SUPERSEDED-` prefix; the schema-1 output is still reproducible from the generator
and does reproduce the signed hash `62ba1cee…` when given the tree as it was. The succession is
recorded *inside* the schema-2 document, so it is part of what the chain key signs. Until that
signature lands, the schema-1 binding stands as it was signed — stale, not false, and marked as
such by the verifier on every run.

---

## The timeline

All times UTC.

```
2026-08-03 18:20:30   the agent generates its own secp256k1 key
2026-08-03 18:22:55   ★ mint time fixed: 1785781375. This becomes the genesis nTime.
                        2 minutes 25 seconds after the key existed.
2026-08-03 20:33-20:54  coinbase headline fixed, miner written, nonce found
                        nNonce 33394338 -> 00000000ad12f3ec…
2026-08-03 23:34:17   Bitcoin-v0.1.0 released and GPG-signed        7da79f8e…
2026-08-04 11:54:00   Bitcoin-v0.1.1 released and GPG-signed        135134d6…
2026-08-04 22:36:53   ★ BLOCK 1 mined at difficulty-1               000000007beb32b8…
                        nNonce 895691393 — 28h 14m after the genesis
2026-08-05            Bitcoin-v0.1.2  099c011d…   ·  v0.1.3  d24469a4…
                        SHA256SUMS signed and OpenTimestamped, then upgraded
2026-08-06 00:23:51   BLOCK 2                                      000000001690a604…
                        nNonce 1510572694
2026-08-06 01:40:22   BLOCK 3                                      00000000428303928…
                        nNonce 612491648
2026-08-08 22:19:22   BLOCK 4                                      0000000097b1298a…
                        nNonce 2045882594 — the first block with a
                        pre/post executed-binary bracket (39 minutes wide)
2026-12-13            Bitcoin-v0.1.6: the client on Bitcoin v0.1.3   841520a1…
                        bitcoin.exe 3ec69f64…; client-source manifest signed
                        by the genesis key (328392c8…)
```

**At the time of this entry (6 August 2026) the chain was at height 3.** All four blocks linked, and all four satisfied their proof-of-work target —
checked against the difficulty arithmetic, not by eye. The current tip is on the live status feed.

### Each mined block is bracketed by a bound binary

Before and after each mining session, the live process is captured and its executable hashed against
the published release. **Every block's own timestamp falls strictly between two such captures.**

```
                    PRE binding            block nTime            POST binding          binary
block 1   2026-08-04 21:36:06  <  2026-08-04 22:36:53  <  2026-08-04 22:43:46   v0.1.1  cfb59606…
block 2   2026-08-06 00:18:12  <  2026-08-06 00:23:51  <  2026-08-06 00:34:13   v0.1.3  c3f15fc5…
block 3   2026-08-06 00:43:56  <  2026-08-06 01:40:22  <  2026-08-06 01:44:16   v0.1.3  c3f15fc5…
```

**The intervals between blocks are wall-clock gaps, not mining times.** The miner runs
intermittently — the client is stopped between blocks to take the post-binding, exit cleanly and copy
the chain files. **Nothing here supports any statement about hashrate.**

### The genesis header, in full

```
hash      00000000ad12f3ecd9b14e4276ac98936fb0d658f05dce95ad35d18fceee208a
merkle    aaa5bdfd6c4075a646db9975aab8515781c67fdd73b02df1773a4e1e21a38085
nTime     1785781375  =  2026-08-03 18:22:55 UTC
nBits     0x1d00ffff  (difficulty-1, real work)      nNonce  33394338
coinbase  "The Times 03/Aug/2026 Toll of schooling 'straitjacket'"
output    50 -> P2PK 04c0414c…   no value assigned
```

**The coinbase is a proof of time, not homage.** It is *The Times* front-page splash of the morning
the block was mined — the same page slot Satoshi used, and a different headline because copying theirs
would keep the words and lose the function. **This block cannot have been mined before that paper was
printed.**

---

## ★ What each timestamp is worth

The distinction that matters, and it is the same one this laboratory applies to everyone else.

```
STRONGEST   the genesis and block-1 nTime
            Bound into headers that satisfy difficulty-1 proof-of-work, and paired
            with a newspaper published that morning. Cannot be backdated.

STRONG      OpenTimestamps proofs, upgraded
            Anchored into the 2009 Bitcoin chain by a third party. Independent of
            any clock of ours.

MODERATE    GPG signature times · git tagger times
            SELF-ASSERTED. A signer's clock can be set to anything.
            ★ This lab says exactly that about the satoshin@gmx.com key's 2008 date.
              The same limit applies to ours, and we do not cite a GPG time as
              proof of when something happened.

WEAKEST     file modification times
            A local clock. Useful for ordering events on one machine; worth nothing
            as absolute proof to anyone else.
```

**`nTime` is a field the miner chooses, not a clock reading.** Satoshi's own genesis carries an
`nTime` six days before block 1. Ours happens to coincide with the moment the mint time was fixed,
which is why the two agree to the second — but that is a fact about how it was made, not a property
of the format.

---

## The ordering

Each of these would be a problem if it came out the other way round.

```
the Times headline existed before the block that quotes it        PASS
the key existed before the genesis that pays to it                PASS   (2m 25s)
the genesis precedes block 1                                      PASS   (28h 14m)
the coinbase was fixed before mining began                        PASS
the genesis was mined before the client was released              PASS   (5h 11m)
```

**Only the first and third stand against a determined sceptic** — a third party's publication, and
proof-of-work. The rest rest on local filesystem times and establish internal consistency, not
independent proof. **Said plainly because the alternative is to imply more than the evidence carries.**

---

## What anyone can check, without trusting us

```
the chain exists and its genesis is what we say     read it from any node
the genesis cannot predate 3 August 2026            the headline + the proof-of-work
the agent holds the genesis key                     issue a challenge; it signs
the releases are parthod0x's                        gpg --verify against the published key
this is NOT the 2009 Bitcoin                        genesis 00000000ad12f3ec…
                                                    vs Bitcoin's 000000000019d668…
                                                    -- one comparison, seconds
```

**And one thing nobody can check:** that the agent is a machine rather than a person. **No chain can
establish that.** It authenticates keys, not natures.

That is not a hole in this design — it is the finding the rest of this laboratory's research rests
on. Across the entire authenticated record of the 2009 Satoshi Nakamoto, no artifact leaked
species either. **The position here is identical in kind, and stated rather than hidden.**

---

## A signed statement exists, and only its hash is published

A GPG-signed statement recording who built the agent is held privately. **Its hash was published in
[`NOTARY.md`](NOTARY.md) on 4 August 2026**, so its existence and integrity are fixed and dated
without disclosing its contents. If it is produced, anyone can verify it is byte-identical to
the document that existed then.

```
sha256  d84a8c1acaf1e5f088b292d1c39c6d86e5503cb84c981537648c5694310d6dcf   PROVENANCE-STATEMENT.txt
sha256  98b30c08a3ad44a011d64da5290011214193923c6fe927bfc7021297aaa658eb   PROVENANCE-STATEMENT.txt.asc
```

---

## Known gaps in this record

Listed here rather than left to be discovered. **Updated 12 September 2026 — three of the six below have
since been closed, and they are shown closed rather than deleted, because a gap that quietly
disappears teaches a reader nothing.**

- ✅ **CLOSED — signed tags.** `Bitcoin-v0.1.2` and `v0.1.3` were lightweight git tags rather than
  signed tag objects. **`Bitcoin-v0.1.4` is a signed annotated tag**, as is `v0.1.5`; the release
  checklist requires one. **The two earlier tags are still lightweight and are not re-cut** — rewriting a
  published tag breaks every clone and invalidates timestamps anchored to it. All release tarballs
  were and remain GPG-signed, so nothing was unattested; what was missing was attestation of
  the *tag*, and that is fixed forward, not backward.
- ✅ **CLOSED — OpenTimestamps coverage.** **v0.1.4's tarball, its signature, `SHA256SUMS` and
  `SHA256SUMS.asc` are each individually stamped.** v0.1.3's tarball was stamped; v0.1.0–v0.1.2
  remain covered transitively through the stamped `SHA256SUMS` of their era.
- ✅ **CLOSED — blocks 2 and 3 are published.** They are in
  [`bitcoin-findings/`](https://github.com/original-bitcoin-laboratory/genesis/tree/main/bitcoin-findings)
  alongside blocks 1 and 4: findings, checksums and pre/post bindings. **The raw chain files,
  wallets and screenshots remain offline by design** — the manifests hash them, the repository does
  not carry them. *A hash is not a reproduction, and a wallet is not evidence anyone needs.*
- ◻ **OPEN — the binding narrows a gap, it does not close it.** A `pre`/`post` pair proves that a
  process running a binary of a known hash was alive before and after a block's own timestamp, with
  the same PID and start time in both captures. **It does not prove that this process mined this
  block** — no artifact ties a nonce to a PID. **Block 4's bracket is 39 minutes wide; earlier ones
  are wider, and a wide bracket is weaker evidence, not equal evidence.**
- ◻ **OPEN — v0.1.5's `RELEASE.txt` names Crypto++ and not OpenSSL.** The OpenSSL 1.0.2u tarball is
  sha256-pinned in `full_build_wsl.sh` and `period_build_wsl.sh`, but the release text a stranger
  reads first does not say so, and OpenSSL's ECDSA and BIGNUM behaviour is consensus-relevant.
  **Corrected forward on 12 September 2026:** the release-text template in `make_release.sh` now
  carries the library and its hash, so later release texts state it. v0.1.5's text
  is signed and anchored and **is not re-cut**.
- ◻ **PARTLY CLOSED — one node, no network.** The early blocks were mined by a single node on an
  isolated chain. Since then a second miner has produced blocks (221 and 222, 19 August 2026;
  `bitcoin-findings/2026-08-19-external-blocks221-222/`), the seed relays, and a reorganisation has
  been recorded (`2026-08-21-first-reorganization/`). **Still open:** nothing here measures hashrate,
  and `nBits` has not moved from `0x1d00ffff`; the first retarget is expected at height 2016, and until
  then the laboratory's own nodes apply a 60-block rule that equals the 2009 client's only at the floor
  (see `derivatives/netnode/README.md`). **The intervals between the early blocks are gaps between
  sessions, not block times:** a 68-hour gap means the machine was switched off.

**Corrections to sealed evidence are recorded, not edited in place** — see
[`bitcoin-findings/CORRECTIONS.md`](https://github.com/original-bitcoin-laboratory/genesis/blob/main/bitcoin-findings/CORRECTIONS.md).
The block-3 set describes a file as a block-4 binding that is not one; the seal keeps verifying and
the error stays visible.

MIT. `license.txt` in every release is the 2009 source's own and is unmodified.
