## 1. Contracts and schemas

- [ ] 1.1 Define the versioned JSON schema and Core contracts for documentation-definition provenance, content manifests, blocks, selectors, placements, and block digests.
- [ ] 1.2 Add a content-manifest validator with stable diagnostics for duplicate IDs, missing source/licence, unknown placement, unmatched required selector, and prohibited AsciiDoc directives.
- [ ] 1.3 Add compact public positive and negative fixture manifests with digests and licences recorded under the fixture policy.

## 2. Definition import

- [ ] 2.1 Define the named definition-adapter interface and its supported-version declaration.
- [ ] 2.2 Implement the first repository JSON-definition adapter against a documented fixture and capture local-path/SHA-256 provenance.
- [ ] 2.3 Add unsupported-version and malformed-definition tests proving that no document is written after an input diagnostic.

## 3. Profile and composed rendering

- [ ] 3.1 Extend the documentation profile contract with explicit manifest paths, block IDs, required selectors, and named placements.
- [ ] 3.2 Extend the AsciiDoc document model and renderer with deterministic sections for introduction, applicable standards, use cases, and further reading.
- [ ] 3.3 Render AASX facts, definition facts, manifest provenance, and selected blocks without source replacement; add stable source labels.
- [ ] 3.4 Add deterministic ordering and byte-stability tests for manifests with reordered blocks and for repeated per-submodel exports.

## 4. CLI, evidence, and operations

- [ ] 4.1 Add explicit local CLI options for definition and content-manifest inputs, with path confinement and protected output handling.
- [ ] 4.2 Include definition/manifest/block digests and selected block IDs in JSON reports and generated-document provenance.
- [ ] 4.3 Document authoring, licence/provenance requirements, safe AsciiDoc fragment rules, and migration from manual copy-and-paste.
- [ ] 4.4 Run the composed exporter against a public IDTA 02033 definition and approved `.adoc` material; record reviewed intentional differences before enabling a required release gate.
