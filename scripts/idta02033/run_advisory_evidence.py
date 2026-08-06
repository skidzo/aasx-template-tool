#!/usr/bin/env python3
"""Generate non-mutating IDTA 02033 advisory evidence for the six review AASX files."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone


TOOL_ROOT = Path(__file__).resolve().parents[2]
DOMAIN_PACK = TOOL_ROOT / "domains" / "idta02033-1.0"
PACKAGE_LIST = DOMAIN_PACK / "review-packages.json"
PROFILE = DOMAIN_PACK / "policy.json"
CLI_PROJECT = TOOL_ROOT / "src" / "AasxTemplateTool.Cli"
BASYX_HARNESS = TOOL_ROOT / "scripts" / "interop" / "basyx_compare.py"
FAAAST_HARNESS = TOOL_ROOT / "scripts" / "interop" / "faaast_smoke.py"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_revision(path: Path) -> str | None:
    result = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], text=True, capture_output=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def git_worktree_dirty(path: Path) -> bool | None:
    result = subprocess.run(["git", "-C", str(path), "status", "--porcelain"], text=True, capture_output=True, check=False)
    return bool(result.stdout.strip()) if result.returncode == 0 else None


def parse_harness(result: subprocess.CompletedProcess[str]) -> dict:
    try:
        payload = json.loads(result.stdout)
        if isinstance(payload, dict) and isinstance(payload.get("state"), str):
            return payload
    except json.JSONDecodeError:
        pass
    return {
        "schemaVersion": "1.0",
        "state": "failed",
        "reason": "Harness did not return a JSON state.",
        "exitCode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--idta-repository", required=True, type=Path, help="Canonical IDTA repository root.")
    parser.add_argument("--evidence-dir", required=True, type=Path, help="New explicit output directory outside AASX input paths.")
    parser.add_argument("--dotnet", default="dotnet", help="Path or command for the .NET SDK.")
    parser.add_argument("--overwrite", action="store_true", help="Allow replacement of an existing evidence directory.")
    args = parser.parse_args()

    idta_repository = args.idta_repository.resolve()
    input_directory = idta_repository / "examples" / "idta-validation"
    evidence_directory = args.evidence_dir.resolve()
    if not idta_repository.is_dir() or not input_directory.is_dir():
        parser.error("--idta-repository must contain examples/idta-validation")
    if evidence_directory == input_directory or input_directory in evidence_directory.parents:
        parser.error("--evidence-dir must be outside the source AASX directory")
    if evidence_directory.exists() and any(evidence_directory.iterdir()) and not args.overwrite:
        parser.error("--evidence-dir already contains evidence; pass --overwrite to replace it")
    evidence_directory.mkdir(parents=True, exist_ok=True)

    package_names = json.loads(PACKAGE_LIST.read_text(encoding="utf-8"))["packages"]
    package_paths = [input_directory / package_name for package_name in package_names]
    missing = [str(path) for path in package_paths if not path.is_file()]
    if missing:
        parser.error("missing selected review package(s): " + ", ".join(missing))

    tool_version = subprocess.run([args.dotnet, "run", "--project", str(CLI_PROJECT), "--", "--version"], text=True, capture_output=True, check=False)
    if tool_version.returncode != 0:
        parser.error("could not execute advisory CLI with --dotnet: " + tool_version.stderr.strip())

    package_explorer = {
        "state": "not-run",
        "reason": "Manual Package Explorer assessment remains the reviewer acceptance gate.",
        "command": "Record revision, checked files, warnings, errors and manual observation in a reviewer evidence record.",
    }
    entries = []
    for package_path in package_paths:
        stem = package_path.stem
        native_path = evidence_directory / "native" / f"{stem}.json"
        native_path.parent.mkdir(parents=True, exist_ok=True)
        native_command = [args.dotnet, "run", "--project", str(CLI_PROJECT), "--", "validate", str(package_path), "--profile", str(PROFILE), "--report", str(native_path)]
        if args.overwrite:
            native_command.append("--overwrite")
        native_run = subprocess.run(native_command, text=True, capture_output=True, check=False)
        native = json.loads(native_path.read_text(encoding="utf-8")) if native_path.is_file() else None
        native_state = "passed" if native_run.returncode == 0 and native is not None else "failed"

        basyx_run = subprocess.run([sys.executable, str(BASYX_HARNESS), str(package_path), str(native_path)], text=True, capture_output=True, check=False)
        basyx = parse_harness(basyx_run)
        basyx["command"] = [sys.executable, str(BASYX_HARNESS), str(package_path), str(native_path)]
        basyx_path = evidence_directory / "basyx" / f"{stem}.json"
        write_json(basyx_path, basyx)

        faaast_run = subprocess.run([sys.executable, str(FAAAST_HARNESS)], text=True, capture_output=True, check=False, env=os.environ.copy())
        faaast = parse_harness(faaast_run)
        faaast["command"] = [sys.executable, str(FAAAST_HARNESS)]
        faaast_path = evidence_directory / "faaast" / f"{stem}.json"
        write_json(faaast_path, faaast)

        entries.append({
            "packagePath": str(package_path),
            "sha256": sha256(package_path),
            "native": {"state": native_state, "command": native_command, "reportPath": str(native_path), "summary": native.get("summary") if native else None},
            "basyx": {"state": basyx["state"], "reportPath": str(basyx_path)},
            "packageExplorer": package_explorer,
            "faaast": {"state": faaast["state"], "reportPath": str(faaast_path)},
        })

    manifest = {
        "schemaVersion": "1.0",
        "kind": "idta02033-advisory-evidence",
        "generatedAtUtc": datetime.now(timezone.utc).isoformat(),
        "domainPack": {"path": str(DOMAIN_PACK), "profilePath": str(PROFILE), "profileSha256": sha256(PROFILE)},
        "tool": {"repository": str(TOOL_ROOT), "commit": git_revision(TOOL_ROOT), "worktreeDirty": git_worktree_dirty(TOOL_ROOT), "version": tool_version.stdout.strip()},
        "idtaRepository": {"path": str(idta_repository), "commit": git_revision(idta_repository), "worktreeDirty": git_worktree_dirty(idta_repository)},
        "packages": entries,
    }
    write_json(evidence_directory / "manifest.json", manifest)
    return 0 if all(entry["native"]["state"] == "passed" for entry in entries) else 10


if __name__ == "__main__":
    raise SystemExit(main())
