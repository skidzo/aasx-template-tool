#!/usr/bin/env python3
"""Create read-only review requests and evidence for one configured package set."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from aasx_template_tool.agent_plan import run_agent_request


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-list", required=True, type=Path)
    parser.add_argument("--package-dir", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    package_set = json.loads(args.package_list.read_text(encoding="utf-8"))
    package_names = package_set.get("packages")
    if not isinstance(package_names, list) or not package_names:
        raise SystemExit("package list must contain a non-empty packages array")
    if args.output_dir.exists():
        raise SystemExit(f"protected output directory already exists: {args.output_dir}")
    args.output_dir.mkdir(parents=True)

    index: list[dict[str, object]] = []
    for ordinal, package_name in enumerate(package_names, start=1):
        package_path = (args.package_dir / package_name).resolve(strict=True)
        stem = package_path.stem.replace(" ", "_")
        request_path = args.output_dir / f"{ordinal:02d}_{stem}.request.json"
        evidence_path = args.output_dir / f"{ordinal:02d}_{stem}.evidence.json"
        request = {
            "schemaVersion": "1.0",
            "operation": "review-template",
            "input": str(package_path),
            "profile": str(args.profile.resolve(strict=True)),
            "typedValidation": True,
            "requiredExternalGates": ["package-explorer"],
            "classification": "review-template",
        }
        request_path.write_text(
            json.dumps(request, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        evidence = run_agent_request(request_path)
        evidence_path.write_text(
            json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        index.append({
            "package": package_name,
            "request": request_path.name,
            "evidence": evidence_path.name,
            "decision": evidence["decision"],
            "remainingGates": evidence["remainingGates"],
        })

    (args.output_dir / "index.json").write_text(
        json.dumps({
            "schemaVersion": "1.0",
            "domainPack": package_set.get("domainPack"),
            "reviews": index,
        }, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
