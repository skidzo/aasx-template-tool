## ADDED Requirements

### Requirement: Direct per-submodel AsciiDoc export
The system SHALL generate an AsciiDoc document directly from a selected AASX
AAS/Submodel without a GUI and SHALL support one output document per submodel.

#### Scenario: Six-template directory yields six documents
- **WHEN** each of six selected review-template submodels is exported
- **THEN** the tool creates six distinct AsciiDoc outputs whose source metadata identifies the respective package and submodel

### Requirement: Deterministic documentation structure
The system SHALL define and preserve a stable ordering for shells, submodels,
elements, qualifiers, and ConceptDescriptions. It SHALL generate deterministic
section identifiers and SHALL not include volatile timestamps in content unless
explicitly requested as provenance metadata.

#### Scenario: Repeated export is stable
- **WHEN** `export-adoc` runs twice with identical input, profile, tool version, and options
- **THEN** the two document contents are byte-identical except for explicitly configured volatile provenance fields

### Requirement: Complete traceability
The exported document SHALL state the input filename, input SHA-256, selected
profile/version, compatibility profile, AAS identity, Submodel identity, and
tool version.

#### Scenario: Reviewer traces documentation to source
- **WHEN** a reviewer opens an exported AsciiDoc file
- **THEN** the header provides enough metadata to identify the exact AASX input and processing profile

### Requirement: Export compatibility verification
The system SHALL compare renderer output to the pinned Package Explorer export
goldens using documented normalizations only, and SHALL not silently accept a
structural documentation divergence.

#### Scenario: Unexpected section omission fails golden test
- **WHEN** an updated renderer omits a section present in the pinned reference output
- **THEN** the golden test fails with the missing section identified
