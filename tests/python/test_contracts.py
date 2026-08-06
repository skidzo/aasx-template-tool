import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))

from aasx_template_tool import ExitCode, is_distinct_output, is_local_path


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
