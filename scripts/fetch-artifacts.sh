#!/usr/bin/env bash
set -euo pipefail

ROOT="$(CDPATH= cd -- "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

command -v curl >/dev/null 2>&1 || {
  echo "error: curl is required" >&2
  exit 1
}

fetch() (
  local url="$1"
  local output="$2"
  local parent
  parent="$(dirname "$output")"
  mkdir -p "$parent"
  if [[ -f "$output" ]]; then
    echo "exists: $output"
    return
  fi
  local staging
  staging="$(mktemp -d "${output}.part.XXXXXX")"
  local staged="$staging/${output##*/}"
  trap 'rm -f -- "$staged"; rmdir -- "$staging"' EXIT
  echo "fetch:  $url"
  curl --fail --location --proto '=https' --tlsv1.2 \
    --output "$staged" "$url"
  # Move by basename so a directory at the archive path fails the rename.
  mv -- "$staged" "$parent/"
)

# OBL-JAN09 - January 2009 Bitcoin v0.1.0 first public release
fetch "https://cdn.nakamotoinstitute.org/code/bitcoin-0.1.0.rar" \
      "artifacts/jan09/bitcoin-0.1.0.rar"
fetch "https://cdn.nakamotoinstitute.org/code/bitcoin-0.1.0.tgz" \
      "artifacts/jan09/bitcoin-0.1.0.tgz"

# OBL-V013 - Bitcoin v0.1.3, the base of this chain's client from v0.1.6
fetch "https://cdn.nakamotoinstitute.org/code/bitcoin-0.1.3.rar" \
      "artifacts/v013/bitcoin-0.1.3.rar"

echo
echo "Artifacts acquired. Verify with python3 scripts/verify-artifacts.py"
