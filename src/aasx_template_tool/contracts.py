"""Language-neutral CLI contract primitives mirrored from the retained reference."""

from __future__ import annotations

from enum import IntEnum
from pathlib import Path
from urllib.parse import urlparse


class ExitCode(IntEnum):
    SUCCESS = 0
    POLICY_FAILURE = 10
    INVALID_INVOCATION = 20
    INPUT_FAILURE = 21
    PROFILE_FAILURE = 22
    OUTPUT_COLLISION = 23
    COMPATIBILITY_DIVERGENCE = 24
    INTERNAL_FAILURE = 70


def is_local_path(path: str) -> bool:
    """Accept local filesystem paths, reject URLs and UNC/network paths."""
    if not path or path.startswith(("//", "\\\\")):
        return False
    parsed = urlparse(path)
    return not parsed.scheme or parsed.scheme == "file"


def is_distinct_output(output: str, inputs: list[str]) -> bool:
    """Prevent a report from overwriting any supplied input."""
    destination = Path(output).resolve(strict=False)
    return all(destination != Path(input_path).resolve(strict=False) for input_path in inputs)
