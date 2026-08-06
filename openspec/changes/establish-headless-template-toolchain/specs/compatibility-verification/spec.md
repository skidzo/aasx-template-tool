## ADDED Requirements

### Requirement: Versioned compatibility corpus
The system SHALL maintain a versioned corpus of minimal legal fixtures,
negative fixtures, expected inventory/assessment reports, and expected AsciiDoc
outputs. Each reference fixture SHALL name the Package Explorer source revision
and capture procedure.

#### Scenario: New fixture has provenance
- **WHEN** a reference fixture is added to the corpus
- **THEN** its metadata names the input digest, Package Explorer revision, exporter/assessment options, capture date, and license/provenance information

### Requirement: Explicit normalization policy
The system SHALL document every normalization used for differential comparison
and SHALL limit normalization to proven volatile data such as generated
timestamps or platform path separators.

#### Scenario: Semantic text is not normalized away
- **WHEN** an element label, Semantic ID, qualifier, or documentation section changes
- **THEN** differential comparison exposes the change rather than treating it as volatile data

### Requirement: Offline repeatability
The complete verification suite SHALL run against checked-in fixtures without
downloading Package Explorer binaries, contacting remote services, or requiring
a graphical session.

#### Scenario: Clean offline Linux verification
- **WHEN** the verification suite runs on a clean Linux environment with restored project dependencies and checked-in fixtures
- **THEN** it completes without network access, a GUI, Wine, or a Windows runtime
