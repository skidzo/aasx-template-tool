## ADDED Requirements

### Requirement: Policy-aware semantic diff
The system SHALL compare two supplied AASX packages using canonical locations
and selected policy, and SHALL classify additions, removals, moves, metadata
changes, datatype/unit changes, cardinality changes, ConceptDescription
changes, identifier changes, and Semantic ID changes.

#### Scenario: Semantic ID major-version change is classified
- **WHEN** the same canonical element has a changed major-version Semantic ID between inputs
- **THEN** `diff` emits a semantic-ID breaking-change classification for that element

### Requirement: No false change from package ordering
The system SHALL compare model content rather than ZIP member order or
non-semantic serialization ordering.

#### Scenario: Equivalent package serialization is unchanged
- **WHEN** two packages have equivalent modeled content but different ZIP entry order
- **THEN** `diff` reports no semantic change solely due to the archive order

### Requirement: Machine-readable change classification
The diff report SHALL expose each change's before/after evidence, canonical
location, severity/category, and profile-based compatibility impact.

#### Scenario: Release gate consumes breaking diff
- **WHEN** a diff contains a profile-classified breaking change
- **THEN** its JSON report exposes a deterministic breaking-change count usable by `release-check`
