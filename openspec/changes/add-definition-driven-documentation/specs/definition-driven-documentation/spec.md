## ADDED Requirements

### Requirement: Explicit JSON definition import
The system SHALL import only a declared supported JSON definition format and
SHALL record the format identifier/version, local path, and SHA-256 digest in
the documentation model and generated document provenance.

#### Scenario: Supported definition is imported
- **WHEN** `export-adoc` receives a JSON definition accepted by the selected adapter
- **THEN** the generated submodel document records the definition provenance and renders the adapter-defined documentation facts deterministically

### Requirement: Unsupported definition isolation
The system SHALL emit a stable input diagnostic for an unsupported or malformed
JSON definition and SHALL not infer semantic facts from unknown fields.

#### Scenario: Unknown definition version is refused
- **WHEN** a JSON definition declares or has a shape not supported by the selected adapter
- **THEN** export fails before writing a document and identifies the definition path and adapter in its report
