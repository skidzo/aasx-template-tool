from __future__ import annotations

import json
from pathlib import Path
import os
import subprocess
import sys


ROOT = Path(__file__).parents[2]
PARITY = ROOT / "tests/fixtures/parity"


def _normalize(value: object, package: Path, fixture_path: str) -> object:
    if isinstance(value, dict):
        return {key: _normalize(item, package, fixture_path) for key, item in value.items()}
    if isinstance(value, list):
        return [_normalize(item, package, fixture_path) for item in value]
    if isinstance(value, str):
        return value.replace(str(package.resolve()), "fixture://" + fixture_path)
    return value


def test_validate_matches_frozen_csharp_goldens(tmp_path: Path) -> None:
    manifest = json.loads((PARITY / "validation-cases.json").read_text())
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    for case in manifest["cases"]:
        package = PARITY / case["package"]
        report_path = tmp_path / f"{case['name']}.json"
        command = [sys.executable, "-m", "aasx_template_tool", "validate", str(package), "--report", str(report_path)]
        if "profile" in case:
            command.extend(["--profile", str(ROOT / "profiles" / case["profile"])])
        result = subprocess.run(command, text=True, capture_output=True, env=environment, check=False)
        assert result.returncode == case["exitCode"], result.stderr
        actual = json.loads(report_path.read_text())
        actual["generatedAtUtc"] = "<normalized>"
        actual["tool"]["runtime"] = "<normalized>"
        actual["tool"]["operatingSystem"] = "<normalized>"
        actual = _normalize(actual, package, case["package"])
        expected = json.loads((PARITY / "reference-reports" / f"{case['name']}.json").read_text())
        assert actual == expected


def test_validate_protects_existing_report(tmp_path: Path) -> None:
    report = tmp_path / "report.json"
    report.write_text("existing")
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    result = subprocess.run(
        [sys.executable, "-m", "aasx_template_tool", "validate", str(PARITY / "packages/valid.aasx"), "--report", str(report)],
        text=True, capture_output=True, env=environment, check=False,
    )
    assert result.returncode == 23
    assert report.read_text() == "existing"
