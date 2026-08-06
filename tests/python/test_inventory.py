import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))

from aasx_template_tool.inventory import read_inventory


CASES = json.loads((Path(__file__).parents[1] / "fixtures" / "parity" / "inventory-cases.json").read_text())["cases"]


def environment() -> dict:
    return {
        "assetAdministrationShells": [{"id": "aas-1", "idShort": "Template", "assetInformation": {"assetKind": "Type"}}],
        "submodels": [{"id": "sm-1", "idShort": "ProcessData", "semanticId": {"keys": [{"value": "https://example.org/submodel/1"}]}, "submodelElements": [{"idShort": "Process", "modelType": "SubmodelElementCollection", "value": [{"idShort": "Parameter", "modelType": "Property", "semanticId": {"keys": [{"value": "https://example.org/parameter/1"}]}}]}]}],
        "conceptDescriptions": [{"id": "cd-1"}],
    }


def write_aasx(path: Path, payload: object | None, entry: str = "aasx/data.json") -> None:
    with ZipFile(path, "w", compression=ZIP_STORED) as archive:
        if payload is not None:
            data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            archive.writestr(entry, data)


@pytest.mark.parametrize(("case", "expected"), CASES.items())
def test_inventory_matches_parity_case(tmp_path: Path, case: str, expected: str | None) -> None:
    package = tmp_path / f"{case}.aasx"
    payload: object | None = environment()
    if case == "missing-environment":
        payload, entry = None, "aasx/data.json"
    elif case == "malformed-json":
        payload, entry = b"{", "aasx/data.json"
    elif case == "malformed-model":
        payload, entry = {"submodels": {}}, "aasx/data.json"
    elif case == "missing-id":
        payload, entry = {"submodels": [{"idShort": "missing"}]}, "aasx/data.json"
    elif case == "duplicate-id":
        payload, entry = {"submodels": [{"id": "same"}, {"id": "same"}]}, "aasx/data.json"
    elif case == "duplicate-path":
        payload, entry = {"submodels": [{"id": "sm-1", "submodelElements": [{"idShort": "same"}, {"idShort": "same"}]}]}, "aasx/data.json"
    elif case == "unsupported":
        payload, entry = {}, "aasx/data.json"
    else:
        entry = "aasx/aasenv.json"
    write_aasx(package, payload, entry)

    before = package.read_bytes()
    result = read_inventory(package)

    assert package.read_bytes() == before
    if expected is None:
        assert result.is_readable
        assert result.inventory is not None
        assert len(result.inventory.elements) == 2
        assert result.inventory.elements[-1].canonical_path.endswith("Process/Parameter")
    else:
        assert result.findings[0]["code"] == expected


def test_inventory_accepts_standard_data_json(tmp_path: Path) -> None:
    package = tmp_path / "standard.aasx"
    write_aasx(package, environment())
    assert read_inventory(package).is_readable


def test_inventory_reports_corrupt_zip(tmp_path: Path) -> None:
    package = tmp_path / "corrupt.aasx"
    package.write_text("not a zip")
    assert read_inventory(package).findings[0]["code"] == "AASX-ZIP-INVALID"


def test_checked_in_parity_corpus_matches_inventory_contract() -> None:
    root = Path(__file__).parents[2]
    manifest = json.loads((root / "tests/fixtures/parity/validation-cases.json").read_text())
    for case in manifest["cases"]:
        package = root / "tests/fixtures/parity" / case["package"]
        assert hashlib.sha256(package.read_bytes()).hexdigest() == case["sha256"]
        before = package.read_bytes()
        result = read_inventory(package)
        assert package.read_bytes() == before
        actual_codes = [finding["code"] for finding in result.findings]
        expected_codes = [code for code in case["findingCodes"] if code.startswith("AASX-")]
        assert actual_codes == expected_codes
        if case["name"] == "valid":
            assert result.is_readable
            assert result.inventory is not None
            assert [item.id for item in result.inventory.asset_administration_shells] == ["urn:aasx-template-tool:fixture:aas"]
