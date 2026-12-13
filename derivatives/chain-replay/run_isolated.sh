#!/usr/bin/env bash
# Run a build of this chain's client under Wine, with no network but loopback, and serve it the chain.
# Linux (or WSL); no root needed: user, network, mount, UTS and PID namespaces give the run its own
# loopback-only network, its own hosts file, its own hostname, empty /run and /tmp, and its own process tree.
#
#   bash run_isolated.sh EXE CHAIN OUT
#     EXE    the bitcoin.exe to run (DLLs beside it are copied too, if any)
#     CHAIN  height-ordered chain file from export_chain.py
#     OUT    folder that receives the run's evidence (created; must not exist)
#
# Needs: wine (with 32-bit support), Xvfb, python3, unshare (util-linux), ip (iproute2), and a kernel that
# allows unprivileged user namespaces.
set -euo pipefail

EXE=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); CHAIN=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); OUT=$3
HERE=$(cd "$(dirname "$0")" && pwd)
for tool in wine wineserver winepath wineboot Xvfb python3 unshare ip getent; do
  command -v "$tool" >/dev/null || { echo "missing: $tool"; exit 3; }
done
[ -e "$OUT" ] && { echo "refusing: $OUT already exists"; exit 3; }

BASE="${XDG_CACHE_HOME:-$HOME/.cache}/chain-replay"
mkdir -p "$BASE"
RUN=$(mktemp -d "$BASE/run.XXXXXX")
trap 'rm -rf "$RUN"' EXIT
mkdir -p "$RUN/datadir" "$RUN/wineprefix"
cp "$EXE" "$RUN/bitcoin.exe"
for dll in libeay32.dll mingwm10.dll; do [ -f "$(dirname "$EXE")/$dll" ] && cp "$(dirname "$EXE")/$dll" "$RUN/"; done
cp "$CHAIN" "$RUN/chain.dat"
( cd "$RUN" && sha256sum bitcoin.exe chain.dat $(ls *.dll 2>/dev/null) > inputs.sha256 )

# Every name a v0.1.x client looks up, pointed at loopback: the machine's own name, the IRC host, and the
# two hosts of its external-address lookup (v0.1.2 on; v0.1.0/0.1.1 use a fixed address instead).
cat > "$RUN/hosts" <<'EOF'
127.0.0.1 localhost replay chat.freenode.net www.ipaddressworld.com checkip.dyndns.org
EOF

{
  echo "date_utc: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "kernel: $(uname -sr)"
  echo "wine: $(wine --version 2>/dev/null)"
  echo "xvfb: $(dpkg-query -W -f='${Version}' xvfb 2>/dev/null || echo unknown)"
  echo "python3: $(python3 --version 2>&1)"
} > "$RUN/environment.txt"

set +e
env -u WSL_INTEROP -u WSLENV -u WSL_DISTRO_NAME -u DISPLAY -u WAYLAND_DISPLAY -u XDG_RUNTIME_DIR \
    -u DBUS_SESSION_BUS_ADDRESS -u PULSE_SERVER \
  unshare --user --map-root-user --net --mount --uts --pid --fork --kill-child \
  bash "$HERE/inside_namespace.sh" "$RUN" "$HERE"
RC=$?
set -e

mkdir -p "$OUT"
( cd "$RUN" && tar --exclude=./wineprefix -cf - . ) | ( cd "$OUT" && tar -xf - )
echo "run finished with status $RC; evidence in $OUT"
exit $RC
