## Decision

Python is the production language for the validator because it is the team's maintainable, non-Microsoft, Linux-native option. Rust is an optional implementation detail for bounded parsing or performance work, not a second business-logic stack.

The validator remains a batch evidence tool. Live AAS hosting, device
integration and BaSyx deployment stay independent decisions; Java is a strong
option there when the operating environment is Java-first.

## Confirmed decisions

- Python 3.11+ is the supported production minimum.
- The first Python inventory owns read-only ZIP and JSON handling; a typed AAS dependency is deferred until parity evidence requires one.
- Rust is considered only after Python inventory parity and only behind a narrow, versioned JSON/stdin interface; it must show a documented safety or performance benefit.
- A later natural-language assistant may translate intent into explicit local commands, but may not bypass path, overwrite, or evidence controls.
- C# remains a temporary behavioural reference until Python passes the fixture corpus and one IDTA advisory run; removal is a separate reviewed cutover change.
- Package Explorer remains separately maintained and is used through differential evidence only; no source sharing or production dependency is permitted.

## Architecture

- `src/aasx_template_tool/`: Python inventory, policies, reports, CLI and natural-language-facing orchestration.
- `tests/`: pytest fixtures mirrored from the current public contract.
- `pyproject.toml`: pinned, auditable runtime and test dependencies.
- `rust/` only when a benchmarked component needs it; communicate through a small JSON/stdin boundary, never through shared business logic.
- `scripts/interop/`: optional BaSyx and FA3ST evidence adapters, excluded
  from normal unit tests.

AASX opening begins with Python ZIP and JSON handling to preserve current read-only behaviour. A typed AAS dependency is a separate evidence-led decision. A Rust spike may compare basyx-rust-sdk and an owned parser only after the Python core has a passing parity corpus.

## Migration sequence

1. Freeze the current C# fixture corpus and canonical JSON/exit-code contract.
2. Implement Python report, path-policy, read-only inventory and profile Semantic-ID validation with byte-level fixture tests.
3. Run C# and Python against the same corpus; document every intentional difference.
4. Optionally spike a Rust parser behind a JSON/stdin boundary only where a benchmark or safety case justifies it.
5. Switch the documented CLI to Python and remove C# only after parity passes.

## Risks

Python dynamic typing can weaken model contracts; counter it through immutable data models, strict JSON fixtures, deterministic ordering, mypy/ruff/pytest, and property tests. A Rust component can reduce parser risk, but introduces FFI/protocol and maintenance cost; use it only when measured.
