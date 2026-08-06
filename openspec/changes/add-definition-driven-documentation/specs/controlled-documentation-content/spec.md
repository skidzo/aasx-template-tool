## ADDED Requirements

### Requirement: Versioned documentation content manifest
The system SHALL load reusable domain content only from a local, versioned JSON
manifest whose blocks have unique identifiers, body digests, source references,
licence information, selectors, and named placements.

#### Scenario: Standards block is selected
- **WHEN** a selected profile requests a standards block matching a submodel
- **THEN** the document renders that block at `applicable-standards` and records the manifest and block provenance

### Requirement: Safe and unambiguous content selection
The system SHALL reject duplicate block identifiers, missing required blocks,
unmatched required selectors, unknown placements, missing source or licence
information, and prohibited AsciiDoc directives before output is written.

#### Scenario: External include is refused
- **WHEN** a block body contains an `include::` directive
- **THEN** export emits a content-manifest diagnostic and preserves all existing output files

### Requirement: Deterministic content reuse
The system SHALL render each selected content block at most once per selected
submodel document in a stable placement and identifier order.

#### Scenario: Equivalent manifests render identically
- **WHEN** two manifests contain the same blocks in different JSON array order
- **THEN** the generated document content is byte-identical
