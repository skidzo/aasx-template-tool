# AASX Template Tool

## Purpose

`aasx-template-tool` is a Linux-native, headless engineering toolchain for
authors and reviewers of AAS Submodel Templates. It consumes AASX review
packages produced by a domain-specific generator and produces reproducible
validation evidence, Package-Explorer-compatible assessment findings, direct
AsciiDoc documentation, semantic diffs, and release decisions.

The project exists to remove the manual Windows/Wine desktop dependency from
the template-development and documentation loop while preserving compatibility
with the Eclipse AASX Package Explorer's relevant behavior.

## Users

- **Template author:** changes a template definition and needs fast, precise
  feedback before requesting a review.
- **Release maintainer:** needs one deterministic command to establish whether
  a directory of review packages is ready for publication.
- **IDTA/WG reviewer:** needs human-readable documentation and traceable,
  machine-readable evidence for each submitted template.
- **Tool integrator:** runs the CLI in CI or calls its stable JSON contracts.

## Product principles

1. **Headless first:** no GUI, display server, Wine, WPF, WinForms, or manual
   click path may be required for normal operation.
2. **Package fidelity:** inputs are read as AASX packages; outputs document and
   assess their actual contents. The tool never patches ZIP internals as a
   workaround.
3. **Consumer-oriented evidence:** BaSyx-style standards I/O, Package Explorer
   compatibility, and target-runtime checks are distinct evidence surfaces.
4. **Determinism:** equivalent inputs, policy, tool version, and compatibility
   profile produce equivalent findings and documentation on Linux hosts.
5. **Explicit policy:** identifier versions, semantic IDs, cardinality,
   ConceptDescription completeness, and release rules are versioned policy,
   not hidden heuristics.
6. **Safe automation:** commands are local-only, non-interactive by default,
   and do not overwrite artifacts unless explicitly asked.

## System boundary

### In scope

- AASX reading, inventory, structural validation, and evidence reporting.
- Review-template assessment aligned with the relevant Eclipse AASX Package
  Explorer behavior.
- Native AsciiDoc export for each AAS/Submodel in a package.
- JSON/SARIF-style machine-readable findings and stable CLI exit semantics.
- Semantic/template diffs between two packages.
- Directory-level release checking and provenance manifests.
- Compatibility fixtures and differential tests against a recorded Package
  Explorer reference result.

### Out of scope

- Graphical AAS authoring or an explorer UI.
- Replacing a domain generator, the BaSyx SDK, FA³ST, or the full Package
  Explorer application.
- Network upload, registry publication, signing, or credential handling.
- Repairing invalid input packages or changing their semantic content.
- Claiming conformance to an external standard without an explicitly configured
  and evidenced profile.

## Proposed technical direction

Use .NET 8 and a platform-neutral core extracted or adapted from the Eclipse
AASX Package Explorer source where that is legally and technically appropriate.
Keep Package Explorer-derived compatibility code behind a small adapter layer.
The CLI, report schema, policy reader, documentation renderer, and diff engine
must not depend on Windows-only assemblies.

Initial package parsing and AAS model access shall reuse maintained AASX/.NET
libraries where practical. Dependency choice remains an explicit design decision
until the first implementation change is approved.

## External compatibility references

- AASX package and AAS metamodel behavior as exercised by maintained readers.
- Eclipse AASX Package Explorer assessment and SMT/AsciiDoc export output,
  pinned by upstream source revision and golden fixtures.
- Repository-specific IDTA/WG template policy, supplied as a versioned profile.

## Quality gates

- Unit tests cover policy, report, renderer, and diff behavior.
- Fixture tests cover valid, invalid, and edge-case AASX packages.
- Golden tests compare native AsciiDoc and assessment output to a pinned
  reference corpus, with intentional deviations documented.
- A clean Linux container/VM executes the CLI without a graphical session.
- Every release report names tool version, profile version, input digests,
  compatibility profile, and outcome.

## Repository layout target

```text
src/                 .NET solution and CLI implementation
tests/               unit, integration, fixture, and golden tests
fixtures/            minimal legal AASX fixtures and expected evidence
profiles/            versioned template/release policy profiles
docs/                architecture, CLI, compatibility, and operations guides
openspec/            project context, active changes, and stable specs
```
