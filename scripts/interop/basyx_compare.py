#!/usr/bin/env python3
import hashlib, json, os, pathlib, subprocess, sys

def emit(state, **data):
    print(json.dumps({"schemaVersion":"1.0", "harness":"basyx-python-sdk", "state":state, **data}, indent=2, sort_keys=True))

if len(sys.argv) != 3:
    emit("failed", reason="usage: basyx_compare.py <package.aasx> <native-report.json>"); sys.exit(20)
package, report = map(pathlib.Path, sys.argv[1:])
if not package.is_file() or not report.is_file():
    emit("failed", reason="package or native report is missing"); sys.exit(21)
sdk_value = os.environ.get("BASYX_PYTHON_SDK")
if not sdk_value:
    emit("skipped", reason="BASYX_PYTHON_SDK is not configured"); sys.exit(0)
sdk = pathlib.Path(sdk_value)
if not sdk.is_dir():
    emit("skipped", reason="BASYX_PYTHON_SDK checkout is unavailable", checkout=str(sdk)); sys.exit(0)
sys.path.insert(0, str(sdk))
try:
    from basyx.aas import model
    from basyx.aas.adapter import aasx
except Exception as exc:
    emit("skipped", reason="BaSyx runtime is unavailable", detail=str(exc), checkout=str(sdk)); sys.exit(0)
try:
    store = model.DictIdentifiableStore(); files = aasx.DictSupplementaryFileContainer()
    with aasx.AASXReader(package) as reader: reader.read_into(store, files)
    shells = sorted(str(item.id) for item in store if isinstance(item, model.AssetAdministrationShell))
    submodels = sorted(str(item.id) for item in store if isinstance(item, model.Submodel))
    native = json.loads(report.read_text())
    inventory = native.get("inventory") or {}
    expected_shells = sorted(item["id"] for item in inventory.get("assetAdministrationShells", []))
    expected_submodels = sorted(item["id"] for item in inventory.get("submodels", []))
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    equal = shells == expected_shells and submodels == expected_submodels
    emit("passed" if equal else "failed", inputSha256=digest, basyx={"shellIds":shells,"submodelIds":submodels}, native={"shellIds":expected_shells,"submodelIds":expected_submodels}, checkout=str(sdk))
    sys.exit(0 if equal else 10)
except Exception as exc:
    emit("failed", reason="BaSyx read failed", detail=str(exc)); sys.exit(21)
