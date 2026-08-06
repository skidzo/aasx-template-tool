## ADDED Requirements

### Requirement: Read-only AASX inventory
The system SHALL read a supplied AASX package without modifying it and SHALL
inventory package parts, Asset Administration Shells, Submodels, Submodel
Elements, references, qualifiers, and ConceptDescriptions that are available to
the selected reader.

#### Scenario: Valid review package is inventoried
- **WHEN** a structurally readable review-template AASX is analyzed
- **THEN** the report identifies every contained AAS and Submodel with stable paths and input SHA-256

### Requirement: Structural failure isolation
The system SHALL report unreadable ZIP, missing environment, malformed model,
and unsupported-package conditions with distinct stable diagnostic codes and
SHALL not continue into policy assessment when canonical inventory is absent.

#### Scenario: Corrupt package fails before assessment
- **WHEN** the input file is not a readable AASX ZIP package
- **THEN** the command emits an input-structure finding and does not emit template-policy findings derived from nonexistent model data

### Requirement: Canonical element locations
The system SHALL assign a deterministic location to each inventoried object
using package, AAS, Submodel, and nested element identity/path so that a finding
can be traced to one source object independent of presentation format.

#### Scenario: Nested collection property is reported precisely
- **WHEN** a policy violation occurs on a property inside nested collections
- **THEN** its report location includes the containing AAS, Submodel, and complete stable element path
