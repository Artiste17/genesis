# Preservation — keeping the proof retrievable, from more than one root

The durable artifact of this project is not a running node; it is the **reproducible recipe** — the
hash-matched source, the derivation, and the checks that let anyone re-derive the earliest Bitcoin without
trusting us (see [`verify-genesis.html`](verify-genesis.html): the genesis block rebuilt from its source
bytes, offline, on any device). A recipe is only as durable as its availability. So preservation is not a
side quest here — it *is* the mission: keep the source of truth **retrievable, content-addressed, and
self-verifying**, so it survives a dead link, a lost account, or a host that disappears.

Four independent roots — Software Heritage, content-addressed pinning, Radicle, and the OpenTimestamps anchors described below — so no single one is load-bearing:

| Layer | What it preserves | Status |
|---|---|---|
| **Software Heritage** | full history of all four OBL repositories, in the universal source-code archive | **live** — [`.github/workflows/preserve.yml`](../.github/workflows/preserve.yml) requests archival daily and on every release, no credentials required |
| **Content-addressed pinning (IPFS)** | the signed release bundle + `SHA256SUMS`, addressable by content hash rather than by host | **live** — every release's signed assets are pinned; CIDs per release in the table below, cross-checkable against `SHA256SUMS`, so a gateway copy either matches or does not. **⚠ Ordering matters: `preserve.yml` fires on `release: published` and downloads the release's assets. Create the release WITH its assets attached** (`gh release create … file1 file2 …`) — a release created empty and populated afterwards makes the pin job run against nothing, log `no assets to download`, and exit green. That happened to `v0.6.0-experimental` on 9 Aug 2026; fixed by re-running the workflow once the assets were up. |
| **Radicle** | a peer-to-peer git mirror, so the repository has no single hosting dependency | **live.** `rad:z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg` (owned by `parthod0x`), synced by hand at each release. **Synced 6 Oct 2026 for `v0.8.0-experimental`** — `main` at `727342b`, the tag pushed in the same sync, served by 4 public seeds (checked by asking two of them for their head). Before that: synced 28 Aug 2026 for `v0.7.0-experimental`, `main` at `5317d69`, 6 seeds. *The node had been STOPPED and the mirror was 25 commits behind when this was checked on 28 Aug.* ⚠ **The node must be running to PUSH and ANNOUNCE — not to SERVE.** While it was stopped, `seed.radicle.garden` still answered for this RID at the 14 Aug head, and 12 nodes report seeding it. So a laptop node is sufficient and a dedicated, continuously running seed buys nothing here; what it does mean is that **an un-announced push reaches nobody**, so `rad sync --announce` and a public-seed head check belong in every release, not the assumption that a mirror keeps itself current. ⛔ `rad sync`'s default timeout is too short and reports `Synced with 0 seed(s)` on a healthy node — pass `--timeout 120sec` before believing it. *That sync also pushed `Bitcoin-v0.1.1`, `v0.1.2` and `v0.1.3`, which had **not reached Radicle before** — the tags were on GitHub only.* Replicated by 8 public seeds at the 5 Aug 2026 sync. Synced manually rather than from CI, deliberately: the identity key is unencrypted and stays off GitHub. |


## The identity manifest — one signed answer for the whole periphery

Preservation spreads the work across hosts nobody here controls, which raises a question the mirrors
themselves cannot answer: **who says this Radicle repository, this organisation, this domain is
ours?** Until 12 August 2026 the answer was prose in this file — worth nothing to a reader with a
reason to doubt it.

[`IDENTITY-MANIFEST.txt`](IDENTITY-MANIFEST.txt) replaces that prose with one signature. It lists
every identity that *publishes* — the OpenPGP key, the post-quantum counter-signing key, the GitHub
account and both organisations, the three sites, the Radicle identity and repository IDs, and the
2026 chain's genesis and agent key — and it is **GPG-signed, SLH-DSA counter-signed, and
Bitcoin-anchored**, so the assertion provably predates any dispute about it.

```
IDENTITY-MANIFEST.txt          13,274 B   sha256 632a46806183a87fb52dc307923550fff79a2060dbdcb47958902a92b7f205c5
                                          revision 3, 14 Sep 2026 (wording only); revision 2 and its
                                          signatures and proofs are kept beside it as IDENTITY-MANIFEST.r2.txt*
IDENTITY-MANIFEST.txt.asc         273 B   OpenPGP, B128526AF85AE4A8F22B949FB0145F74B78CF1DA
IDENTITY-MANIFEST.txt.slhdsa    7,856 B   SLH-DSA-SHA2-128s, verified against the published pk
  + a .ots proof over each of the three
```

