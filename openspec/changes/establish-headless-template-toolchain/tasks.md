## 1. Repository and provenance foundation

- [x] 1.1 Create the `net8.0` solution with separate Core, CLI, Compatibility, Renderer, Diff, and test projects; verify no project references Windows Desktop SDKs.
- [x] 1.2 Add deterministic build settings, supported-Linux policy, local-only execution policy, and CI commands without creating a GUI target.
- [x] 1.3 Select and document the AASX reader/model dependency after evaluating license, target-framework, Package Explorer behavior, and Linux dependency graph.
- [x] 1.4 Create the Package Explorer provenance register with upstream URL, pinned revision, license notice, extraction/adaptation inventory, and rebaseline procedure.
- [x] 1.5 Create fixture contribution rules covering minimal fixtures, negative fixtures, digests, origin, licensing, and prohibited sensitive or unpublished data.

## 2. Shared contracts and CLI foundation

- [x] 2.1 Define the versioned JSON report envelope, stable finding schema, severity model, location model, provenance fields, and JSON Schema validation tests.
- [x] 2.2 Define documented CLI exit codes for success, policy failure, invalid invocation, input failure, profile failure, output collision, compatibility divergence, and internal error.
- [x] 2.3 Implement CLI command parsing for `validate`, `assess`, `export-adoc`, `diff`, and `release-check`, including common `--profile`, `--report`, `--overwrite`, and verbosity options.
- [x] 2.4 Implement local-path confinement, no-network execution tests, and explicit output-collision refusal.
- [x] 2.5 Add terminal-summary rendering that derives solely from the JSON report model and test that it does not change machine-readable results.

## 3. Read-only AASX inventory

- [x] 3.1 Implement read-only package opening and SHA-256 input provenance capture.
- [ ] 3.2 Implement canonical inventory for package parts, AAS, AssetInformation, Submodels, nested SubmodelElements, qualifiers, references, and ConceptDescriptions.
- [ ] 3.3 Define stable canonical paths and identity fallback rules for elements without IDs; cover nested collections and duplicate short IDs with fixtures.
- [x] 3.4 Implement structural diagnostics for unreadable ZIP, missing AAS environment, malformed model, and unsupported packages.
- [x] 3.5 Add valid, corrupt, empty, and nested-element fixture tests that prove inventory never mutates inputs.

## 4. Profiles and template-policy validation

- [ ] 4.1 Define the versioned profile format, schema, inheritance/extension rules, severity mapping, and profile digest calculation.
- [ ] 4.2 Implement profile loading and contradiction checks before package analysis.
- [ ] 4.3 Implement checks for template and asset kind, administration metadata, display names, identifier patterns, and Semantic IDs.
- [ ] 4.4 Implement cardinality, datatype, unit, qualifier, reference, and ConceptDescription checks with precise canonical locations.
- [x] 4.5 Implement major-only Semantic-ID versus independently versioned identifier policy support.
- [ ] 4.6 Create a generic SMT baseline profile and a separately versioned IDTA 02033 profile from approved public/repository policy.
- [ ] 4.7 Add positive and negative profile fixtures, including missing ConceptDescriptions and semantic-ID minor-version cases.

## 5. Package Explorer-compatible assessment

- [ ] 5.1 Identify the minimum Package Explorer assessment/export source dependency cone and record platform-specific blockers.
- [ ] 5.2 Implement a platform-neutral compatibility adapter or documented clean-room equivalent without WPF, WinForms, Wine, or GUI state.
- [ ] 5.3 Map assessment results into stable tool finding codes, evidence, remediation, and profile-controlled severity.
- [ ] 5.4 Capture a pinned Package Explorer assessment corpus with exact upstream revision, options, input digests, and capture instructions.
- [ ] 5.5 Implement differential tests that fail on undocumented assessment divergence and report normalized differences.

## 6. Native AsciiDoc documentation export

- [ ] 6.1 Define the AsciiDoc document model, deterministic ordering, anchor rules, escaping policy, and source-provenance header.
- [ ] 6.2 Implement per-AAS/Submodel selection and one-document-per-submodel output handling.
- [ ] 6.3 Render AAS/Submodel metadata, element hierarchy, semantic IDs, qualifiers, values, references, and ConceptDescription details required by the compatibility profile.
- [ ] 6.4 Implement byte-stability tests for repeated exports and protected-output tests for overwrite behavior.
- [ ] 6.5 Capture a pinned Package Explorer AsciiDoc golden corpus and implement comparison with only documented volatile-field normalization.
- [ ] 6.6 Add an optional document-structure verifier that detects broken anchors, missing required sections, and unescaped content without requiring a PDF renderer.

## 7. Semantic diff

- [ ] 7.1 Define matching rules and ambiguity diagnostics for AAS, Submodels, elements, qualifiers, and ConceptDescriptions.
- [ ] 7.2 Implement content-based diff independent of ZIP entry order and serialization order.
- [ ] 7.3 Implement policy-aware classifications for additions, removals, moves, identifier changes, Semantic ID changes, datatype/unit/cardinality changes, and ConceptDescription changes.
- [ ] 7.4 Emit before/after evidence and profile-derived compatibility impact in JSON and terminal summaries.
- [ ] 7.5 Add fixtures for non-semantic archive reorder, minor metadata change, major Semantic-ID change, and removed required element.

## 8. Release evidence gate and CI integration

- [ ] 8.1 Implement deterministic AASX directory discovery, explicit include/exclude rules, and duplicate-input diagnostics.
- [ ] 8.2 Aggregate inventory, validation, assessment, documentation, and optional diff evidence into one release report and provenance manifest.
- [ ] 8.3 Implement fail-closed release decisions for unreadable input, missing evidence, invalid profile, errors, and compatibility divergence.
- [ ] 8.4 Add an explicit per-submodel documentation completeness check.
- [ ] 8.5 Provide CI examples for offline Linux execution and an artifact-retention layout that never overwrites prior evidence.
- [ ] 8.6 Run the new tool in advisory mode alongside an existing template repository's generator and validators; record and resolve intentional deviations before making it a required gate.

## 9. Quality, operations, and release readiness

- [ ] 9.1 Add unit, integration, golden, and end-to-end test suites with offline execution instructions.
- [ ] 9.2 Add dependency/license scanning and a test proving the production CLI has no Windows-only runtime dependency.
- [ ] 9.3 Document CLI reference, profile authoring, compatibility rebaseline, fixture capture, troubleshooting, security/data handling, and migration from manual export.
- [ ] 9.4 Publish a reproducibility checklist that records tool version, runtime, profile digest, compatibility reference, input digests, commands, reports, and output digests.
- [ ] 9.5 Review all specifications against the first implementation spike, split work into follow-up OpenSpec changes where needed, and obtain explicit approval before implementation begins.
