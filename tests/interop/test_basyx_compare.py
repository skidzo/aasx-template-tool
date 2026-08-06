from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "scripts" / "interop" / "basyx_compare.py"
FIXTURES = ROOT / "tests" / "fixtures" / "basyx"
class BasyxCompareHarnessTests(unittest.TestCase):
    def run_harness(self, package: Path, report: Path, sdk: Path | None) -> tuple[int, dict]:
        environment = os.environ.copy()
        environment["BASYX_PYTHON_SDK"] = str(sdk or FIXTURES / "missing-sdk")
        result = subprocess.run([sys.executable, str(HARNESS), str(package), str(report)], cwd=ROOT, env=environment, text=True, capture_output=True, check=False)
        return result.returncode, json.loads(result.stdout)
    def test_failed_state_when_native_report_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            code, payload = self.run_harness(FIXTURES / "sample-package.aasx", Path(directory) / "missing-report.json", None)
        self.assertEqual(21, code)
        self.assertEqual("failed", payload["state"])
    def test_skipped_state_when_basyx_checkout_is_unavailable(self) -> None:
        code, payload = self.run_harness(FIXTURES / "sample-package.aasx", FIXTURES / "native-report.json", None)
        self.assertEqual(0, code)
        self.assertEqual("skipped", payload["state"])
    def test_passed_state_against_explicit_aasx_fixture(self) -> None:
        package = os.environ.get("IDTA02033_FIXTURE_AASX")
        report = os.environ.get("IDTA02033_NATIVE_REPORT")
        if not package or not report:
            self.skipTest("set IDTA02033_FIXTURE_AASX and IDTA02033_NATIVE_REPORT for a real BaSyx read fixture")
        sdk = Path(os.environ.get("BASYX_PYTHON_SDK", "/home/johannes/Dokumente/hub/basyx-python-sdk/sdk"))
        code, payload = self.run_harness(Path(package), Path(report), sdk)
        self.assertEqual(0, code)
        self.assertEqual("passed", payload["state"])
