## ADDED Requirements

### Requirement: Advisory evidence for all IDTA 02033 review packages
The system SHALL inventory every explicitly selected IDTA 02033 review-template AASX package read-only, produce one report per input with SHA-256 provenance, and aggregate the results without modifying inputs.

#### Scenario: Six review packages are checked
- **WHEN** the integration is invoked with the six review-template packages
- **THEN** the evidence manifest identifies all six paths, digests, native verdicts and report paths

### Requirement: Major-only Semantic-ID integration policy
The integration SHALL apply an IDTA 02033 profile that accepts configured Semantic IDs ending in `/1` and reports a configured Semantic-ID minor version such as `/1/0` separately from artifact identifiers.

#### Scenario: Semantic ID versus identifier version is distinguished
- **WHEN** a package uses a `/1` Semantic ID and a `/1/0` artifact identifier
- **THEN** the advisory report accepts the Semantic ID and records the input provenance

### Requirement: Layered compatibility evidence
The integration SHALL keep native, BaSyx, Package Explorer and FA³ST evidence distinct and SHALL not label a package Package-Explorer-compatible unless a recorded Package Explorer result is present.

#### Scenario: BaSyx comparison is skipped
- **WHEN** the BaSyx harness is unavailable
- **THEN** the manifest records `skipped` and leaves the Package Explorer verdict unresolved
