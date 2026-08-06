"""Versioned Semantic-ID profile validation."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

from .inventory import PackageInventory


@dataclass(frozen=True)
class SemanticIdPolicy:
    version_mode: str
    major_version: int


@dataclass(frozen=True)
class TemplatePolicyProfile:
    identifier: str
    version: str
    semantic_id_policy: SemanticIdPolicy
    sha256: str


@dataclass(frozen=True)
class ProfileLoadResult:
    profile: TemplatePolicyProfile | None
    findings: tuple[dict[str, object], ...]


def read_profile(path: str | Path) -> ProfileLoadResult:
    profile_path = Path(path).resolve(strict=False)
    if not profile_path.is_file():
        return _failure(profile_path, "PROFILE-NOT-FOUND", "Profile file does not exist.")
    try:
        content = profile_path.read_bytes()
        root = json.loads(content)
    except json.JSONDecodeError:
        return _failure(profile_path, "PROFILE-MALFORMED", "Profile JSON is malformed.")
    if not isinstance(root, dict) or root.get("schemaVersion") != "1.0":
        return _failure(profile_path, "PROFILE-SCHEMA-UNSUPPORTED", "Profile schemaVersion must be 1.0.")
    identifier, version = root.get("id"), root.get("version")
    if not isinstance(identifier, str) or not identifier.strip() or not isinstance(version, str) or not version.strip():
        return _failure(profile_path, "PROFILE-METADATA-MISSING", "Profile requires id and version.")
    policy = root.get("semanticIdPolicy")
    if not isinstance(policy, dict):
        return _failure(profile_path, "PROFILE-SEMANTIC-POLICY-MISSING", "Profile requires semanticIdPolicy.")
    mode, major = policy.get("versionMode"), policy.get("majorVersion")
    if mode not in {"major-only", "major-and-minor"} or not isinstance(major, int) or isinstance(major, bool) or major < 0:
        return _failure(profile_path, "PROFILE-SEMANTIC-POLICY-INVALID", "semanticIdPolicy requires supported versionMode and non-negative majorVersion.")
    return ProfileLoadResult(TemplatePolicyProfile(identifier, version, SemanticIdPolicy(mode, major), sha256(content).hexdigest()), ())


def validate_semantic_ids(profile: TemplatePolicyProfile, inventory: PackageInventory, package_path: str | Path) -> tuple[dict[str, object], ...]:
    findings: list[dict[str, object]] = []
    subjects = [(item.semantic_id, item.canonical_path) for item in inventory.submodels]
    subjects.extend((item.semantic_id, item.canonical_path) for item in inventory.elements)
    for semantic_id, canonical_path in subjects:
        if semantic_id is None:
            continue
        code, message = check_semantic_id(semantic_id, profile.semantic_id_policy)
        if code is not None:
            findings.append({
                "code": code,
                "severity": "error",
                "message": message,
                "location": {"packagePath": str(package_path), "elementPath": canonical_path},
                "evidence": {"semanticId": semantic_id, "profile": profile.identifier},
            })
    return tuple(sorted(findings, key=lambda finding: str(dict(finding["location"])["elementPath"])))


def check_semantic_id(semantic_id: str | None, policy: SemanticIdPolicy) -> tuple[str | None, str | None]:
    if not semantic_id or not semantic_id.strip():
        return "SEMANTIC-ID-MISSING", "Semantic ID is required by this policy."
    if policy.major_version < 0:
        return "SEMANTIC-ID-POLICY-INVALID", "Required semantic major version must not be negative."
    segments = [segment for segment in semantic_id.rstrip("/").split("/") if segment]
    major = str(policy.major_version)
    is_major_only = bool(segments) and segments[-1] == major
    has_major_and_minor = len(segments) >= 2 and segments[-2] == major and segments[-1].isascii() and segments[-1].isdigit()
    if policy.version_mode == "major-only" and has_major_and_minor:
        return "SEMANTIC-ID-MINOR-VERSION", "Semantic ID must use its major version only."
    if policy.version_mode == "major-only" and not is_major_only:
        return "SEMANTIC-ID-MAJOR-VERSION-MISMATCH", f"Semantic ID must end in /{major}."
    if policy.version_mode == "major-and-minor" and not has_major_and_minor:
        return "SEMANTIC-ID-MINOR-VERSION-MISSING", f"Semantic ID must end in /{major}/<minor>."
    return None, None


def _failure(path: Path, code: str, message: str) -> ProfileLoadResult:
    return ProfileLoadResult(None, ({"code": code, "severity": "error", "message": message, "location": {"packagePath": str(path)}},))
