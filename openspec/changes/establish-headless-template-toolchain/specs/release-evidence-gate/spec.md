## ADDED Requirements

### Requirement: Directory-level release evaluation
The system SHALL evaluate an explicitly supplied directory of AASX packages,
run configured inventory, validation, assessment, and optional documentation
checks for every discovered input, and produce one aggregate release report.

#### Scenario: One invalid package blocks release
- **WHEN** one package in a release directory has an error-severity validation or assessment finding
- **THEN** `release-check` marks the aggregate decision as failed and identifies that package

### Requirement: Provenance manifest
The aggregate report SHALL include tool version, operating system/runtime,
input paths and SHA-256 digests, profile and compatibility-reference digests,
command options, individual report digests, and final decision.

#### Scenario: Release evidence is reproducible
- **WHEN** a maintainer retains a release manifest and its referenced inputs
- **THEN** another Linux host can identify the exact profile, package set, and tool version needed to reproduce the verdict

### Requirement: Fail-closed decision policy
The release decision SHALL fail closed for unreadable inputs, missing required
evidence, invalid profile, error-severity findings, or undocumented
compatibility-baseline divergence.

#### Scenario: Missing required documentation blocks release
- **WHEN** a profile requires a per-submodel AsciiDoc artifact and one expected output is absent
- **THEN** the release decision is failed with a missing-evidence finding
