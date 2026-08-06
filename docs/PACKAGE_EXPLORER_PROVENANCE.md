# Package Explorer provenance register

## Baseline

| Field | Value |
| --- | --- |
| Upstream | `https://github.com/eclipse-aaspe/package-explorer` |
| Revision | `3521670502357c86849c6154a41d58c9a4e22916` |
| Observed | 2026-08-06 |
| Licence | Apache License 2.0; see upstream `LICENSE.md` and `NOTICE.md` |
| Scope | assessment and AsciiDoc-export behaviour reference |

The revision includes the local Linux Blazor-port work. It is not considered
an official upstream baseline until its pull request is merged; the official
baseline reference remains `main` at
`87120be6012545ae44d1ba9ab45123471902d00f` as recorded in
`COMPATIBILITY_BASELINE.md`.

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
