## Context

Template repositories already generate review AASX packages and have their own
fast validators. The remaining reviewer-facing steps are dispersed across
Package Explorer assessment, documentation export, manual interpretation, and
release notes. The Package Explorer web UI has already run on Linux, but the
product need is automation rather than a UI. Its direct export plugin currently
brings Windows/WPF dependencies into a small otherwise headless runner.

The new tool must be usable on a clean Linux CI worker, must preserve AASX
contents, and must distinguish standards I/O evidence from Package
Explorer-compatibility evidence. It consumes packages produced elsewhere; it is
not a template authoring system.

## Goals / Non-Goals

**Goals:**

- Provide one local CLI with stable commands, outputs, exit codes, and JSON
  report contracts.
- Make Package Explorer-derived assessment and AsciiDoc export executable
  without a GUI, Wine, WPF, or desktop session.
- Express template rules in named, versioned profiles and retain every input,
  profile, tool, and compatibility reference in evidence.
- Make regressions observable through minimal fixtures and golden comparison.
- Allow a CI release gate to aggregate all package results deterministically.

**Non-Goals:**

- Port or maintain a desktop Package Explorer.
- Edit an AASX package, fill missing metadata, or generate a domain template.
- Make a universal normative-conformance claim for all AAS standards.
- Publish artifacts, manage credentials, sign packages, or invoke network APIs.

## Decisions

### 1. A platform-neutral .NET 8 core with a thin CLI

The implementation SHALL be a `net8.0` solution split into a dependency-light
core, compatibility adapters, renderer/diff modules, and a CLI host. The CLI
must never reference Windows Desktop SDKs. Project files must make target
framework and runtime dependencies inspectable in CI.

**Why:** the existing Package Explorer exporter is functionally close to the
needed core but currently carries WPF through its project graph. Isolation
prevents desktop concerns from becoming an operational dependency.

**Alternative considered:** use the existing Python toolchain only. Rejected
because Package Explorer assessment/export semantics would remain duplicated or
manual, rather than traceably reused and differentially tested.

### 2. Package Explorer behavior is a pinned compatibility profile

Package Explorer-derived rules and rendering conventions SHALL be represented
by an adapter version plus an upstream repository URL, commit/ref, license
notice, and golden corpus version. A report must name the selected
compatibility profile. The tool will not imply that its result is an official
Package Explorer execution.

**Why:** upstream behavior changes independently. Explicit provenance makes
compatibility claims reviewable and re-baselining deliberate.

**Alternative considered:** call a desktop executable or Wine in CI. Rejected
because it is non-native, fragile, and violates the headless product boundary.

### 3. Read-only package model and evidence-first processing

Input AASX is opened read-only. The inventory stage creates an immutable,
canonical internal snapshot keyed by package digest, AAS identity, submodel
identity, and stable element path. Every following command consumes that
snapshot. No command rewrites ZIP entries, generated identifiers, or metadata.

**Why:** reviewers need evidence about the submitted artifact, not a repaired
derivative.

### 4. Profiles own policy; findings own stable codes

Template policy is stored in versioned JSON or YAML profiles. A profile defines
identifier/semantic-ID policy, expected kind, required metadata, cardinality
rules, ConceptDescription conditions, severity mapping, and optional
organization-specific extensions. Findings use stable codes, severity,
location, evidence, and remediation text independent of terminal formatting.

**Why:** one tool needs to serve multiple IDTA/WG releases without code forks.

### 5. Report envelope is the primary integration contract

Every analysis command writes JSON on request and emits a concise terminal
summary. JSON follows a versioned envelope with input SHA-256, tool version,
profile/version, compatibility reference, timestamps in UTC, execution status,
findings, and output file digests. SARIF is an optional adapter only after the
core envelope is stable.

**Why:** raw console logs are insufficient for CI, audit, and later report
aggregation.

### 6. Direct, deterministic AsciiDoc renderer

The renderer consumes the canonical package snapshot and emits one document per
selected AAS/Submodel. Ordering is explicitly defined (AAS, submodel, element
path, stable identifier), all generated anchors are deterministic, and source
metadata includes input/package/profile/tool digests. It must never need a
display context or interactive exporter options.

**Why:** documentation is a release artifact. Reproducible structure matters
more than pixel-identical GUI export internals.

### 7. Two-layer verification

Tests are split into (a) local correctness fixtures, (b) differential fixtures
whose expected assessment/AsciiDoc output was captured from a pinned Package
Explorer source revision. Divergence requires an explicit approved baseline
update with a human-readable explanation.

**Why:** a self-consistent reimplementation is not enough to establish
reviewer-oriented compatibility.

## Risks / Trade-offs

- **Package Explorer internals cannot be cleanly separated from Windows types**
  → Build a narrow adapter and port only the required algorithms; retain
  differential fixtures rather than forcing the desktop project to compile.
- **Licensing or provenance uncertainty for reused code** → Record source,
  revision, license, notices, and transformation in a dedicated compatibility
  document before copying code.
- **AASX libraries interpret edge cases differently** → Maintain edge-case
  fixtures and distinguish parser failure from profile failure in reports.
- **Golden output becomes brittle** → Canonicalize only explicitly volatile
  fields; never hide semantic/documentation changes.
- **Profiles drift from the domain repository** → Pin profile digests in every
  release manifest and update through a reviewed change.
- **Large packages consume excessive memory** → Stream ZIP entries where the
  selected parser permits, put bounded-resource behavior under a later
  performance change, and fail with a coded diagnostic rather than OOM.

## Migration Plan

1. Establish source tree, licensing/provenance inventory, fixture policy, and
   the read-only CLI skeleton.
2. Implement package inventory plus report envelope against minimal fixtures.
3. Add profile-driven validation, then Package Explorer-compatible assessment.
4. Add native AsciiDoc export and differential baseline tests.
5. Add semantic diff and directory release gate.
6. Run the tool alongside the existing generator/validator workflow before it
   becomes a required gate.

No existing repository is migrated automatically. Rollback is operationally
simple: retain the existing generator and validation route, stop invoking the
new CLI, and preserve its evidence as non-authoritative diagnostics.

## Open Questions

- Which maintained .NET AASX reader has the smallest cross-platform dependency
  footprint while preserving the Package Explorer-relevant model behavior?
- Which Package Explorer source files can be reused under their license, and
  which behavior should be reimplemented from documented observations?
- What is the first formal profile: generic SMT baseline, IDTA 02033 v1, or
  both with a shared base?
- Is SARIF required in the first release or only the canonical JSON envelope?
- What exact differences, if any, are acceptable between direct native AsciiDoc
  and the pinned Package Explorer exporter output?
