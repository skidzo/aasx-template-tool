## Why

The current toolchain starts from a finished AASX, while template engineers
also need an auditable route from the JSON definition to documentation. Domain
context such as standards, use-cases, and approved explanatory text must be
maintained as structured, reviewable content rather than copied manually into
each `.adoc` file.

## What Changes

- Add a definition-import contract that reads a supported JSON template definition
  without treating it as a replacement for the generated AASX evidence.
- Add a versioned documentation-content manifest for reusable, named blocks such
  as domain standards, use-case references, scope notes, and editorial text.
- Add deterministic placement of selected blocks in one document per submodel,
  with source, licence, and digest provenance in every generated document.
- Add validation that rejects missing, ambiguous, unlicensed, or incompatible
  content blocks before export.
- Extend AsciiDoc export requirements to render definition-derived facts and
  approved content blocks together while preserving AASX-derived traceability.

## Capabilities

### New Capabilities

- `definition-driven-documentation`: imports supported JSON template definitions
  into a canonical documentation model with source provenance.
- `controlled-documentation-content`: selects, validates, versions, and renders
  reusable domain text blocks and references.

### Modified Capabilities

None. The existing export change remains the prerequisite; this change adds its composed-documentation layer as a separate capability.

## Impact

Affected areas are the Core canonical model, Renderer, CLI export options,
documentation profiles/manifests, schemas, fixtures, and the existing AsciiDoc
export specification. The change adds no GUI, network operation, or automatic
modification of source AASX or definition files.
