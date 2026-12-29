#!/usr/bin/env python3
"""Verify xgc-chassis-hold Debian Maintainer lines and copyright scope version."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
meta_path = ROOT / ".xgc2/product.yml"
if not meta_path.is_file():
    meta_path = ROOT / ".xgc2/release.yml"
base_version = re.search(r"^version:\s*(\S+)", meta_path.read_text(encoding="utf-8"), re.M).group(1)

bd = (ROOT / ".xgc2/scripts/build_debs.sh").read_text(encoding="utf-8")
maintainers = re.findall(r"Maintainer: ([^\\\n]+)", bd)
assert maintainers == ["XGroundControl Maintainers <apt@xgroundcontrol.com>"] * 3, maintainers

for pkg in ("libxgc-chassis-hold2", "libxgc-chassis-hold-dev"):
    lines = (ROOT / ".xgc2/copyright" / pkg).read_text(encoding="utf-8").splitlines()
    assert lines[1] == f"Scope: binary package {pkg} {base_version}.", (pkg, lines[1])
print("xgc-chassis-hold maintainer identity check passed")
