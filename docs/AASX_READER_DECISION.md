# AASX reader and model decision

## Decision

The initial inventory reader uses the .NET 8 BCL (`System.IO.Compression`) to
open an AASX package read-only as a ZIP/OPC container. It has no third-party
runtime dependency and performs no write, extraction, network, GUI, WPF, or
WinForms operation.

The initial reader is deliberately limited to package-structure discovery and
input provenance. A fully typed AAS V3 environment is added only with a
separately pinned, release-grade model dependency and fixtures that prove the
required Package Explorer compatibility behaviour.

## Evaluation record

| Candidate | Licence and target | Linux dependency graph | Decision |
| --- | --- | --- | --- |
| .NET 8 `System.IO.Compression` | .NET platform library, `net8.0` | no GUI or Windows Desktop dependency | selected for read-only container inventory |
| Package Explorer `AasxCsharpLibrary` at `3521670502357c86849c6154a41d58c9a4e22916` | Apache-2.0, `net8.0` | references AAS Core, JSON/schema packages, and `System.IO.Packaging`; also contains broad legacy compatibility code | assessment reference, not a production dependency in this slice |
| `AasCore.Aas3.Package` 1.0.0-pre7 | prerelease package, `netstandard2.0`/`2.1`/`net5.0` | depends on `System.IO.Packaging` | not selected: prerelease and no pinned typed-model compatibility corpus yet |

## Consequences

`validate`, typed inventory, assessment, and rendering must not imply that
ZIP-level discovery is model validation. Typed AAS parsing is introduced only
after its dependency version, licence notice, Package Explorer comparison
corpus, and Linux runtime graph have been recorded in this document.

The Package Explorer remains an interoperability oracle, not a redistributed
or linked implementation. No Package Explorer source code is copied by this
change.