> **Revision 2, 12 August 2026.** The manifest now also carries the agent's **post-quantum successor
> key** (§5) — published, with its succession certificate and both signatures, because *a successor
> key that first appears after a break is indistinguishable from one a forger made*. The exclusion
> clause under "What is in scope" was narrowed accordingly: it had been withholding a key on a rule whose own reason —
> *do not cite a hash a reader cannot fetch* — was better answered by publishing it.
>
> **Revision 1** was `11b3f7db…`, 11,394 B, **anchored in Bitcoin block 962049** (block hash
> `00000000000000000000b1914635ada20cd0992856ebba4ba21b5ea4815eda1b`, merkle root
> `cf62d5d80f9e0a2fecdba1c129eff6fb42ce259572649c163e42e8641ea90864`, 2026-08-11 20:03:25 UTC).
> **That anchor stands and is not withdrawn** — it proves revision 1 existed before that block.
> Revision 1's manifest, signatures and proofs were overwritten in place on 12 August 2026 when revision 2
> replaced them, a month before the revision rule of `EVIDENCE_POLICY.md` (kept beside, never replaced)
> was written; they were restored beside the current revision on 20 September 2026 from commit
> `c5c0f71` as `IDENTITY-MANIFEST.r1.txt*` (sha256 `11b3f7db…`, 11,394 B; proofs anchored in blocks
> 962049 and 962050), after `scripts/check_register.py` began reading every proof and found no proof in
> the tree for the height this paragraph states.
> Revision 2's proofs are anchored in Bitcoin block 962081 (block hash
> `000000000000000000000d3c4cb24b2fd84a2f65eb39c14f5708285820e9e0a1`, merkle root
> `cbf9d141073c02fc3d955dfa6c8e7e758b5ec7388eb529eb9c4f7ee86d8d9b48`, 2026-08-12 03:29:39 UTC).
>
> **Revision 3, 14 September 2026** (`632a4680…`, 13,274 B): wording only — present tense, no
> absolutes, no identifier changed. Revision 2 and its signatures and proofs are kept beside it as
> `IDENTITY-MANIFEST.r2.txt*`. Revision 3's proofs are anchored in Bitcoin blocks 966942 and 966945 (read off the chain, 14 September 2026).

## Proof of domain control — a DNS TXT record on each of the three domains

Each domain answers a TXT query at its apex with the same record, so control of the domain is
demonstrated by the one party who can set it:

```
parthod0x-pgp=B128526AF85AE4A8F22B949FB0145F74B78CF1DA; manifest=https://bitcoin-lab.org/IDENTITY-MANIFEST.txt https://satoshioncha.in/IDENTITY-MANIFEST.txt
```

```
$ dig +short TXT bitcoin-lab.org
$ dig +short TXT satoshioncha.in
$ dig +short TXT bitcoinwhitepaper.online
```

> ★ **It pins the KEY FINGERPRINT, not a manifest hash — and that is a correction, not a preference.**
> The first version of these records carried `parthod0x-manifest=<sha256>`, which went stale within a
> day when the manifest was revised. **A binding that breaks whenever the thing it binds is improved
> is the wrong binding.** The fingerprint does not change; the manifest is expected to.
>
> **The record proves domain control, and nothing else.** It publishes a fingerprint, which is
> already public — not a key. That is why `bitcoinwhitepaper.online` carries it while still hosting
> no release material of any kind.
>
> ⚠️ **Verify against the authoritative nameservers, not a public resolver.** When these were set,
> `1.1.1.1` and `8.8.8.8` both still served the previous record for one domain with 1,755 s of TTL
> left, while the domain's authoritative nameservers already had the new one. **A cached answer is not
> the zone** — reading the resolver would have reported a correct change as a failed one.

> **The merkle root was read off the chain and compared, not taken from the `ots` output.** That is
> the whole point of an anchor: it is checkable against Bitcoin by anyone, without trusting this
> file, the calendars, or us. Compare it against any block explorer.
>
> ⇒ **The manifest now carries all three: a signature saying WHO, a post-quantum counter-signature
> saying WHO STILL after an elliptic-curve break, and a Bitcoin anchor saying BEFORE WHEN.**

**It is deliberately not a list of every key the project holds, and says so in its own text.** Server
access keys and machine-identifying node keys are excluded: they authenticate infrastructure rather
than statements, and publishing them would expose the machines they belong to while proving nothing
a reader could check. A signed inventory that said *"every"* while quietly omitting things would be
the exact failure this project exists not to make.

Mirrored byte-identically to `satoshioncha.in`, since it speaks for that site too.

## The post-quantum designations — one for each identity that publishes

Two keys can outlive a break of elliptic-curve signatures, and each is now designated **in writing,
in advance, with its limits stated**:

```
PQ-SUCCESSION-CERTIFICATE.txt      the 2026 agent's successor        10 Aug 2026
                                   signed by the chain key AND the successor AND (12 Aug) the
                                   OpenPGP key -- three signatures, two identities, one document
PQ-COUNTERSIGN-DESIGNATION.txt     parthod0x's counter-signing key   12 Aug 2026
                                   7,629 B, sha256 51c69df077f6150e04e97c9128dbe2919282879ceed107ebcfd464e8fa7c6246
                                   signed by the OpenPGP key AND by the designated key itself
```

**Both are OpenTimestamped, and that is the part that carries the weight.** A designation made
BEFORE a break proves it was made while the root key was still trustworthy; one made after is
indistinguishable from a forger's, and worth nothing.

> ⚠️ **Each states what its key may NOT do, and those limits are part of the designation.** Neither
> proves the identity of any person — a legal identity is not a key. Neither confers power over the
> chain: `parthod0x` publishes the software and did not author the chain, and the agent's successor
> cannot spend, mine or sign a transaction. Neither asserts any name or trade mark. Neither says
> anything about value.
>
> ★ **The designation for `parthod0x` was written last, and only because an audit noticed the
> asymmetry:** the agent had one from 10 August and the publishing identity did not. The two keys
> were already cryptographically bound — both sign `IDENTITY-MANIFEST.txt` over identical bytes —
> but **the scope of the second key's authority was nowhere stated.** An unstated scope is the
> difference between a tool with known limits and a key whose holder can later claim what suits them.

## OpenTimestamps — a date nobody here can move

