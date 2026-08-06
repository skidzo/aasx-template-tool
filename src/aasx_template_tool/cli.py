"""Minimal local-only validate command."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import platform
import sys
from typing import Sequence

from .contracts import ExitCode, is_distinct_output, is_local_path
from .inventory import PackageInventory, read_inventory
from .policies import read_profile, validate_semantic_ids
from .reports import create_report, serialize_report

TOOL_NAME = "aasx-template-tool"
TOOL_VERSION = "0.1.0-dev"


def main(args: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if args is None else args)
    if arguments == ["--version"]:
        print(f"{TOOL_NAME} {TOOL_VERSION}")
        return ExitCode.SUCCESS
    parsed = _parse(arguments)
    if parsed is None:
        return ExitCode.INVALID_INVOCATION
    package, profile_path, report_path, overwrite, verbose = parsed
    if not all(is_local_path(path) for path in (package, *(value for value in (profile_path, report_path) if value is not None))):
        return _error("only local file paths are allowed", ExitCode.INVALID_INVOCATION)
    if report_path is not None and not is_distinct_output(report_path, [package]):
        return _error("report path must differ from input paths", ExitCode.OUTPUT_COLLISION)

    inventory_result = read_inventory(package)
    findings = list(inventory_result.findings)
    profile_provenance = None
    if profile_path is not None:
        profile_result = read_profile(profile_path)
        findings.extend(profile_result.findings)
        if profile_result.profile is not None:
            profile = profile_result.profile
            profile_provenance = {"identifier": profile.identifier, "version": profile.version, "sha256": profile.sha256}
            if inventory_result.inventory is not None:
                findings.extend(validate_semantic_ids(profile, inventory_result.inventory, inventory_result.input_path))

    report = create_report(
        "validate",
        datetime.now(timezone.utc),
        {"name": TOOL_NAME, "version": TOOL_VERSION, "runtime": platform.python_version(), "operatingSystem": platform.platform()},
        findings,
        input={"path": inventory_result.input_path, "sha256": inventory_result.input_sha256},
        profile=profile_provenance,
        inventory=_inventory_for_report(inventory_result.inventory),
    )
    content = serialize_report(report)
    if verbose:
        summary = report["summary"]
        print(f"validate: info={summary['infoCount']}, warning={summary['warningCount']}, error={summary['errorCount']}", file=sys.stderr)
    if report_path is not None:
        destination = Path(report_path).resolve(strict=False)
        if destination.exists() and not overwrite:
            return _error(f"refusing to overwrite {destination}", ExitCode.OUTPUT_COLLISION)
        destination.write_text(content, encoding="utf-8")
    else:
        print(content, end="")

    if profile_path is not None and profile_provenance is None:
        return ExitCode.PROFILE_FAILURE
    if not inventory_result.is_readable:
        return ExitCode.INPUT_FAILURE
    return ExitCode.POLICY_FAILURE if any(finding["severity"] == "error" for finding in findings) else ExitCode.SUCCESS


def _parse(arguments: list[str]) -> tuple[str, str | None, str | None, bool, bool] | None:
    if not arguments or arguments[0] != "validate":
        _error("expected validate", ExitCode.INVALID_INVOCATION)
        return None
    inputs: list[str] = []
    profile = report = None
    overwrite = verbose = False
    index = 1
    while index < len(arguments):
        argument = arguments[index]
        if argument == "--overwrite":
            overwrite = True
        elif argument in ("--verbose", "-v"):
            verbose = True
        elif argument in ("--profile", "--report"):
            index += 1
            if index >= len(arguments):
                _error(f"{argument} requires a local path.", ExitCode.INVALID_INVOCATION)
                return None
            if argument == "--profile":
                profile = arguments[index]
            else:
                report = arguments[index]
        elif argument.startswith("-"):
            _error(f"unknown option: {argument}", ExitCode.INVALID_INVOCATION)
            return None
        else:
            inputs.append(argument)
        index += 1
    if len(inputs) != 1:
        _error("validate requires exactly 1 local input path(s).", ExitCode.INVALID_INVOCATION)
        return None
    return inputs[0], profile, report, overwrite, verbose


def _inventory_for_report(inventory: PackageInventory | None) -> dict[str, object] | None:
    if inventory is None:
        return None
    return {
        "parts": [{"path": item.path, "length": item.length} for item in inventory.parts],
        "assetAdministrationShells": [
            _without_none({"id": item.id, "idShort": item.id_short, "assetKind": item.asset_kind})
            for item in inventory.asset_administration_shells
        ],
        "submodels": [
            _without_none({"id": item.id, "idShort": item.id_short, "semanticId": item.semantic_id, "canonicalPath": item.canonical_path})
            for item in inventory.submodels
        ],
        "elements": [
            _without_none({"canonicalPath": item.canonical_path, "idShort": item.id_short, "modelType": item.model_type, "semanticId": item.semantic_id})
            for item in inventory.elements
        ],
        "conceptDescriptionIds": list(inventory.concept_description_ids),
    }


def _without_none(value: dict[str, object]) -> dict[str, object]:
    return {key: item for key, item in value.items() if item is not None}


def _error(message: str, code: ExitCode) -> int:
    print(f"{TOOL_NAME}: {message}", file=sys.stderr)
    return code
