#!/usr/bin/env bash
# Adds the signed XGC2 apt repository of this distribution to the apt sources, and the staging overlay of the release
# train when XGC2_APT_OVERLAY_URL is set. PACKAGE_DISTRIBUTION names the distribution (default: this system's codename).
set -euo pipefail
distribution="${PACKAGE_DISTRIBUTION:-}"
if [[ -z "$distribution" ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release
  distribution="${VERSION_CODENAME:?PACKAGE_DISTRIBUTION or VERSION_CODENAME is required}"
fi
list_file="${XGC2_APT_LIST_FILE:-/etc/apt/sources.list.d/xgc2.list}"
bash "$(dirname "$0")/product-apt.sh" "$distribution"
apt-get update -o Dir::Etc::sourcelist="$list_file" -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0