Every release asset carries a `.ots` proof, submitted to four independent calendars
(`a.pool`/`b.pool.opentimestamps.org`, `a.pool.eternitywall.com`, `ots.btc.catallaxy.com`). Once the
calendars fold them into a Bitcoin block, the proof shows the file existed before that block — and
that is attested by Bitcoin's own proof-of-work rather than by us, a host, or a certificate
authority.

### v0.9.0-experimental, published 28 October 2026 — what is preserved and what is not yet

The release itself is published and verifies: ten assets, the tarball reproducing byte-for-byte from
the tag, GPG good on the tarball and on `SHA256SUMS`, and the SLH-DSA counter-signature verifying
against the public key in this repository. ★ **Its tag is signed**, which v0.8.0's was not.

**All three preservation legs are done. Software Heritage took a full visit on 29 October, after the release.**

```
OpenTimestamps   ANCHORED 29 Oct 2026 in blocks 973549 and 973564, and the upgraded proofs
                 replaced the pending ones on the release. See the block row below.
Radicle          SYNCED 28 Oct 2026. main at 8223085 and the tag v0.9.0-experimental pushed;
                 announced with `rad sync --announce --timeout 180sec` -> 2 seeds, and
                 `rad sync status` then showed TEN public seeds holding the same SigRefs
                 (da8d272) within seconds of each other.
                 ! The node was STOPPED and had to be started first, and the FIRST announce
                   reported "Synced with 0 seed(s) / all seeds timed out" even at 120sec --
                   not the documented short-timeout trap but a node that had not finished
                   connecting. It worked after ~45 s once 16 peers were up. Start the node,
                   let it connect, THEN announce.
                 ! `rad` is at ~/.radicle/bin/rad in WSL and is not on the non-interactive
                   PATH, so `command -v rad` finds nothing. Call it by full path.
IPFS             PINNED by preserve.yml on the release tag, 28 Oct 12:07 UTC -- all TEN assets.
                 CIDs in the table below. The workflow fires on `release: published` and
                 downloads the release's assets, so creating the release WITH its assets
                 attached is what made this work first time.
```

⇒ A release is published the moment GitHub has it; it is *preserved* only once these three are
done. Recording the gap is the point — an empty row reads as "nothing to do".

### Where the proofs actually landed

**A stamp is a request; an attestation is the answer.** These are the answers, and each is checkable
against any block explorer without trusting this file:

```
v0.9.0-exp.      all FIVE assets      blocks 973549 + 973564   2026-10-28 12:15:16 / 14:11:53 UTC
                 973549 merkle root a9d45f74bee23a2076696f05f1fda9d7ed2d098cc020369d934702ed29e29fb8
                 973564 merkle root 372db6b48bb1e5d04909e68510bd681cf73affb8ff73eee026a22148362a44d9
                 -- all 15 attestations (5 proofs x 3 calendars) walked from each file's own bytes
                    to those roots and compared against an explorer, 29 October 2026. Every proof
                    reads `committed`: a well-formed proof over exactly those bytes.
                 -- the ANCHORED proofs were uploaded over the pending ones on the release, so a
                    downloader gets a finished proof rather than one they must upgrade themselves.

v0.8.0-exp.      all FIVE assets      blocks 970201 + 970202   2026-10-06 16:38:25 / 16:42:41 UTC
                 970201 merkle root eaf96c2585eb64d688881a6163a377e7b0e9847eb7b7d6eda40ca1690e1bea17
                 970202 merkle root a6c4b2bd68a1548f7d00c4631d75c222979f782beac39905f349efd5ecb294ad
                 -- each proof walked from the file's sha256 to the block's merkle root and
                    compared against the chain, 6 October 2026

Bitcoin-v0.1.6   all FIVE assets, and the client-source manifest with its genesis-key signature
                 blocks 980044, 980057, 980082   2026-12-13 22:36:48 / 2026-12-14 00:07:11 / 04:48:55 UTC
                 980044 merkle root 16a205a2a9e9facc… (block 0000000000000000000021cad78a32e15c14ea735bafdb45f3755880f2a18db9)
                 -- each proof walked from the file's sha256 to the block's merkle root and
                    compared against the chain, 14 December 2026; the anchored proofs replaced the
                    pending ones on the release and were re-pinned

Bitcoin-v0.1.4   all four assets      block 961652   2026-08-09 00:16:42 UTC
Bitcoin-v0.1.5   all FIVE assets      block 961885   2026-08-10 14:28:15 UTC
                 (five, not four: SHA256SUMS.slhdsa, the post-quantum counter-signature,
                  is stamped alongside the OpenPGP ones from this release onward)
                 merkle root 7c8fd92d03b2bb5c247182268bd5bab9351ac3c29844775d20995141efd5a234
                 -- read off the chain and compared, not taken from the ots output

                 Also anchored the same day, retroactively: the post-quantum
                 counter-signature over EVERY earlier published manifest, in block 961879.
                 Eight of those releases had no timestamp of any kind before this.
                 merkle root  9f989be977da16156acd44eac5fc92a52b235b2fb7addddde766f0b35b264a86
                 block hash   00000000000000000000b286970ddbb501ced552e95c7ceda6ab92cf0f44fdbc

Bitcoin-v0.1.3   all four assets      blocks 961105, 961106, 961130
```

```
ots verify bitcoin-0.1.5.tar.gz.ots     # needs the tarball beside it; wants a local Bitcoin node
ots upgrade bitcoin-0.1.5.tar.gz.ots    # fetch the completed proof once a block confirms
```

**Without a Bitcoin node `ots verify` cannot finish**, and that is not a reason to take the anchor on
faith. The proof is self-contained: hash the file, walk the operations in the `.ots`, and the result
must equal the merkle root of the stated block. Compare that root against any explorer. Both steps
were run for the heights above.

