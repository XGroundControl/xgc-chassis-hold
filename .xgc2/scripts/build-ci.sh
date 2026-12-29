#!/usr/bin/env bash
# CI and release builds consume the same signed development packages.
# Only the separate sanitizer job needs an instrumented XRPC source build.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"
work="${1:?scratch directory}"
mkdir -p "$work"
distribution="${PACKAGE_DISTRIBUTION:-}"
if [[ -z "$distribution" ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  distribution="${VERSION_CODENAME:?PACKAGE_DISTRIBUTION or VERSION_CODENAME is required}"
fi
if [[ -n "${XGC2_APT_OVERLAY_URL:-}" ]]; then
  # Release: the XRPC packages come from the release train's signed staging overlay, which the dependency set pins.
  [[ "${XGC2_DEPENDENCY_SET_DIGEST:-}" =~ ^[0-9a-f]{64}$ ]]
fi
"$root/.xgc2/scripts/ensure-build-deps.sh"

if [[ "$distribution" == bionic ]]; then
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends libxgc-xrpc-udp-dev
else
  DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends libxgc-xrpc-udp-dev libxgc-xrpc-dev
fi

"$root/.xgc2/scripts/build_debs.sh" "$work/hold" "$root/debs"
dpkg -i "$root/debs/"*.deb
apt-get check
# No `cmake -S/-B` and no `--parallel`: Ubuntu 18.04 ships CMake 3.10.
mkdir -p "$work/installed"
cd "$work/installed"
cmake "$root/test" -DCMAKE_BUILD_TYPE=Debug
cmake --build . -- -j"${XGC2_BUILD_JOBS:-2}"
ctest --output-on-failure
