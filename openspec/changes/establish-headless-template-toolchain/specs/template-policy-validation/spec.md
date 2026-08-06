## ADDED Requirements

### Requirement: Explicit versioned profile selection
The system SHALL require or deterministically select a named, versioned profile
for template-policy validation and SHALL record its identifier, version, and
content digest in every validation report.

#### Scenario: Selected IDTA profile is recorded
- **WHEN** `validate` runs with an IDTA profile argument
- **THEN** the report contains that profile's identifier, version, and SHA-256 digest

### Requirement: Review-template semantic validation
The system SHALL validate profile-defined template kind, asset kind, identifier
patterns, Semantic IDs, administration metadata, display names, cardinality
qualifiers, datatypes, units, and ConceptDescription requirements.

#### Scenario: Missing ConceptDescription is found
- **WHEN** a profile requires a ConceptDescription for an element Semantic ID and the package does not contain it
- **THEN** validation emits a coded error finding at the affected element reference

### Requirement: Major-only semantic-ID policy support
The system SHALL permit a profile to distinguish immutable major-only Semantic
ID versions from independently versioned artifact identifiers, including a
policy that allows `/1` Semantic IDs while allowing `/1/0` identifiers.

#### Scenario: Semantic ID omits minor version by profile
- **WHEN** the selected profile defines major-only Semantic IDs and a template element uses the configured `/1` semantic identifier
- **THEN** validation does not report a minor-version omission

### Requirement: Profile validation before execution
The system SHALL reject an invalid or internally contradictory policy profile
with a profile diagnostic before using it to judge an AASX package.

#### Scenario: Contradictory identifier policy is rejected
- **WHEN** a profile contains incompatible required and forbidden identifier patterns for the same target
- **THEN** the command exits with a profile-error diagnostic and no package verdict
