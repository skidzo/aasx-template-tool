## ADDED Requirements

### Requirement: Team-owned hybrid runtime

The production validator SHALL use Python as its cross-platform, team-maintainable core without Microsoft code-base dependency. Rust MAY implement a bounded local component only when an evidence-backed safety or performance case is recorded. Package Explorer SHALL remain an external compatibility oracle and
SHALL NOT determine the validator implementation language.

#### Scenario: Python validator executes locally

- **WHEN** a user validates a local AASX package through the production CLI
- **THEN** the validator runs on Linux without .NET, WPF, Wine, or a graphical
  session

### Requirement: Behavioural parity before cutover

The production-runtime change SHALL preserve the documented local CLI contract through a pinned parity corpus before the C# implementation is removed. Any Rust component SHALL preserve the same local contract through its versioned boundary.

#### Scenario: Parity fixture differs

- **WHEN** Python and the retained C# reference produce different evidence for
  a parity fixture
- **THEN** the difference is recorded and reviewed before cutover
