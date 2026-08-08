import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "src"))

from aasx_template_tool.inventory import InventoriedElement, PackageInventory, read_inventory
from aasx_template_tool.policies import SemanticIdPolicy, check_semantic_id, read_profile, validate_semantic_ids


def test_repository_generic_profile_loads() -> None:
    root = Path(__file__).parents[2]
    result = read_profile(root / "profiles" / "generic-smt-1.0.json")
    assert result.profile is not None
    assert result.profile.identifier == "generic-smt"
    assert result.profile.semantic_id_policy == SemanticIdPolicy("major-only", 1)


def test_major_only_semantic_id_policy_matches_reference() -> None:
    policy = SemanticIdPolicy("major-only", 1)
    assert check_semantic_id("https://admin-shell.io/idta/02033/1", policy) == (None, None)
    assert check_semantic_id("https://admin-shell.io/idta/02033/1/0", policy)[0] == "SEMANTIC-ID-MINOR-VERSION"


def test_profile_validation_reports_element_location() -> None:
    profile = read_profile(Path(__file__).parents[2] / "profiles" / "generic-smt-1.0.json").profile
    assert profile is not None
    inventory = PackageInventory((), (), (), (InventoriedElement("submodels/sm/elements/property", "property", "Property", "https://admin-shell.io/idta/02033/1/0"),), ())
    finding = validate_semantic_ids(profile, inventory, "fixture.aasx")[0]
    assert finding["code"] == "SEMANTIC-ID-MINOR-VERSION"
    assert finding["location"] == {"packagePath": "fixture.aasx", "elementPath": "submodels/sm/elements/property"}


def test_malformed_profile_is_a_stable_diagnostic(tmp_path: Path) -> None:
    profile = tmp_path / "profile.json"
    profile.write_text("{")
    assert read_profile(profile).findings[0]["code"] == "PROFILE-MALFORMED"


def test_checked_in_policy_fixture_matches_reference_diagnostic() -> None:
    root = Path(__file__).parents[2]
    profile = read_profile(root / "profiles/generic-smt-1.0.json").profile
    assert profile is not None
    inventory = read_inventory(root / "tests/fixtures/parity/packages/policy-minor.aasx").inventory
    assert inventory is not None
    assert [finding["code"] for finding in validate_semantic_ids(profile, inventory, "fixture.aasx")] == ["SEMANTIC-ID-MINOR-VERSION"]


def test_repository_major_and_minor_profile_accepts_minor_fixture() -> None:
    root = Path(__file__).resolve().parents[2]
    profile = read_profile(root / "profiles/generic-smt-major-and-minor-1.0.json").profile
    inventory = read_inventory(root / "tests/fixtures/parity/packages/policy-minor.aasx").inventory

    findings = validate_semantic_ids(profile, inventory, "fixture.aasx")

    assert findings == ()
