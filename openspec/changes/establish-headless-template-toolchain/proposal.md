## Why

Submodel-template authors currently need several disconnected steps to turn a
generated AASX package into reliable review evidence: repository-specific
checks, standards I/O checks, a Package Explorer assessment, and manually
exported documentation. The available Linux Package Explorer UI is useful for
inspection, but a GUI is neither needed nor appropriate as a reproducible
release dependency. A headless Linux toolchain is needed to make those checks,
documentation artifacts, and release decisions deterministic and CI-ready.

## What Changes

- Introduce a new .NET 8, Linux-native, headless CLI project named
  `aasx-template-tool`.
- Define a stable command surface for package validation, reviewer-compatible
  assessment, AsciiDoc export, semantic diff, and directory-level release
  checks.
- Define versioned compatibility profiles instead of encoding IDTA/WG policy in
  command implementation.
- Produce human-readable terminal summaries plus stable JSON evidence with
  provenance, finding codes, and documented exit codes.
- Establish differential/golden verification against a pinned Package Explorer
  reference corpus for assessment and documentation behavior.
- Explicitly exclude GUI, Windows-only runtime dependencies, Wine, publishing,
  and mutation of input AASX packages.

## Capabilities

### New Capabilities

- `headless-cli-contract`: Deterministic, local-only commands, option handling,
  output locations, exit codes, and report envelopes.
- `aasx-package-inventory`: Read-only inventory and structural evidence for
  AASX packages and their contained AAS, Submodels, elements, and ConceptDescriptions.
- `template-policy-validation`: Versioned, profile-driven validation of
  template semantics, identifiers, semantic IDs, cardinality, and ConceptDescriptions.
- `package-explorer-compatible-assessment`: Headless assessment findings
  aligned with a pinned Eclipse AASX Package Explorer compatibility profile.
- `asciidoc-documentation-export`: Direct deterministic AsciiDoc output per
  AAS/Submodel, with source traceability and no graphical export step.
- `semantic-template-diff`: Stable, policy-aware semantic diff between two
  AASX packages.
- `release-evidence-gate`: Directory-level aggregation, provenance manifest,
  release decision, and CI-safe exit behavior.
- `compatibility-verification`: Fixtures, golden outputs, and an upstream
  provenance protocol to control Package Explorer compatibility drift.

### Modified Capabilities

None. This is a new repository.

## Impact

Initial work creates a .NET 8 solution, CLI, report and profile contracts,
fixtures, tests, and operations documentation. It may reuse or adapt
platform-neutral Package Explorer source components, but must isolate licensing,
upstream revision, and any Windows-specific dependency. The tool consumes local
AASX produced by existing generators; it does not modify their source repositories.
