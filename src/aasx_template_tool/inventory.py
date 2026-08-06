"""Read-only AASX ZIP/JSON inventory matching the retained reference contract."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from typing import Any
from zipfile import BadZipFile, ZipFile


MISSING_ID = "<missing-id>"


@dataclass(frozen=True)
class PackagePart:
    path: str
    length: int


@dataclass(frozen=True)
class InventoriedAas:
    id: str
    id_short: str | None
    asset_kind: str | None


@dataclass(frozen=True)
class InventoriedSubmodel:
    id: str
    id_short: str | None
    semantic_id: str | None
    canonical_path: str


@dataclass(frozen=True)
class InventoriedElement:
    canonical_path: str
    id_short: str | None
    model_type: str | None
    semantic_id: str | None


@dataclass(frozen=True)
class PackageInventory:
    parts: tuple[PackagePart, ...]
    asset_administration_shells: tuple[InventoriedAas, ...]
    submodels: tuple[InventoriedSubmodel, ...]
    elements: tuple[InventoriedElement, ...]
    concept_description_ids: tuple[str, ...]


@dataclass(frozen=True)
class InventoryResult:
    input_path: str
    input_sha256: str
    inventory: PackageInventory | None
    findings: tuple[dict[str, object], ...]

    @property
    def is_readable(self) -> bool:
        return self.inventory is not None and not self.findings


def read_inventory(input_path: str | Path) -> InventoryResult:
    path = Path(input_path).resolve(strict=False)
    if not path.is_file():
        return _failure(path, "", "AASX-INPUT-NOT-FOUND", "Input file does not exist.")
    digest = _sha256(path)
    try:
        with ZipFile(path, "r") as archive:
            parts = tuple(PackagePart(entry.filename, entry.file_size) for entry in sorted(archive.infolist(), key=lambda item: item.filename))
            environment_name = _find_environment_name(archive.namelist())
            if environment_name is None:
                return _failure(path, digest, "AASX-ENV-MISSING", "Package contains neither aasenv.json nor aasx/data.json environment data.")
            try:
                environment = json.loads(archive.read(environment_name))
            except json.JSONDecodeError:
                return _failure(path, digest, "AASX-ENV-MALFORMED", "AAS environment JSON is malformed.")
    except BadZipFile:
        return _failure(path, digest, "AASX-ZIP-INVALID", "Input is not a readable AASX ZIP package.")
    except OSError as error:
        return _failure(path, digest, "AASX-INPUT-UNREADABLE", str(error))

    if not isinstance(environment, dict):
        return _failure(path, digest, "AASX-ENV-MALFORMED", "AAS environment JSON must be an object.")
    if not _has_valid_array_shape(environment):
        return _failure(path, digest, "AASX-MODEL-MALFORMED", "AAS environment model arrays are malformed.")

    inventory = _build_inventory(environment, parts)
    identifiers = [item.id for item in inventory.asset_administration_shells]
    identifiers += [item.id for item in inventory.submodels]
    identifiers += list(inventory.concept_description_ids)
    if MISSING_ID in identifiers:
        return _failure(path, digest, "AASX-MODEL-ID-MISSING", "An identifiable AAS model object is missing its id.")
    duplicate_id = _first_duplicate(identifiers)
    if duplicate_id is not None:
        return _failure(path, digest, "AASX-MODEL-DUPLICATE-ID", f"Duplicate identifiable id: {duplicate_id}.")
    duplicate_path = _first_duplicate([item.canonical_path for item in inventory.elements])
    if duplicate_path is not None:
        return _failure(path, digest, "AASX-MODEL-DUPLICATE-PATH", f"Duplicate canonical element path: {duplicate_path}.")
    if not inventory.asset_administration_shells and not inventory.submodels:
        return _failure(path, digest, "AASX-MODEL-UNSUPPORTED", "AAS environment contains no AssetAdministrationShell or Submodel.")
    return InventoryResult(str(path), digest, inventory, ())


def _find_environment_name(names: list[str]) -> str | None:
    aasenv = sorted(name for name in names if name.lower().endswith("aasenv.json"))
    return aasenv[0] if aasenv else next((name for name in names if name.lower() == "aasx/data.json"), None)


def _has_valid_array_shape(root: dict[str, Any]) -> bool:
    for property_name in ("assetAdministrationShells", "submodels", "conceptDescriptions"):
        if property_name in root and not isinstance(root[property_name], list):
            return False
    return all(_has_valid_elements(_array(submodel, "submodelElements")) for submodel in _array(root, "submodels"))


def _has_valid_elements(elements: list[dict[str, Any]]) -> bool:
    for element in elements:
        for property_name in ("value", "submodelElements"):
            if property_name in element and not isinstance(element[property_name], list):
                return False
        if not _has_valid_elements(_array(element, "value") + _array(element, "submodelElements")):
            return False
    return True


def _build_inventory(root: dict[str, Any], parts: tuple[PackagePart, ...]) -> PackageInventory:
    shells = tuple(sorted(
        (InventoriedAas(_string(item, "id") or MISSING_ID, _string(item, "idShort"), _string(item, "assetInformation", "assetKind")) for item in _array(root, "assetAdministrationShells")),
        key=lambda item: item.id,
    ))
    submodels = tuple(sorted(
        (InventoriedSubmodel(identifier := (_string(item, "id") or MISSING_ID), _string(item, "idShort"), _reference(item, "semanticId"), f"submodels/{_escape(identifier)}") for item in _array(root, "submodels")),
        key=lambda item: item.id,
    ))
    elements: list[InventoriedElement] = []
    for submodel in sorted(_array(root, "submodels"), key=lambda item: _string(item, "id") or ""):
        identifier = _string(submodel, "id") or MISSING_ID
        _visit_elements(_array(submodel, "submodelElements"), f"submodels/{_escape(identifier)}/elements", elements)
    concepts = tuple(sorted(_string(item, "id") or MISSING_ID for item in _array(root, "conceptDescriptions")))
    return PackageInventory(parts, shells, submodels, tuple(sorted(elements, key=lambda item: item.canonical_path)), concepts)


def _visit_elements(values: list[dict[str, Any]], parent_path: str, result: list[InventoriedElement]) -> None:
    for index, element in enumerate(values):
        id_short = _string(element, "idShort")
        segment = _escape(id_short) if id_short else f"@{index}"
        path = f"{parent_path}/{segment}"
        model_type_value = element.get("modelType")
        model_type = model_type_value if isinstance(model_type_value, str) else _string(model_type_value, "name") if isinstance(model_type_value, dict) else None
        result.append(InventoriedElement(path, id_short, model_type, _reference(element, "semanticId")))
        _visit_elements(_array(element, "value") + _array(element, "submodelElements"), path, result)


def _array(value: object, property_name: str) -> list[dict[str, Any]]:
    if not isinstance(value, dict) or not isinstance(value.get(property_name), list):
        return []
    return [item for item in value[property_name] if isinstance(item, dict)]


def _string(value: object, *properties: str) -> str | None:
    current: object = value
    for property_name in properties:
        if not isinstance(current, dict):
            return None
        current = current.get(property_name)
    return current if isinstance(current, str) else None


def _reference(value: dict[str, Any], property_name: str) -> str | None:
    reference = value.get(property_name)
    if not isinstance(reference, dict) or not isinstance(reference.get("keys"), list):
        return None
    return next((key.get("value") for key in reference["keys"] if isinstance(key, dict) and isinstance(key.get("value"), str) and key["value"].strip()), None)


def _escape(value: str) -> str:
    return value.replace("~", "~0").replace("/", "~1")


def _first_duplicate(values: list[str]) -> str | None:
    seen: set[str] = set()
    for value in values:
        if value in seen:
            return value
        seen.add(value)
    return None


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _failure(path: Path, digest: str, code: str, message: str) -> InventoryResult:
    return InventoryResult(str(path), digest, None, ({"code": code, "severity": "error", "message": message, "location": {"packagePath": str(path)}, "evidence": {"inputSha256": digest}},))
