#!/usr/bin/env python3
"""Verify retained C# validate output against the checked-in parity corpus."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PARITY_ROOT = ROOT / "tests" / "fixtures" / "parity"


def normalize(value: object, package: Path, fixture_path: str) -> object:
    if isinstance(value, dict):
        return {key: normalize(item, package, fixture_path) for key, item in value.items()}
    if isinstance(value, list):
        return [normalize(item, package, fixture_path) for item in value]
    if isinstance(value, str):
        return value.replace(str(package.resolve()), "fixture://" + fixture_path)
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dotnet", default="dotnet", help="dotnet command or SDK path")
    args = parser.parse_args()
    manifest = json.loads((PARITY_ROOT / "validation-cases.json").read_text(encoding="utf-8"))
    failures: list[str] = []

    with tempfile.TemporaryDirectory(prefix="aasx-template-tool-parity-") as temporary:
        output_root = Path(temporary)
        for case in manifest["cases"]:
            package = PARITY_ROOT / case["package"]
            report_path = output_root / (case["name"] + ".json")
            command = [args.dotnet, "run", "--no-build", "--configuration", "Release", "--project", str(ROOT / "src" / "AasxTemplateTool.Cli"), "--", "validate", str(package), "--report", str(report_path)]
            if "profile" in case:
                command.extend(["--profile", str(ROOT / "profiles" / case["profile"])])
            result = subprocess.run(command, text=True, capture_output=True, check=False)
            if result.returncode != case["exitCode"]:
                failures.append(f"{case['name']}: exit {result.returncode}, expected {case['exitCode']}: {result.stderr.strip()}")
                continue
            actual = json.loads(report_path.read_text(encoding="utf-8"))
            actual["generatedAtUtc"] = "<normalized>"
            actual["tool"]["runtime"] = "<normalized>"
            actual["tool"]["operatingSystem"] = "<normalized>"
            actual = normalize(actual, package, case["package"])
            expected = json.loads((PARITY_ROOT / "reference-reports" / (case["name"] + ".json")).read_text(encoding="utf-8"))
            if actual != expected:
                failures.append(f"{case['name']}: normalized report differs from golden")

    if failures:
        print("\n".join(failures))
        return 1
    print(f"verified {len(manifest['cases'])} C# reference parity cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
