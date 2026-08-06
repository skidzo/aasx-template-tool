import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))

from aasx_template_tool import ExitCode, is_distinct_output, is_local_path
from aasx_template_tool.reports import FindingSeverity, create_report, serialize_report


def test_report_envelope_is_deterministic() -> None:
    report = create_report(
        "validate",
        datetime(2026, 8, 6, 10, 0, tzinfo=timezone.utc),
        {"name": "aasx-template-tool", "version": "0.1.0", "runtime": "python", "operatingSystem": "linux"},
        [
            {"code": "Z", "severity": FindingSeverity.WARNING, "message": "later", "location": {"packagePath": "x.aasx"}},
            {"code": "A", "severity": FindingSeverity.ERROR, "message": "first", "location": {"packagePath": "x.aasx"}},
        ],
    )
    assert [finding["code"] for finding in report["findings"]] == ["A", "Z"]
    assert report["summary"] == {"infoCount": 0, "warningCount": 1, "errorCount": 1}
    assert '"schemaVersion": "1.0"' in serialize_report(report)

def test_exit_codes_match_documented_contract() -> None:
    assert [int(code) for code in ExitCode] == [0, 10, 20, 21, 22, 23, 24, 70]


def test_path_policy_rejects_network_and_url_inputs() -> None:
    assert is_local_path("fixture.aasx")
    assert is_local_path("file:///tmp/fixture.aasx")
    assert not is_local_path("https://example.org/fixture.aasx")
    assert not is_local_path("//server/fixture.aasx")
    assert not is_local_path(r"\\server\fixture.aasx")


def test_output_must_differ_from_inputs() -> None:
    assert not is_distinct_output("/tmp/input.aasx", ["/tmp/input.aasx"])
    assert is_distinct_output("/tmp/report.json", ["/tmp/input.aasx"])
