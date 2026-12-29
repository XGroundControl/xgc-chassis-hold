#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-XGC-NonCommercial-1.0
set -euo pipefail
output="${2:?output file}"
test ! -e "$output"
case "${1:?SDK image}" in
  ghcr.io/xgc-team/xgc2-images/xgc2-build-bionic-dev:1.0.6@sha256:82c3260eefd4b1c200549c72807974d60f206faa878ed289c06d1f566fcba568)
    path=pool/universe/n/nlohmann-json/nlohmann-json-dev_2.1.1-1.1_all.deb
    digest=9c92bf5e207415d46b669fa3d8a78c3c9c57696c7248dbbd362c37cb096415eb ;;
  ghcr.io/xgc-team/xgc2-images/xgc2-build-focal-dev@sha256:d41236a6f40b6da579558d0d28ff6065eb1b796b043b29d1baafc3f1f6ab4208)
    path=pool/universe/n/nlohmann-json3/nlohmann-json3-dev_3.7.3-1_all.deb
    digest=6239d42dbf15f881711ace5d0530f56dadc761fb11270f1223f3b6945d975ca2 ;;
  ghcr.io/xgc-team/xgc2-images/xgc2-build-jammy-dev@sha256:e55e8ec7adf1429e8c7bff8c5ea3ed27e24870b8d72acf01bde76628547b74d6)
    path=pool/universe/n/nlohmann-json3/nlohmann-json3-dev_3.10.5-2_all.deb
    digest=0c0ab9e6baf27a930990729b3ad7123b12dfd353e7bac7bf6c77aa03eab5c639 ;;
  ghcr.io/xgc-team/xgc2-images/xgc2-build-noble-dev@sha256:c6d65f38a18bf53c3c8826e3bb852775cc7e14d437ec20ec59f4064f83f49f0e)
    path=pool/universe/n/nlohmann-json3/nlohmann-json3-dev_3.11.3-1_all.deb
    digest=85e4e95dc4bdc6034d593e1933ee88e085319fee36cae83c178e8ddc1a66e8fd ;;
  *) echo "Unknown SDK" >&2; exit 2 ;;
esac
temp=$(mktemp)
trap 'rm -f -- "$temp"' EXIT
curl -q -fsS --proto "=https" --retry 3 --max-time 90 --max-filesize 1048576 "https://archive.ubuntu.com/ubuntu/$path" -o "$temp"
printf "%s  %s\n" "$digest" "$temp" | sha256sum -c -
test "$(dpkg-deb -f "$temp" Architecture)" = all
install -m 0644 "$temp" "$output"