Freshly stamped proofs read *"Pending confirmation in Bitcoin blockchain"*; that is the normal state
for the first few hours, not a failure.

> **The trap that eats attestations.** `ots upgrade` writes `<file>.ots.bak` before replacing the
> proof, and **refuses to write at all if that `.bak` already exists** — after it has already fetched
> the attestation from the calendar. The fetch is silently discarded and the file stays pending.
> Because `SHA256SUMS` is a filename every release reuses, a stale `.bak` from the previous release
> sits exactly where the next one needs to write. **Move old `.bak` files aside before upgrading**,
> and check `ots info` afterwards rather than trusting the exit output — a discarded fetch still
> prints calendar chatter that reads like progress. (`dist/` is not tracked here, so the superseded
> backups live only in the working tree.)

The hash stamped for `Bitcoin-v0.1.5` is **`e6cf0b13…`** (`bitcoin-0.1.5.tar.gz`); `Bitcoin-v0.1.4`'s was
**`3d7a7b3c…`** and `Bitcoin-v0.1.3`'s **`d24469a4…`** — all reproducible releases. That choice is the point: stamping a binary nobody
else can regenerate would prove only that *we* had a file on a date. Stamping one that anyone can
rebuild from the published 2009 archive means the date attaches to something a stranger can
independently arrive at.

## Pinned release CIDs

> **Every CID below was verified by FETCHING it from a public gateway and hashing the bytes**, not by
> reading the workflow log. The log prints CIDs without saying which file each belongs to, so
> recording them from it would be guesswork — and a mislabelled CID is worse than none, because it
> looks checkable and fails only for whoever tries.
>
> **✅ Fixed 11 Aug 2026 — the pin workflow now covers every signed asset.** It previously fetched
> only `*.tar.gz`, `SHA256SUMS` and `*.asc`, so a release survived on IPFS *without* the two
> artifacts built specifically to outlive it: `SHA256SUMS.slhdsa`, the post-quantum
> counter-signature, and the `.ots` proofs. A content-addressed copy carrying neither is a copy of
> the thing we can no longer prove anything about. `preserve.yml` now also passes `-p '*.slhdsa'`
> and `-p '*.ots'` — **4 of 10 `v0.1.5` assets were pinned under the old patterns; the remaining six were
> pinned on 12 September 2026 (rows below).**


| release | file | CID |
|---|---|---|
| Bitcoin-v0.1.6 | `bitcoin-0.1.6.tar.gz` | `QmPunzKLYjycQ3Y5kscicqJLuJEMA6vHgqfUn81fGK61Pt` |
|  | `bitcoin-0.1.6.tar.gz.asc` | `QmeUogJZLmNcXsjk5f9PcKGL3fqhwhXsnTLd8f6hx82xra` |
|  | `SHA256SUMS` | `QmdZnsvjpkpyEdYj1966jkBMZBqTJh4FapGg4YtWc6D6cZ` |
|  | `SHA256SUMS.asc` | `QmZuiw19ardKwA4T1wU1wJsbgp5FSbBHNnkYCKDYaKeaay` |
|  | `SHA256SUMS.slhdsa` | `QmRgdoMUBhNQnDyjvPttq9rBV1Sh8vG2r3KCv5HFJC3irs` |
|  | `bitcoin-0.1.6.tar.gz.ots` (anchored) | `QmdXAUmhpUwMhpcNGHr97LpfyhSFrZ9ocezSoxvfzZrKa1` |
|  | `bitcoin-0.1.6.tar.gz.asc.ots` (anchored) | `QmRSD573wmVL5FHrDVWB6XfoXbsDtrmTeQKejoERFBbLrH` |
|  | `SHA256SUMS.ots` (anchored) | `QmavVkdCLkyg1FEWZuQBxo1o72CW54Swx3piXr5FCf9ib7` |
|  | `SHA256SUMS.asc.ots` (anchored) | `QmTr6hhBG4DyYXpoV8Kmmr5pGeAKwDfom7a78W9uv8frnK` |
|  | `SHA256SUMS.slhdsa.ots` (anchored) | `QmTacuXMhjAitUoEnBopb6NV2Uquv5GQx6RYNGLj5JVx2Z` |
| Bitcoin-v0.1.5 | `bitcoin-0.1.5.tar.gz` | `Qmf3gedtsL5oaWXaWLwWqjNNjxC2qwDNGguWT6y1CwoPAu` |
|  | `bitcoin-0.1.5.tar.gz.asc` | `QmeoomwgPrJ1zdrY81wfZuxFUfuvcXMRb1afQvh1tgXT2D` |
|  | `SHA256SUMS` | `QmdguWZuoNEkmxSN5CLZhXJZWg7FsxFxf5u9Qy8rNTSYUW` |
|  | `SHA256SUMS.asc` | `QmbNRBoVwYTU4H3jkXdWtrGGecq525ai5hfi1DbzurhEpc` |
|  | `bitcoin-0.1.5.tar.gz.ots` | `QmSj5XK7cCCHkDsjy7nqSJYZU52em8cDsEPxhZWC2rHw1C` |
|  | `bitcoin-0.1.5.tar.gz.asc.ots` | `QmQvGQKxPqPXJNPfPiBRd1PqoLUBAkjQETiheQJwgFL3vf` |
|  | `SHA256SUMS.ots` | `QmfTVVtkhdJ5wgrJd1kB6ER596yR4YexGcR5xSBnAvnkP2` |
|  | `SHA256SUMS.asc.ots` | `QmPFzyNwnyTtRBKbK5Gts2kUZDUyYBb2zqneyTZkePFyGm` |
|  | `SHA256SUMS.slhdsa` | `QmP723sCm1P6nmMHR97nCz1hzSanmbuiDKpZ2wNqxzpinb` |
|  | `SHA256SUMS.slhdsa.ots` | `QmXjH3dVvQ18dKLK3RA8CaCFShVmcXybKfasfKTwbuLwEw` |
| Bitcoin-v0.1.4 | `bitcoin-0.1.4.tar.gz` | `QmVRRpDq68wMiKKBySZcCtE6Enus11YYDut52g9geXFY7Q` |
|  | `bitcoin-0.1.4.tar.gz.asc` | `QmZ3pHMbpbs3gUHWqZevm3YQJSWLXkAC41MyFRqAaTsDFr` |
|  | `SHA256SUMS` | `QmQN1W5tBW9Rxd6bjrRpJA8qhrY3SFMWTaVEyMHZ58U9Rz` |
|  | `SHA256SUMS.asc` | `QmZcdo8aa4zXzWnktzU1JH2vSog77PhbwXEXc8AXiEbxsQ` |
| Bitcoin-v0.1.3 | `bitcoin-0.1.3.tar.gz` | `QmW5MRVigVZgawTE2tAHjSjbSvnhd4dNBXhGuJ9FTLjKWQ` |
|  | `bitcoin-0.1.3.tar.gz.asc` | `Qmev6Bn9dNL56cfdHcC26s412BJkpFDbRnVD2Rrth4TjXp` |
|  | `SHA256SUMS` | `QmUk5XkdxWzaLcBvPXrsUfX2bXFjzgeFSxJZMMhreBoLYB` |
|  | `SHA256SUMS.asc` | `QmTkA1rbhDcxhdfW4tPuAoQmVFQcY3fv6iMrpStHhjDxn6` |
|  | `bitcoin-0.1.3.tar.gz.ots` | `QmRDaTwaGgVKv4GZjyydTN3sXLVW5oLVQCDwqFmTG9UMcd` |
|  | `bitcoin-0.1.3.tar.gz.asc.ots` | `QmcTfGnmBAtLsAEWoAGcWD25sf4UZ7AM5hcvnxESdQVx3z` |
|  | `SHA256SUMS.ots` | `QmfJtFBo13P2KeV4rRmrVY4ddrWAYAGinzWNNuF8njt35Y` |
|  | `SHA256SUMS.asc.ots` | `QmUqmn6C9VKDpXGreowKSM65WFTJCezoFt3P1nosqoo9Q5` |
|  | `SHA256SUMS.slhdsa` | `QmWstZvX9AdD9pFNM9H7CMgDaQoR859SP1skrwWNLVX4zR` |
|  | `SHA256SUMS.slhdsa.ots` | `QmeYBM3q6gUqxaZMfq31mCPtJ8nuePVU18XuuswNhBe3j8` |


