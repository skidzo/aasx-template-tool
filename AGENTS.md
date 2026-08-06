# Repository Agent Instructions

## Scope

This repository develops a headless, Linux-native engineering toolchain for
AASX Submodel Templates. Do not add a graphical user interface, WPF, WinForms,
Wine, or a desktop-session dependency unless an approved OpenSpec change
explicitly requires it.

## Specification-first development

- Read `openspec/project.md` and the active change before implementing.
- Do not implement a proposed change until the user explicitly approves it.
- Keep behavior specifications in `openspec/specs/`; change-local requirements
  belong under `openspec/changes/<change>/specs/` until the change is archived.
- Any acceptance claim needs executable evidence or a checked-in fixture.

## Compatibility

- Preserve AASX package fidelity. Do not repair packages by editing ZIP members
  after generation.
- Treat Eclipse AASX Package Explorer assessment and AsciiDoc output semantics
  as compatibility targets; record the upstream source revision used for
  comparison.
- Keep the CLI deterministic, non-interactive by default, and suitable for CI.

## Security and data handling

- Process only explicitly supplied local paths.
- Never upload AASX packages, credentials, or test data from this tool.
- Do not silently overwrite outputs; require an explicit overwrite option.
