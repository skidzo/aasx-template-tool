## Why

The current validator core is C#/.NET, but the owning team does not develop C#
and wants to avoid Microsoft code bases. Continuing the implementation would
create a maintenance dependency the team cannot responsibly own. Package
Explorer remains an external compatibility oracle, not a reason to retain its
language or code base.

## What Changes

- Replace the production C#/.NET validator core and CLI with a Python 3.11+ implementation, with optional Rust components only for measured parsing or safety-critical hot paths.
- Preserve the public local CLI contract: read-only inputs, JSON reports,
  stable findings, explicit overwrite protection and evidence separation.
- Retain the existing C# implementation only as a temporary behavioural reference until the Python parity corpus passes; do not extend it further.
- Keep Java/BaSyx and Package Explorer as optional external interoperability
  checks, never as production validator dependencies.

## Non-Goals

- Rewriting Package Explorer, BaSyx, FA3ST, or the IDTA generator.
- Adding a GUI, a cloud service, or automatic AASX repair.
- Claiming typed AAS-model conformance before a dependency and corpus decision.

## Acceptance Criteria

- Python runs the current validation fixtures and produces equivalent findings, exit codes and protected-output behaviour.
- Any Rust component has a narrow, versioned JSON/CLI boundary and is adopted only when a benchmark or safety case shows a clear benefit.
- The Python production path is Linux/headless/local-only and has no .NET,
  WPF, Wine, or Package Explorer runtime dependency.
- A pinned parity corpus covers valid, corrupt, malformed, empty and policy
  fixtures before the C# path is removed.
- README, portability and reader-decision documents identify Python as the
  production core and Package Explorer only as an external acceptance oracle.

## Rollback

Keep the current C# implementation and existing generator/BaSyx/Package
Explorer gates intact until the Python parity gate is passed. Reverting the
change means continuing those existing routes without a Python release gate.
