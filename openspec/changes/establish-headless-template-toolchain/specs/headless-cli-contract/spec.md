## ADDED Requirements

### Requirement: Linux-native non-interactive execution
The system SHALL execute all normal commands on Linux using `net8.0` without a
graphical display, Wine, WPF, WinForms, or network access.

#### Scenario: CI worker executes validation
- **WHEN** a Linux CI worker invokes `validate` with a readable local AASX path
- **THEN** the command completes without requiring `DISPLAY`, `WAYLAND_DISPLAY`, Wine, or network connectivity

### Requirement: Stable command and exit contract
The system SHALL provide `validate`, `assess`, `export-adoc`, `diff`, and
`release-check` commands, a machine-readable output option, and documented exit
codes that distinguish success, policy findings, invalid invocation, unreadable
input, internal failure, and output-collision refusal.

#### Scenario: Policy failure has a distinct exit status
- **WHEN** `validate` completes and the selected profile emits an error-severity finding
- **THEN** it writes the complete report and exits with the documented policy-failure code rather than an internal-error code

### Requirement: Local-path and overwrite safety
The system SHALL accept only explicitly provided local input paths and SHALL
refuse to replace an existing report or documentation output unless an explicit
`--overwrite` option is supplied.

#### Scenario: Existing export is protected
- **WHEN** `export-adoc` is asked to write to an existing output path without `--overwrite`
- **THEN** it preserves the existing file and exits with the documented output-collision status
