# The client on Bitcoin v0.1.3

From v0.1.6, this chain's client is Bitcoin v0.1.3 plus the same nine substitutions as before: the
genesis block, the network magic and port, and the bootstrap channel. Ten lines in three files differ
from the 2009 release; everything else is that release's source, byte for byte.

| | |
|---|---|
| base | `bitcoin-0.1.3.rar`, 2,127,418 bytes, MD5 `9a73e0826d5c069091600ca295c6d224`, SHA256 `3d73b1a80ce775e0cec7f9476644a6bf9b361e99567fd143807ad1d1c81b1756` |
| 2009 record of the base | SourceForge file API, captured 2009-11-28: [same name, size and MD5](https://web.archive.org/web/20091128203045id_/http://sourceforge.net/api/file/index/project-id/244765/rss) |
| source files | 43, each pinned in [`SOURCE-v0.1.3.sha256`](SOURCE-v0.1.3.sha256) |
| delta | [`bitcoin-v0.1.3.patch`](bitcoin-v0.1.3.patch) |
| binary | SHA256 in [`EXPECTED_SHA256`](EXPECTED_SHA256), rebuilt on GitHub's runners by `.github/workflows/reproducible.yml` (job `rebuild-v013`) |
| OpenSSL | 1.0.2u, as in v0.1.5 and earlier releases of this client |

The source that built block 0 is in [`../bitcoin/`](../bitcoin/) (the archive distributed as
`bitcoin-0.1.0`, whose contents are v0.1.1). It stays there unchanged, pinned by
`manifests/CHAIN_SOURCE_MANIFEST.json`.

## Build

```bash
bash scripts/fetch-artifacts.sh && python scripts/verify-artifacts.py
# extract artifacts/v013/bitcoin-0.1.3.rar to extracted/bitcoin-0.1.3/ (unrar, unar or 7-Zip)
python derivatives/bitcoin/make_chain.py --base v0.1.3
SRC=$PWD/derivatives/bitcoin-v013/src OUTDIR=$PWD/out bash derivatives/build-reconstruction/full_build_wsl.sh
sha256sum out/bitcoin-0.1.0-reconstructed.exe     # compare with EXPECTED_SHA256
```

`make_chain.py --base v0.1.3` refuses unless the extracted tree is exactly the 43 pinned files and
each substitution matches exactly once. It writes the same bytes on every operating system: the
edited files keep the release's CRLF line endings, and so does the patch.

## What was checked before the switch

Recorded in [`r5-findings/2026-12-13-v013-rebase/`](../../r5-findings/2026-12-13-v013-rebase/FINDINGS.md):

- the binary builds byte-identically: four builds, three folders, two compositions;
- the whole chain to height 1,989 replayed into it, isolated, and every block was accepted and stored
  byte-identically to the v0.1.5 client's run;
- the conformance corpus agreed on every graded vector: 136/136 scripts, 13/13 signatures, 25/25
  block cases.
