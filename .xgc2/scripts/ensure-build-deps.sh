#!/usr/bin/env bash
# Require the build image to supply the toolchain, including nlohmann-json (headers only; the library embeds the
# parts it uses), the OpenSSL headers of the XRPC udp component, Boost for the XRPC http component (every distribution
# but bionic), and xgc-state-machine, which comes from the XGC2 apt repository (with the staging overlay of a release).
# The JSON package is named nlohmann-json-dev (2.1.1) on Ubuntu 18.04 and nlohmann-json3-dev later.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
distribution="${PACKAGE_DISTRIBUTION:-}"
if [[ -z "$distribution" ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  distribution="${VERSION_CODENAME:-}"
fi
needed=(libssl-dev)
if [[ "$distribution" == bionic ]]; then
  needed+=(nlohmann-json-dev)
else
  needed+=(nlohmann-json3-dev libboost-dev)
fi
missing=()
for package in "${needed[@]}"; do
  [[ "$(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || :)" == installed ]] || missing+=("$package")
done
if (( ${#missing[@]} )); then
  printf 'Incomplete %s SDK, missing packages: %s\n' "$distribution" "${missing[*]}" >&2
  exit 1
fi

"$root/.xgc2/scripts/setup-apt-source.sh"
# Install the selected repository/overlay candidate even when an older kernel is present.
# CMake enforces the 0.2.0 header-only dependency floor.
DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends libxgc-state-machine-dev
