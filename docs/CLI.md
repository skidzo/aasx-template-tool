# CLI reference

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | successful execution; no error-severity finding |
| `10` | policy failure; a completed evaluation emitted error-severity findings |
| `20` | invalid invocation or unsupported command/options |
| `21` | input failure, including unreadable or structurally invalid package |
| `22` | invalid, unavailable, or contradictory policy profile |
| `23` | output collision; an existing output was protected because `--overwrite` was absent |
| `24` | Package Explorer compatibility divergence outside approved normalizations |
| `70` | unexpected internal failure |

Future commands always write their complete report before returning `10` for a
policy failure. Invocation, input, profile, output-collision, compatibility,
and internal failures remain distinct so CI can act on them deterministically.

## JSON reports

The canonical JSON envelope is version `1.0`; its schema is
`schemas/report-envelope-1.0.schema.json`. Every report contains the command,
UTC generation time, tool/runtime provenance, findings, and an aggregated
severity summary. Input, profile, and compatibility provenance are included
when the selected command has them.
