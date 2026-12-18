# Deploying an X‑chain node / seed (operator templates)

**Evidence: NEW‑EXP. Not money.** These are **templates** to make running a node or a bootstrap DNS
seed a copy‑paste job — the "operators" rung of
[`../../../docs/PUBLIC_TESTNET_SCOPE.md`](../../../docs/PUBLIC_TESTNET_SCOPE.md). A chain persists
only while independent people keep nodes up; nothing here changes that — it just lowers the bar
to *become* one of those people. Read [`../SECURITY.md`](../SECURITY.md) first.

> These files are deployment templates verified against the CLI, not run in CI — adjust the IPs,
> ports, and paths for your host before using them.

## Docker — one-command join (prebuilt image)

CI ([`.github/workflows/docker.yml`](../../../.github/workflows/docker.yml)) publishes a prebuilt
image to GHCR, so joining needs no Python/venv:

```bash
# JOIN the live network — dial the public seed and sync JAN09-X (the Bitcoin-v0.1.5 release image, pinned
# by digest; verify it per docs/VERIFY_RELEASES.md):
docker run --rm -v xnode-data:/data ghcr.io/original-bitcoin-laboratory/xnode@sha256:56e761eea55fa935a55e2c96db8314e3c627cb9db36a5d4da2196cb7dd8811ea
# NOV08-X:
docker run --rm -v xnode-data:/data ghcr.io/original-bitcoin-laboratory/xnode@sha256:56e761eea55fa935a55e2c96db8314e3c627cb9db36a5d4da2196cb7dd8811ea \
    --chain nov08x --datadir /data --connect seed.bitcoin-lab.org:18008

# run a reachable ANCHOR (listens, mines, wallet + localhost RPC):
docker run -d --name xnode -p 18009:18009 -v xnode-data:/data \
    ghcr.io/original-bitcoin-laboratory/xnode@sha256:56e761eea55fa935a55e2c96db8314e3c627cb9db36a5d4da2196cb7dd8811ea \
    --chain jan09x --datadir /data --listen 0.0.0.0:18009 --advertise YOUR_PUBLIC_IP --mine --wallet
```

Or build it yourself from the genesis repo root:

```bash
docker build -f derivatives/netnode/deploy/Dockerfile -t xnode .
docker run --rm -v xnode-data:/data xnode
```

`cryptography` is required; `bitcoinx` (the ~7× libsecp256k1 verifier) is attempted but optional — the
node falls back to the faithful verifier with identical results. Swap `jan09x`↔`nov08x` (port `18008`).

> The `xnode` image on GHCR is public; `docker pull` needs no login.

## systemd on a Raspberry Pi

[obl-jan09x-pi.service](obl-jan09x-pi.service) is a **user unit for a new installation**.
It listens on loopback TCP 18090 and connects to one configured JAN09-X peer.
It does not enable mining, wallet, RPC or public advertisement. If another node
already uses this port, leave the existing unit in place. Never point two
processes at the same data directory.

Keep the following under your home directory on local storage (preferably NVMe).
The systemd user manager expands `%h` to that directory.

| Path below %h | Purpose |
| --- | --- |
| `.local/share/obl-genesis/runtime/` | A reviewed copy of `derivatives/` and `inventory/` from the same commit |
| `.local/share/obl-genesis/venv/bin/python` | Python with the project dependencies, including cryptography |
| `.local/share/obl-genesis/pi-jan09x/` | Dedicated writable state for this unit only |
| `.config/obl-genesis/pi.env` | One line `JAN09X_PEER=HOST:18009` with HOST replaced by your chosen JAN09-X peer |

From the repository root, validate without starting a node or contacting peers.
The temporary copy also avoids executable permission bits on exFAT.

```bash
tmp=$(mktemp -d)
install -m 0644 derivatives/netnode/deploy/obl-jan09x-pi.service "$tmp/"
systemd-analyze --user verify "$tmp/obl-jan09x-pi.service"
python3 -B scripts/check_pi_runtime.py --ref HEAD
```

The Python check compares file bytes in both staged trees with Git objects
at the selected commit. It ignores untracked Python bytecode under `__pycache__`,
reports extra files separately and exits nonzero for any difference or error.
It excludes uncommitted edits, file modes, the virtual environment and chain
state. Use `--runtime PATH` for another staging root. A match does not establish
which revision a running process loaded. Review differences before deployment.

For a new installation only, after validating paths and the peer, install the
unit with mode 0644 under `~/.config/systemd/user/`, reload the user manager
with `systemctl --user daemon-reload` and use
`systemctl --user enable --now obl-jan09x-pi.service`. Check the account's
linger setting if the service must run without an interactive login.

## VPS and DNS system units

These templates use the system manager and distinct installation layouts.
Replace all example addresses, zones and peer endpoints before deployment.

| Unit | Working directory and Python | Network and state |
| --- | --- | --- |
| [xnode.service](xnode.service) | `/opt/obl/derivatives`, `/usr/bin/python3` | JAN09-X TCP 18009 on all IPv4 interfaces. Set ADVERTISE_IP. StateDirectory manages `/var/lib/xnode`. |
| [xseed.service](xseed.service) | `/opt/obl/derivatives`, `/usr/bin/python3` | Set ZONE and KNOWN_NODE. Listens on UDP 5354. |
| [obl-dnsseed.service](obl-dnsseed.service) | `/opt/genesis/derivatives`, `/opt/genesis/.venv/bin/python` | Example dual-stack DNS deployment on UDP 53. Replace both listen addresses, seed peers and zone. |

Ensure the chosen interpreter has the dependencies and the service account can
read the working tree. The first two units use DynamicUser. The dual-stack
example has no User directive and runs as root under the system manager by
default. Review privileges and port conflicts before installation.

NS delegation does not specify a custom port. To expose the UDP 5354 template
to normal DNS clients, provide forwarding from UDP 53 or configure a permitted
bind on 53. Verify the public addresses and delegation as described in
[dnsseed/ACTIVATION.md](../../dnsseed/ACTIVATION.md).

[provision.sh](../../bitcoin/deploy/provision.sh) targets a fresh Ubuntu VPS
for the separate experimental bitcoin chain on TCP 18026. It can replace or
hard-reset `/opt/obl`, change firewall rules and restart bitcoin-node. Its state
is in `/var/lib/bitcoin-node`. Do not run it over an existing X-chain installation
or use it to configure the Pi user unit.

## The honest part

Templates and a seed don't make a network — **people do**. If you want NOV08‑X / JAN09‑X to have the
same open accessibility as any coin, the remaining work isn't code: stand up a node with a stable
address, run a seed, publish the zone, and invite others to do the same. It can be *offered*; it
can't be *engineered*. **Not money.**
