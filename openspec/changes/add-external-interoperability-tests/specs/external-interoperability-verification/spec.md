## ADDED Requirements

### Requirement: Optional BaSyx comparison evidence
The system SHALL provide a local optional check that compares the input digest
and normalized AAS/Submodel identities from the native inventory with BaSyx
Python SDK output and records the BaSyx revision, command and result state.

#### Scenario: Matching BaSyx inventory passes
- **WHEN** BaSyx is available locally and reports the same normalized identities
- **THEN** the harness emits `passed` evidence with the fixture digest and revision

#### Scenario: BaSyx is unavailable
- **WHEN** the configured BaSyx runtime cannot be imported
- **THEN** the harness emits `skipped` evidence and does not claim compatibility success

### Requirement: Optional read-only FA³ST smoke contract
The system SHALL provide a local optional check for an explicitly configured
FA³ST Service HTTP endpoint and SHALL make only read operations.

#### Scenario: Endpoint is absent
- **WHEN** no FA³ST endpoint is configured or reachable
- **THEN** the harness emits `skipped` evidence with the reason