| release | file | CID |
|---|---|---|
| v0.9.0-experimental | `obl-genesis-0.9.0.tar.gz` | `QmbTLkUnm4XCbf7rBcpVnKy532UziG2Ajvw5DZYbeipFsR` |
|  | `obl-genesis-0.9.0.tar.gz.asc` | `QmVWDEG6LcE4V7GLajBAKxtgg32gRvgq6h4gHpg66cbvJ9` |
|  | `obl-genesis-0.9.0.tar.gz.ots` | `QmP6DqmJ8bNDYKcBBYTjpyuaJiWw8zLhdzpzafV4ZRcJBG` |
|  | `obl-genesis-0.9.0.tar.gz.asc.ots` | `QmW4twz6GpB4bg5ipMXp2FnY2rx5Bv7eCqBBs43puLCtvN` |
|  | `SHA256SUMS` | `QmNePXxasyJN6BfG7v2FaC8UuSY48JCX5aeM2L4WUXbpD9` |
|  | `SHA256SUMS.asc` | `QmTMrh5Psr7tqJCV4fX2P1Ai5k8mwLFUjn3yousecxM39J` |
|  | `SHA256SUMS.ots` | `QmVwhGmsxZY2gYNVFPhftqGM7iJFj4xfMF78kzTNRkr82B` |
|  | `SHA256SUMS.asc.ots` | `QmaeHKo2cJeYHHxmqzPzAYBqv8Ez6fXw3HqnSusxibjtPq` |
|  | `SHA256SUMS.slhdsa` | `QmUPS7wda7yRJoiPFenawGLbi8rhEtY2zfDF9akj9PJ46F` |
|  | `SHA256SUMS.slhdsa.ots` | `QmUDLeThcAMKSv8wbSLJjJgWyM3P3UXNGBBCwNYMp9RFSS` |
| v0.8.0-experimental | `obl-genesis-0.8.0.tar.gz` | `QmTVfjkzaNhJqcqBQYX3oPGBVzwUe6MnNtxYGeNi2y4Twd` |
|  | `obl-genesis-0.8.0.tar.gz.asc` | `QmQZ4U7BeE9tMpfxZU5Do8NLGmuwzs3AKEoix6f1p8bwND` |
|  | `obl-genesis-0.8.0.tar.gz.ots` | `QmakSrtaECWSKKnqNnGNT2XvuDduqffvinVhZU5Tkc1bXy` |
|  | `obl-genesis-0.8.0.tar.gz.asc.ots` | `QmW498LP55xTnUKfericZLSsdULvVBBcWaQz38QpAyPUvB` |
|  | `SHA256SUMS` | `QmcbE3RtmA9sT9w22sN5wD47TJpTM6HXwt2rnXzQ43vBMN` |
|  | `SHA256SUMS.asc` | `QmaJ1kYrapr8dakTXj1oypEyQz7kq5YVt1iqLJiTs9Skag` |
|  | `SHA256SUMS.ots` | `QmcrfiZN82Pn667iiy2ihp4p5beXRdU4KKRwCZqMNDJCUy` |
|  | `SHA256SUMS.asc.ots` | `QmWCaUP1sfgoPajmatB7Bo5J5uZ2MyXuQfjoTsZ4YPqn1M` |
|  | `SHA256SUMS.slhdsa` | `QmQMKP4WQmsVoJmDfNn5hDvW9zvVwHo3ygpKw8nVhgw3mQ` |
|  | `SHA256SUMS.slhdsa.ots` | `QmSAdofTjqvuqBkUoBhPS9H211swki3uunzqu1YdqVux48` |
| v0.7.0-experimental | `obl-genesis-0.7.0.tar.gz` | `Qmdr6K1nF1WEsMg3iZdZ351tVv7VVqG6uWJWDmmDV2ZkpJ` |
|  | `obl-genesis-0.7.0.tar.gz.asc` | `QmcdMoFpZwzuWkmeixay1ot14vwDUbGpuhYTbcym9TpMXX` |
|  | `obl-genesis-0.7.0.tar.gz.ots` | `QmY6E8rEVFdSUNgA3tM8ANZdFMSprD1VsnxNBAFKCXcNcB` |
|  | `obl-genesis-0.7.0.tar.gz.asc.ots` | `QmQPAKEeAMTuWhb2KNqnYRL6pjpvbzhCk7wdT3nRrME7y7` |
|  | `SHA256SUMS` | `QmV6LAF5EUWEiqcoXTutqV4QyBpMdbSct4Bj9SinTLpzoo` |
|  | `SHA256SUMS.asc` | `QmaKxKaHTfckgGe2M1vQLHe2iT4GRNY8cBDXhgdGVhxE8K` |
|  | `SHA256SUMS.ots` | `QmYkayAdzKJT2379ycuPTJ69m5VLDfBd3jo4ZUpFVQ9V5q` |
|  | `SHA256SUMS.asc.ots` | `QmT3cvPJbRaf2zxKRu2VfW8eo1D7Spa74KC7E2TEnaCspz` |
|  | `SHA256SUMS.slhdsa` | `QmemcuNsYcpmVAMiAkHgNKnYRbw2UXbMZ4NZmm2vE8Kx36` |
|  | `SHA256SUMS.slhdsa.ots` | `QmVN35MdNiqhzQSwYYfdhAMV4ZHoytL5bXmDburLHhsYwD` |
| v0.6.0-experimental | `obl-genesis-0.6.0.tar.gz` | `QmT3F2PeyfobCQSqstztcS7ZcBapuYXF3Sqiwt2gwSnDNi` |
|  | `obl-genesis-0.6.0.tar.gz.asc` | `Qmdqiokepjo4TGCY92ZZkrxQoUQnWcfrpE2djr1QPFnySu` |
|  | `SHA256SUMS` | `QmdmnsHfq65Thdzdqax3K7edfNKUDHy5hAxKt7TUveLcJg` |
|  | `SHA256SUMS.asc` | `Qmd5cdEULtuJu2cxqyAPsqNgBhGSTtTkgkgQivWfJjW53r` |
| v0.5.0-experimental | `obl-genesis-0.5.0.tar.gz` | `QmVSNMtK2yKSSyqgTQrig1zSf6qP62QuCiaMRTppQbo7BZ` |
|  | `obl-genesis-0.5.0.tar.gz.asc` | `QmdiYoPYcNACEvQCVVjNgyc8D54WHHcgMFVxnTAbRwysB1` |
|  | `SHA256SUMS` | `QmeuSjNdCeT7VUiwSPKFLk8wiPEztJDhH3rT6cyrmLUzVE` |
|  | `SHA256SUMS.asc` | `QmdEUSgAAC2mEjW5jdsxLpdUQYGoSGvHLJkuVLByKKRchC` |
|  | `SHA256SUMS.slhdsa` | `QmPSTU89jUsUY2AEheWV4WusmpiMA8635htGuR3GLfzTTM` |
|  | `SHA256SUMS.slhdsa.ots` | `QmUV9Gq1Cbd1viptYdNSdj4u8Zf2KkseWDqmmqQc9P3xwF` |
| v0.4.0-experimental | `obl-genesis-0.4.0.tar.gz` | `QmYCW5TQffpasTKJbBAh7hppcmgkTVPXuS736d36ZXpxhE` |
|  | `obl-genesis-0.4.0.tar.gz.asc` | `QmcFX3hULEMK5Fwfw9WLyGi2qKPLLpnakPWc8z5NKwov1S` |
|  | `SHA256SUMS` | `QmUawqV9FfeZ6yaAuuQRiTuvhZf6q62uGUr8K2SqFkMVS1` |
|  | `SHA256SUMS.asc` | `QmTNKkBUtm6vn1tpKUwjQuqeQtzp4AQA3fJfqD6iv2oAVS` |
|  | `parthod0x-signing-key.asc` | `QmZ9oh6Gd4tstDorAdWdC2EJ1Jak2rwaVpfg3rUzCZhNio` |
|  | `SHA256SUMS.slhdsa` | `QmccLdbnpvEfwWmGJZWvcJvfELz3jjwHHhu1Rn1vTYAEgr` |
|  | `SHA256SUMS.slhdsa.ots` | `QmWPfV9dfQJgp8Hwjjg5sZdz7xq4ctr9b1cER53C9AZt5Z` |

