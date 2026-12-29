## ADDED Requirements

### Requirement: Discover one JSON environment from internal AASX relationships

The native reader SHALL resolve the package origin and its internal AAS
specification relationship to a single JSON environment without fetching
external resources, modifying the package or extracting members to disk.

#### Scenario: An alternate part name and unrelated JSON coexist

- **WHEN** one valid relationship chain names a JSON environment and the package also includes supplementary JSON
- **THEN** the inventory contains the shell and submodel identifiers of the related environment and records the original package digest

#### Scenario: The target cannot be selected safely

- **WHEN** a relationship chain is malformed, ambiguous, external, points outside the package or names a missing part
- **THEN** the reader returns a deterministic structural diagnostic before policy evaluation and performs no external lookup

#### Scenario: A legacy fixture has no relationship chain

- **WHEN** the package contains one of the previously supported unambiguous JSON layouts without a relationship chain
- **THEN** its existing inventory, findings and exit status remain stable
