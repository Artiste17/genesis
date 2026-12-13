# Chain replay

Serve this chain's blocks to a build of its client, with no network but loopback, and read back
what the client stored. Used to check a new client build against the whole chain before any node
runs it (`r5-findings/2026-12-13-v013-rebase/`).

```bash
python3 export_chain.py DATADIR/blocks.dat chain.dat chain.json   # seed's block store -> checked, height-ordered chain
bash run_isolated.sh bitcoin.exe chain.dat OUT                     # Wine, user+net+mount+UTS+PID namespaces
python3 analyse.py OUT --chain chain.dat --chain-sha256 HEX --exe-sha256 HEX --write OUT/RESULT.json
```

| file | does |
|---|---|
| `export_chain.py` | turns a node's block store into the best chain, checking genesis, links, proof of work, the difficulty rule, the median-time rule, merkle roots and duplicate transactions |
| `run_isolated.sh` | runs the client under Wine in its own namespaces; `inside_namespace.sh` verifies the isolation before the program starts and ends the run on any failure |
| `feed_v01.py` | answers the client over the January 2009 wire protocol (no checksum), sending only what it asks for |
| `analyse.py` | answers "yes" only if the client's own `blk0001.dat` holds exactly blocks 0..N, each once and byte-identical, and its `debug.log` names every height |

`POST_FEED_CMD` runs a command inside the namespace after the feed completes; the conformance corpus
(`derivatives/vectors/replay/`) is run that way. Needs Linux or WSL with wine (32-bit), Xvfb,
python3, unshare and iproute2, and unprivileged user namespaces.
