# AASX Template Tool

[![CI](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml)

Linux-native, reproducible engineering toolchain for Asset Administration Shell
(AAS) submodel templates.

## Current migration status

The C# CLI is a temporary behavioural reference while the approved Python 3.11+
core reaches fixture parity. The Python parity CLI now provides only
python -m aasx_template_tool validate; it is verified against the owned fixture
corpus but is not yet the documented default or cutover runtime.


The first public implementation slice is intentionally small and useful for
evidence collection:

- `validate <package.aasx>` reads the package strictly read-only, inventories
  ZIP parts, AAS, Submodels, nested elements and ConceptDescriptions, and
  records the input SHA-256.
- `--profile <profile.json>` enables the versioned Semantic-ID policy. The
  bundled generic profile accepts major-only Semantic IDs such as `…/1` and
  rejects a Semantic-ID minor version such as `…/1/0`.
- `--report <report.json>` writes the versioned JSON report; existing reports
  are protected unless `--overwrite` is present.
- `--verbose` prints a deterministic count summary to stderr without changing
  the machine-readable JSON output.

`assess`, `export-adoc`, `diff`, and `release-check` are reserved, parsed
commands. Their functional implementations are tracked in the active OpenSpec
changes and are not yet release features.

## Quick start

```bash
dotnet test AasxTemplateTool.sln --configuration Release
dotnet run --project src/AasxTemplateTool.Cli -- validate template.aasx \
  --profile profiles/generic-smt-1.0.json --report report.json
```

The tool is headless, local-path-only, and does not require Wine, WPF, or a
graphical desktop session. It never modifies input AASX packages.

## Product boundary

The tool complements, rather than replaces:

- a template-specific generator, which remains the source of an AASX input;
- BaSyx, for standards-oriented AASX I/O checks; and
- the Eclipse AASX Package Explorer, whose assessment/export behaviour is a
  separately pinned compatibility reference.

It does not provide an AAS editor, generic AAS runtime, network integration,
or automatic repair of definitions or packages.

## IDTA 02033 advisory evidence

The first reference domain pack is in `domains/idta02033-1.0/`. Its runner
checks the six explicitly named IDTA review packages without modifying them,
writes reports only to an explicit external evidence directory, and keeps
native, BaSyx, Package Explorer, and FA³ST states separate. See
[`scripts/idta02033/README.md`](scripts/idta02033/README.md).

## Planning and contribution

OpenSpec changes describe the planned implementation and acceptance criteria:

- [`establish-headless-template-toolchain`](openspec/changes/establish-headless-template-toolchain/)
- [`add-definition-driven-documentation`](openspec/changes/add-definition-driven-documentation/)

Reusable standards, use-case and editorial text will be supplied through a
versioned, local content manifest. See the fixture and provenance rules in
[`docs/`](docs/).

## Licence

Licensed under the [Apache License 2.0](LICENSE). Package Explorer is a
compatibility reference only; this repository contains no copied Package
Explorer source or binaries.
