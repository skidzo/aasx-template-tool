# Package Explorer provenance register

## Official baseline

| Field | Value |
| --- | --- |
| Upstream | `https://github.com/eclipse-aaspe/package-explorer` |
| Revision | `87120be6012545ae44d1ba9ab45123471902d00f (main)` |
| Observed | 2026-08-06 |
| Licence | Apache License 2.0; see upstream `LICENSE.md` and `NOTICE.md` |
| Scope | assessment and AsciiDoc-export behaviour reference |

The local Linux Blazor-port branch is separate port evidence, not an oracle or
baseline. It cannot replace the upstream main revision above before a deliberate
rebaseline.

## Operational Linux fork

| Field | Value |
| --- | --- |
| Public fork | `https://github.com/skidzo/package-explorer` |
| Observed branch | `agent/linux-blazor-port` |
| Observed revision | `839507a6549707b5293db9e6ad2b5c67987bb408` |
| Observed | 2026-08-08 |
| Role | local Linux runtime and export-port evidence only |

The Skidzo fork provides the user-local Linux .NET runtime used to execute the
retained C# reference suite. It is not a source dependency, an export oracle,
or a replacement for the pinned upstream baseline.

## Extraction and adaptation inventory

This repository contains no copied or linked Package Explorer source, binary,
resource, project reference, or generated output. It only records observed
behaviour in fixtures and golden reports with their input digests and command
options. Any future clean-room implementation must name the relevant upstream
component and observed behaviour here.

## Rebaseline procedure

1. Record upstream URL, immutable revision, licence/notice files, tool version,
   operating system, command options, and input SHA-256 values.
2. Capture the smallest public, licensable corpus needed for the changed
   behaviour and save normalized JSON/AsciiDoc evidence outside production
   source directories.
3. Run differential tests, classify every difference as intended or defect,
   and update the compatibility profile and golden fixtures together.
4. Review the dependency graph for Windows Desktop, WPF, WinForms, GUI, or
   network requirements. A platform-specific dependency is never added to the
   production CLI merely to reproduce a reference result.
5. Commit the register, fixture manifest, test evidence, and rationale in one
   reviewable change.
