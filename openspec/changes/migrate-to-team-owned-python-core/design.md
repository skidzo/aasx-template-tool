## Decision

Python is the production language for this validator because it is the team's
maintainable, non-Microsoft, Linux-native option. This is a team-ownership
decision, not a claim that Python is universally superior for digital twins.

The validator remains a batch evidence tool. Live AAS hosting, device
integration and BaSyx deployment stay independent decisions; Java is a strong
option there when the operating environment is Java-first.

## Architecture

- `src/aasx_template_tool/`: pure Python package for inventory, policies,
  reports and command dispatch.
- `tests/`: pytest fixtures mirrored from the current public contract.
- `pyproject.toml`: pinned, auditable runtime and test dependencies.
- `scripts/interop/`: optional BaSyx and FA3ST evidence adapters, excluded
  from normal unit tests.

AASX opening begins with standard-library ZIP and JSON handling to preserve the
current read-only behaviour. A typed AAS dependency is a separate, evidence-led
decision after comparing maintained candidates against the parity corpus.

## Migration sequence

1. Freeze the current C# fixture corpus and canonical JSON/exit-code contract.
2. Implement Python report and path-policy primitives with byte-level fixture
   tests.
3. Port read-only inventory and profile Semantic-ID validation.
4. Run C# and Python against the same corpus; document every intentional
   difference.
5. Switch the documented CLI to Python and remove C# only after parity passes.

## Risks

Python's dynamic typing can weaken model contracts. Counter this through small
immutable data models, strict JSON fixtures, deterministic ordering, and
mypy/ruff/pytest in CI. Do not compensate by importing Package Explorer code.
