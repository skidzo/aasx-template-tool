"""Deterministic report-envelope primitives."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from enum import StrEnum
import json


class FindingSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


def create_report(
    command: str,
    generated_at: datetime,
    tool: Mapping[str, str],
    findings: Iterable[Mapping[str, object]] = (),
) -> dict[str, object]:
    """Create a schema-1.0 report with deterministic finding order."""
    ordered_findings = sorted(
        (dict(finding) for finding in findings),
        key=lambda finding: (
            str(finding["code"]),
            str(dict(finding["location"])["packagePath"]),
        ),
    )
    summary = {
        "infoCount": sum(finding["severity"] == FindingSeverity.INFO for finding in ordered_findings),
        "warningCount": sum(finding["severity"] == FindingSeverity.WARNING for finding in ordered_findings),
        "errorCount": sum(finding["severity"] == FindingSeverity.ERROR for finding in ordered_findings),
    }
    return {
        "schemaVersion": "1.0",
        "command": command,
        "generatedAtUtc": generated_at.astimezone(timezone.utc).isoformat(),
        "tool": dict(tool),
        "findings": ordered_findings,
        "summary": summary,
    }


def serialize_report(report: Mapping[str, object]) -> str:
    """Serialize a report without platform-dependent formatting."""
    return json.dumps(report, indent=2, sort_keys=True) + "\n"