*(the table below continues with earlier releases)*


Every signed asset of every Bitcoin release, by content hash. `ipfs get <CID>`, or a public
gateway — then check what comes back against `SHA256SUMS` from the release itself.

> ⚠️ **RETRIEVAL IS NOT INSTANT AND IS NOT GUARANTEED, measured 15 Aug 2026.** Pinata's gateway
> serves these immediately. A public gateway must first locate a provider: against `ipfs.io`,
> **3 of 4 `v0.1.2` objects came back and one needed three attempts** (two 28-second timeouts
> first); several other public gateways were down or redirect-broken on the day.
>
> ⇒ **Content addressing proves what the bytes ARE. It does not promise that somebody is still serving
> them.** The GitHub release is the primary copy and the pin is a mirror — stated in that order
> because the reverse would be a claim this project cannot keep.

| release | file | CID |
|---|---|---|
| Bitcoin-v0.1.2 | `bitcoin-0.1.2.tar.gz` | `QmXeWBKYEJCBYJaP7N1FLjQbLxmqWtTjydyqLwBncRKUvP` |
|  | `bitcoin-0.1.2.tar.gz.asc` | `Qmcgxva1kv9SGL6EwwEoCYN8RfbB9HBbeXyPziQpfMjeXW` |
|  | `SHA256SUMS` | `QmU1JwBJ9Enw2VJwKoet1HLnpRiKWpT5yPsHavGJ1rTHXb` |
|  | `SHA256SUMS.asc` | `QmcVxjbgyQxj6KWP32MoBrYfvPfy4VRnn9ZyAeW5conQH2` |
| Bitcoin-v0.1.1 | `bitcoin-0.1.1.tar.gz` | `QmUrSdkk7fzWJtKsSzKxLCt9gXDCd4iSWDw9hRu1p1e6Kd` |
|  | `bitcoin-0.1.1.tar.gz.asc` | `QmTQRrGbexanc14C7ygRQeCGXwXnCW55wYjLNXEmy3EWS9` |
|  | `SHA256SUMS` | `QmS7cgPswk63jYJtZYbewvVwTXEMx44WciAjqEV3pzBfT4` |
|  | `SHA256SUMS.asc` | `QmQ53LWCPWwzyJmEq44pHerv2wuAA5gTfu3ofCFbWubpbF` |
|  | `SHA256SUMS.slhdsa` | `QmRaF2CxN7NkGUDJwP6MqGKJoJ9c4arS4ViXarSdMZkQFx` |
|  | `SHA256SUMS.slhdsa.ots` | `QmaNLvBq89Jkm4cUqZiy2KCRe7FFNyKqx4157xYZ8cZKph` |
| Bitcoin-v0.1.0 | `bitcoin-0.1.0.tar.gz` — withdrawn from the release and unpinned (its binary embedded the build machine's directory layout); hash and signatures stand | `QmXGG3KsrnTqFwvbDtZgsPncoAn4hRrNxN3tGiHKiXgwsW` |
|  | `bitcoin-0.1.0.tar.gz.asc` | `Qmf5ov9Z4PNM9bTHAhcE5YpSu6wHyApXc3ptEEzca4bjuc` |
|  | `SHA256SUMS` | `Qmaf8bxgYaVRCKuPhjLYjNKsJo2w83ZLkYfSgYJzqhuw2z` |
|  | `SHA256SUMS.asc` | `QmSBaJArg2Hr1u1FBCjacbhvo2WBYU3Wp4j3vmBBjoozXp` |

The v0.5.0 and v0.4.0 rows above, and the Bitcoin-v0.1.3 rows, were added on 12 September 2026 after a
reconciliation of the pinning account against this record: every CID was re-derived from the release bytes
with a standard-library CIDv0 calculator that was first validated against four pins recorded here earlier.
The `.ots` and `.slhdsa` files of releases before v0.7.0 had not been pinned; they were pinned on 12 September
2026 by re-running the preservation workflow per tag (v0.1.5's six on the same day), and every CID the workflow
reported equalled the one computed locally from the same bytes beforehand. The rows above include them.

Everything preserved is **hash-anchored**, which is what makes redundancy safe: a mirror cannot silently
drift, because the genesis, the release tarballs, and the evidence bundles all carry digests that a copy
either matches or does not. Redundancy multiplies availability without multiplying trust.

## Why this is faithful to what the lab is

This adds nothing to the *reconstruction* and attaches no value to anything — it only makes the existing,
already-verifiable proof harder to lose and easier to reach. It extends the project's own standard (source
preserved as primary evidence; behaviour independently regenerable) from "published on one host" to
"retrievable from several independent, content-addressed archives." Still **not money**: no premine, no
token, no market — a valueless research instrument, preserved.

## The signing key itself

Every mirror above carries the release *and* the key that signs it, which makes the check circular:
a reader who fetches both from the same place is trusting that place twice. The key is therefore
also published to **keys.openpgp.org**, fetchable by fingerprint independently of this repository:

```
gpg --keyserver hkps://keys.openpgp.org --recv-keys B128526AF85AE4A8F22B949FB0145F74B78CF1DA
```

A keyserver is a distribution point, not an authority — anyone can upload anything to most of them.
What keys.openpgp.org adds is narrower and worth stating precisely: it publishes a user ID only
after the holder proves control of that mailbox, so a key served *with* its UID carries one
independent attestation beyond this repo's say-so. That is all it carries. The fingerprint in
LICENSE, in this repo, and on bitcoin-lab.org remains the thing to compare against.

### Radicle (peer-to-peer git mirror) — a one-time local publish, then keep in sync
Radicle is published from a machine running the `rad` node, once:
1. Install: `curl -sSfL https://radicle.xyz/install | sh` (the `-L` follows the `radicle.xyz`→`radicle.dev`
   redirect; adds `rad` under `~/.radicle/bin`).
2. Create the Laboratory identity: `rad auth` (choose an alias, set a passphrase). Keys are written to
   `~/.radicle/keys/`.
3. In a clone of this repo: `rad init --public --name genesis` — this publishes the repository to Radicle
   and prints its **Repository ID** (`rad:z…`). Start the node if prompted: `rad node start`. The repo is now
   replicated across public Radicle seeds — no single host.
4. Keep it in sync: after each GitHub push, run `git push rad` (the `rad` remote is added by `rad init`), or
   `rad sync --announce`.

**Published.** The genesis repository is on Radicle as **`rad:z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg`**, owned by the
`parthod0x` identity (`did:key:z6MkqZAx6fnZ3iosXhTk7K3GzyzcNC2pxy5peUAuvYL45kUA`). Fetch the decentralized
mirror with:

```
rad clone rad:z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg
```

Durable public availability depends on a seed replicating the repository; keep a node online or arrange a
seed to hold `rad:z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg`.

### The CI mirror job stays off

The `radicle` job in `.github/workflows/preserve.yml` would install `rad`, import a key, start a node, push
`HEAD` to the RID and announce it. It is **inert because the two secrets it needs are not set**, and it says so
in the run summary rather than passing quietly. The key it would need lives only in the offline backup and not in
any repository, and it is kept that way on purpose.

**Why this is not run from CI.** The Radicle identity key is **unencrypted**, and it is the sole thing
controlling `rad:z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg`. Whoever holds it can push to that repository as `parthod0x` --
which on a p2p mirror means publishing a tampered tree that a stranger's `rad clone` would accept. Uploading it
to GitHub Actions secrets would put the only copy that matters onto third-party infrastructure, readable by any
future workflow change, and would break the invariant that **no private key of this project is on GitHub**. The
release is already signed by hand for the same reason; syncing by hand costs one command more.

**What replication does and does not promise.** Seeds are volunteers. Eight held the current refs at the
5 Aug sync and nine more held older ones, which is real redundancy across operators nobody here controls -- but
none of them is obliged to keep it. That is a different kind of durability from Software Heritage, not a lesser
one, and it is why the sync output is recorded with a date rather than described as permanent.

> ### ⚠️ A push to Radicle is not a push to the seeds, and the difference is measurable
>
> **Measured 12 Aug 2026.** `git push rad` updated the canonical reference in LOCAL storage
> immediately and reported **`✓ Synced with 0 seed(s)`**; `rad sync --announce` then returned
> **`✗ All seeds timed out`**. Meanwhile `rad sync status` showed eleven seeds holding the
> repository at refs one to two days old.
>
> **Nothing was broken.** This node runs behind NAT and is *"not configured to listen for inbound
> connections"*, so a seed that hears the announcement cannot open a connection back to fetch. The
> seeds converge on their own polling schedule instead of on ours.
>
> ⇒ **`git push rad` succeeding means the local canonical ref moved. It does not mean any seed has
> the commit.** Read `rad sync status` for that, and read the per-seed timestamps rather than the
> summary line. Recorded here because the summary line is the one that looks like an answer.

### Syncing by hand

```
export PATH="$HOME/.radicle/bin:$PATH"
rad node start
git remote add rad rad://z4ZYBKCfJFomHvbS8d8oKzfgbR6Hg/z6MkqZAx6fnZ3iosXhTk7K3GzyzcNC2pxy5peUAuvYL45kUA
git push rad HEAD:refs/heads/main
rad sync status                        # which seeds hold it, and at which refs
```

The remote URL is **not** `rad:<RID>`. Git parses that as scp-style `host:path` and tries to ssh to a host
called `rad`; the `git-remote-rad` helper is only invoked for a `scheme://` URL. It also needs the node ID
appended, or the push is rejected with *"no public key given as a remote namespace"*. The local
`git push rad` above is the path; the CI job stays off (see above).


**NOT money.**

## Build-account names in the 0.1.1–0.1.5 tarball headers

The `bitcoin-0.1.1` to `bitcoin-0.1.5` tarballs were packed with `tar` defaults, so their entry headers carry the build account's user and group names (`xyoga`, then `Yoga`/`197121`). Nothing else in those archives names a machine or a path; the `bitcoin.exe` inside carries none. `bitcoin-0.1.5/00-PROVENANCE.txt` also names the copyright holder in full, as `LICENSE` does. The five assets are signed and frozen, so they are left as they are and recorded here; from v0.1.6 the release script packs with `--owner=0 --group=0 --numeric-owner --sort=name` and a fixed mtime, and the provenance text refers to `LICENSE` for the holder. Recorded 14 September 2026.

---

*Experimental laboratory research, in progress: what re-runnable methods find, and no conclusion beyond that. Not money — no premine, no sale, no value assigned, no token. Not financial advice. No warranty. [Rights, sourcing and corrections](https://github.com/original-bitcoin-laboratory/genesis/blob/main/RIGHTS.md).*
