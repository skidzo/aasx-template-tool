## ADDED Requirements

### Requirement: Pinned compatibility reference
The system SHALL associate each Package-Explorer-compatible assessment profile
with a documented upstream source URL, revision, license/provenance statement,
and golden corpus version.

#### Scenario: Assessment report names its reference
- **WHEN** `assess` produces a report
- **THEN** the report identifies the compatibility profile and pinned upstream reference used for its rules

### Requirement: Headless assessment findings
The system SHALL emit structured assessment findings for the configured
Submodel Template assessment rules without a UI or interactive dialog.

#### Scenario: Assessment detects required review metadata failure
- **WHEN** a package violates a configured Package Explorer-compatible template assessment rule
- **THEN** `assess` emits an error finding with stable code, location, evidence, and remediation

### Requirement: Compatibility divergence control
The system SHALL test configured differential fixtures against recorded Package
Explorer reference findings and SHALL fail compatibility verification when
semantic findings differ outside documented normalizations.

#### Scenario: Unexpected assessment drift is visible
- **WHEN** a native assessment result differs from its pinned golden reference
- **THEN** the compatibility test fails and reports the affected fixture and normalized difference
