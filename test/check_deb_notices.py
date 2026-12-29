#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-XGC-NonCommercial-1.0
"""Offline package inventory and copyright-notice assertions for chassis-hold debs."""

from pathlib import Path
import io
import json
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = "libxgc-chassis-hold2"
DEV = "libxgc-chassis-hold-dev"


def tar_bytes(deb):
    return io.BytesIO(subprocess.check_output(["dpkg-deb", "--fsys-tarfile", str(deb)]))


def names(deb):
    with tarfile.open(fileobj=tar_bytes(deb)) as tar:
        return set(tar.getnames())


def data_file(deb, path):
    with tarfile.open(fileobj=tar_bytes(deb)) as tar:
        member = tar.extractfile("./" + path.lstrip("./"))
        if member is None:
            raise AssertionError(f"missing {path} in {deb.name}")
        return member.read()


def text_file(deb, path):
    return data_file(deb, path).decode()


def require(text, needles, context):
    missing = [needle for needle in needles if needle not in text]
    if missing:
        raise AssertionError(f"{context} missing required notices: {missing}")


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: check_deb_notices.py DEB_DIR DISTRIBUTION")
    deb_dir = Path(sys.argv[1])
    distribution = sys.argv[2]
    product = (ROOT / ".xgc2/product.yml").read_text()
    base_version = re.search(r"^version:\s*(\S+)", product, re.M).group(1)
    version = f"{base_version}~{distribution}"
    arch = subprocess.check_output(["dpkg", "--print-architecture"], universal_newlines=True).strip()
    multiarch = subprocess.check_output(["dpkg-architecture", "-qDEB_HOST_MULTIARCH"], universal_newlines=True).strip()
    runtime = deb_dir / f"{RUNTIME}_{version}_{arch}.deb"
    dev = deb_dir / f"{DEV}_{version}_{arch}.deb"
    missing = [str(path) for path in (runtime, dev) if not path.is_file()]
    if missing:
        raise AssertionError(f"incomplete package output: {missing}")

    for deb, package in ((runtime, RUNTIME), (dev, DEV)):
        maint = subprocess.check_output(["dpkg-deb", "--field", str(deb), "Maintainer"], universal_newlines=True).strip()
        if maint != "XGroundControl Maintainers <apt@xgroundcontrol.com>":
            raise AssertionError(f"unexpected Maintainer in {package}: {maint}")
        scope_expected = f"Scope: binary package {package} {base_version}."
        if scope_expected not in text_file(deb, "usr/share/doc/" + package + "/copyright"):
            raise AssertionError(f"copyright scope mismatch in {package}")
        notice = data_file(deb, "usr/share/doc/" + package + "/copyright")
        if notice != (ROOT / ".xgc2/copyright" / package).read_bytes():
            raise AssertionError(f"incorrect notice in {package}")
        if (ROOT / "LICENSE").read_bytes().rstrip() not in notice:
            raise AssertionError(f"missing MIT license in {package}")
        if package == RUNTIME and (ROOT / "LICENSES/LicenseRef-XGC-NonCommercial-1.0.txt").read_bytes().rstrip() not in notice:
            raise AssertionError("missing state machine license")
    runtime_names = names(runtime)
    runtime_required = {
        "./usr/bin/xgc-hold",
        "./usr/lib/" + multiarch + "/libxgc_chassis_hold.so.0.2.0",
        "./usr/lib/" + multiarch + "/libxgc_chassis_hold_udp.so.0.2.0",
        "./usr/share/doc/libxgc-chassis-hold2/copyright",
    }
    if distribution != "bionic":
        runtime_required.add("./usr/lib/" + multiarch + "/libxgc_chassis_hold_http.so.0.2.0")
    else:
        if "./usr/lib/" + multiarch + "/libxgc_chassis_hold_http.so.0.2.0" in runtime_names:
            raise AssertionError("bionic runtime unexpectedly contains the http component")
    absent = sorted(runtime_required - runtime_names)
    if absent:
        raise AssertionError(f"runtime package payload incomplete: {absent}")

    runtime_notice = text_file(runtime, "usr/share/doc/libxgc-chassis-hold2/copyright")
    require(runtime_notice, [
        "Copyright (c) 2026 XGC Team",
        "License: MIT",
        "libxgc_chassis_hold.so.0.2.0",
        "domain.cpp.o and hold_machine.cpp.o",
        "state_machine/adt_machine.hpp",
        "service.cpp.o instantiates nlohmann/json.hpp",
        "libxgc_chassis_hold_udp.so.0.2.0",
        "xgc-hold",
        "xrpc/udp.hpp",
        "LicenseRef-XGC-NonCommercial-1.0",
        "Copyright (c) 2026 XGC State Machine contributors",
        "nlohmann/thirdparty/hedley",
        "Copyright (c) 2013-2017 Niels Lohmann",
        "Copyright (c) 2013-2019 Niels Lohmann",
        "Copyright (c) 2013-2022 Niels Lohmann",
        "Copyright (c) 2013-2023 Niels Lohmann",
        "Copyright (c) 2009 Florian Loitsch",
        "Copyright (c) 2008-2009 Bjoern Hoehrmann",
        "Copyright (c) 2008-2009 Björn Hoehrmann",
        "2016-2021 Evan Nemerson",
        "CC0-1.0",
        "Copyright: XGC Team",
        "License: Apache-2.0",
        "Apache License 2.0 full text",
    ], "runtime copyright")
    if distribution == "bionic":
        require(runtime_notice, ["not present in bionic builds"], "bionic runtime copyright")
    else:
        require(runtime_notice, ["libxgc_chassis_hold_http.so.0.2.0", "xrpc/http.hpp"], "non-bionic runtime copyright")

    dev_names = names(dev)
    dev_required = {
        "./usr/include/xgc/chassis_hold/chassis_hold.hpp",
        "./usr/include/xgc/chassis_hold/domain.hpp",
        "./usr/include/xgc/chassis_hold/service.hpp",
        "./usr/include/xgc/chassis_hold/udp_endpoint.hpp",
        "./usr/lib/" + multiarch + "/cmake/xgc_chassis_hold/xgc_chassis_holdConfig.cmake",
        "./usr/share/xgc-chassis-hold/contracts/chassis-hold.md",
        "./usr/share/xgc-chassis-hold/contracts/index.json",
        "./usr/share/doc/libxgc-chassis-hold-dev/copyright",
    }
    if distribution != "bionic":
        dev_required.add("./usr/include/xgc/chassis_hold/http_adapter.hpp")
    elif "./usr/include/xgc/chassis_hold/http_adapter.hpp" in dev_names:
        raise AssertionError("unexpected HTTP header on Bionic")
    absent = sorted(dev_required - dev_names)
    if absent:
        raise AssertionError(f"dev package payload incomplete: {absent}")
    for contract_name in ("chassis-hold.md", "index.json"):
        installed = data_file(dev, "usr/share/xgc-chassis-hold/contracts/" + contract_name)
        authoritative = (ROOT / "contracts" / contract_name).read_bytes()
        if installed != authoritative:
            raise AssertionError(f"dev package {contract_name} differs from the provider-owned source")
    index_doc = json.loads(data_file(dev, "usr/share/xgc-chassis-hold/contracts/index.json"))
    if index_doc.get("schema") != "xgc.interfaces.v1" or index_doc.get("owner") != "xgc-chassis-hold":
        raise AssertionError("dev package contract index has the wrong schema or owner")
    provided = {(row.get("id"), row.get("major")): row.get("artifact") for row in index_doc.get("provides", [])}
    if len(index_doc["provides"]) != 2 or provided != {("chassis.headers", 2): DEV, ("chassis.shared", 2): RUNTIME}:
        raise AssertionError(f"dev package contract index provides the wrong artifacts: {provided}")
    contract_payload = sorted(name for name in dev_names if name.startswith("./usr/share/xgc-chassis-hold/contracts/"))
    expected_contract_payload = [
        "./usr/share/xgc-chassis-hold/contracts/chassis-hold.md",
        "./usr/share/xgc-chassis-hold/contracts/index.json",
    ]
    if contract_payload != expected_contract_payload:
        raise AssertionError(f"dev package contract payload is not exact: {contract_payload}")
    forbidden = [name for name in dev_names if "/nlohmann/" in name or "/state_machine/" in name or "/xgc/xrpc/" in name or "/xgc2/xrpc/" in name]
    if forbidden:
        raise AssertionError(f"dev package ships dependency headers it does not own: {forbidden}")

    dev_notice = text_file(dev, "usr/share/doc/libxgc-chassis-hold-dev/copyright")
    require(dev_notice, [
        "Copyright (c) 2026 XGC Team",
        "License: MIT",
        "does not install xgc-state-machine, nlohmann-json",
        "#include <xgc/xrpc/http.hpp>",
        "not a copy of XRPC payload",
        "Copyright: XGC Team",
        "License: Apache-2.0",
    ], "dev copyright")
    for unexpected in ("LicenseRef-XGC-NonCommercial-1.0", "Niels Lohmann", "Apache License 2.0 full text"):
        if unexpected in dev_notice:
            raise AssertionError(f"dev copyright over-declares dependency material: {unexpected}")

    xgc2_paths = sorted(name for name in (runtime_names | dev_names) if "xgc2" in name.lower())
    if xgc2_paths:
        raise AssertionError(f"clean package unexpectedly ships xgc2 paths: {xgc2_paths}")
    for deb, package in ((runtime, RUNTIME), (dev, DEV)):
        provides = subprocess.check_output(["dpkg-deb", "--field", str(deb), "Provides"], universal_newlines=True).strip()
        if provides:
            raise AssertionError(f"clean package {package} must not declare Provides: {provides}")
        for rel_field in ("Conflicts", "Replaces", "Breaks"):
            val = subprocess.check_output(["dpkg-deb", "--field", str(deb), rel_field], universal_newlines=True).strip()
            if "libxgc-chassis-hold1" in val:
                raise AssertionError(f"{package} must allow coexistence with libxgc-chassis-hold1 ({rel_field}: {val})")

    print(f"PASS {runtime.name} and {dev.name} notices and payload inventory")


if __name__ == "__main__":
    main()
