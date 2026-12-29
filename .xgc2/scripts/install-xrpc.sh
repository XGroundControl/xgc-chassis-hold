#!/usr/bin/env bash
# Instrument the pinned XRPC components alongside HOLD in the sanitizer job.
# Ordinary CI and release builds install XRPC from signed packages.
# Usage: install-xrpc.sh <xrpc checkout> <prefix> [further cmake arguments]
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
source="${1:?XRPC checkout}"
prefix="${2:?install prefix}"
shift 2
ref="$(tr -d '[:space:]' < "$root/.xgc2/xrpc.ref")"
[[ "$ref" =~ ^[0-9a-f]{40}$ ]]
test "$(git -C "$source" rev-parse HEAD)" = "$ref"

distribution="${PACKAGE_DISTRIBUTION:-}"
if [[ -z "$distribution" ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  distribution="${VERSION_CODENAME:-}"
fi
components=udp
if [[ "$distribution" != bionic ]]; then
  components="udp;http"
fi

# The pinned UDP component supports the stock Bionic CMake 3.10.
build="$prefix.build"
mkdir -p "$build"
(
  cd "$build"
  cmake "$source" -DCMAKE_BUILD_TYPE=Release "-DXGC_XRPC_COMPONENTS=$components" -DBUILD_TESTING=OFF \
    "-DCMAKE_INSTALL_PREFIX=$prefix" "$@"
  cmake --build . -- -j"${XGC2_BUILD_JOBS:-2}"
  cmake --build . --target install
)
