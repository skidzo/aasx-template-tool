"""Read-only AASX template evidence primitives."""

from .contracts import ExitCode, is_distinct_output, is_local_path
from .reports import FindingSeverity, create_report, serialize_report
from .inventory import InventoryResult, read_inventory
