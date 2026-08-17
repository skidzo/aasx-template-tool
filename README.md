# AASX Template Tool

[![CI](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml)

A local, headless toolkit for reviewing and publishing Asset Administration
Shell (AAS) Submodel Templates. It turns one or more AASX packages into a
reviewable publication tree containing AsciiDoc pages, PlantUML source, rendered
SVG diagrams, and a SHA-256 evidence manifest.

The workflow is offline and does not require Docker, a browser, .NET, or Eclipse
AASX Package Explorer. Package Explorer remains an independent compatibility
oracle where a project requires its exact assessment or export behaviour.

## Why use it

- Process many Submodel Templates with one deterministic command.
- Keep source AASX packages read-only and protect existing outputs.
- Render collection-oriented UML close to the Package Explorer model: Submodel,
  collections, lists, entities, and operations become classes; leaf elements
  become typed attributes with cardinalities.
- Compose structural tables, ConceptDescriptions, approved editorial blocks,
  Annex A, and bibliography into one AsciiDoc page per Submodel Template.
- Retain input and output SHA-256 provenance in
  `publication-manifest.json`.
- Run directly on Linux with Python and a local PlantUML installation.

## Status

The Python 3.11+ CLI implements five usable workflows:

- `validate` creates deterministic structural and Semantic-ID evidence.
- `export-adoc` creates a standalone publication tree for one or more AASX
  Submodel Templates.
- `build-doc-aasx` creates a Package Explorer AsciiDoc documentation Submodel
  around one explicitly selected target SMT.
- `export-doc-adoc` independently renders that documentation Submodel to an
  ordered AsciiDoc page with a structural table and local UML artifact.
- `migrate-basyx` rebuilds a matching legacy XML AASX through BaSyx under an
  explicit versioned domain contract.

`assess`, `diff`, and `release-check` remain planned capabilities. The
retained C# code is a behavioural migration reference; it is not required for
the Python CLI.

## Install without containers

The base installation has no third-party runtime dependencies. The
`build-doc-aasx` workflow uses the optional pinned BaSyx standards reader and
writer. PlantUML is needed only for SVG rendering.

```bash
sudo apt install plantuml
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
# Add Package Explorer documentation AASX generation:
python -m pip install '.[aasx]'
```

No Docker image, daemon, network service, or remote rendering endpoint is used.

## Build a Package Explorer documentation AASX

```bash
aasx-template-tool build-doc-aasx /path/to/IDTA-02033-1_Machine.aasx --template /path/to/SampleAsciidocTemplate_With_Ascii_Doc.aasx --spec examples/idta02033-1-machine.package-explorer-document.json --output /path/to/IDTA-02033-1_Machine_documentation.aasx
```

The command copies only `Fixed_content` and referenced supplementary files from
the explicit template, constructs all document sections from the JSON spec,
then writes and reads back the output through BaSyx. Legacy Package Explorer XML
templates are normalized only in a disposable temporary copy. The source files
remain byte-identical. An adjacent `.manifest.json` records hashes, read-back,
the template input mode, and `Package Explorer: not-run`.

This workflow does not publish, render a PDF, or claim Package Explorer
acceptance. Use `--overwrite` only for an intentional local replacement.

Render the generated documentation package without Package Explorer:

```bash
aasx-template-tool export-doc-adoc /path/to/IDTA-02033-1_Machine_documentation.aasx --output /tmp/IDTA-02033-1_Machine.adoc --diagram-dir /tmp/diagrams --diagram-format svg
```

For the complete IDTA-02033 family, the repository-local
[`scripts/idta02033/build_documentation.py`](scripts/idta02033/build_documentation.py)
builds all six documentation AASX packages, six part pages, and the additional
General/Use-Cases page in one protected, manifested run. See the
[batch runbook](scripts/idta02033/README.md).

## Migrate a Battery Passport documentation AASX to BaSyx

```bash
aasx-template-tool migrate-basyx /path/to/BatteryPassportDocumentation.aasx --domain domains/battery-passport-1.0/migration.json --output /path/to/BatteryPassportDocumentation.basyx.aasx
```

The command runs only when the input matches the Battery Passport Submodel and
Semantic-ID markers in the domain pack. It never modifies the source. Every
allowed normalization is applied to a disposable XML AASX copy, the complete
model is read and rewritten with BaSyx, and the final output is read back.

The adjacent `.migration.json` evidence report records source and output
hashes, all normalizations, retained Identifiable IDs, retained supplementary
files, a canonical model-projection hash, and Package Explorer as `not-run`.
The generated fallback AssetInformation ID is explicitly a migration
placeholder and not an authoritative Battery Passport identifier.

See [the Battery Passport domain pack](domains/battery-passport-1.0/README.md)
for its narrow applicability and acceptance boundaries.

## Publish Submodel Template documentation

```bash
aasx-template-tool export-adoc \
  /path/to/Template_Machine.aasx \
  /path/to/Template_ProcessState.aasx \
  --manifest examples/idta02033-documentation-content.example.json \
  --output-dir publication \
  --diagram-format svg
```

The command creates:

```text
publication/
├── pages/
│   ├── Template_Machine.adoc
│   └── Template_ProcessState.adoc
├── diagrams/
│   ├── Template_Machine.puml
│   ├── Template_Machine.svg
│   ├── Template_ProcessState.puml
│   └── Template_ProcessState.svg
└── publication-manifest.json
```

Use `--diagram-format puml` when PlantUML is unavailable, or
`--diagram-format none` for text-only output. Existing files are protected;
use `--overwrite` only for an intentional replacement.

See [the standalone publishing guide](docs/PUBLISHING.md) for content manifests,
output guarantees, local installation, and the Package Explorer evidence
boundary.

## Validate an AASX package

```bash
aasx-template-tool validate template.aasx \
  --profile profiles/generic-smt-1.0.json \
  --report validation-report.json
```

The command writes the report only when the destination does not already exist.
Use `--overwrite` only when replacement is intentional.

```bash
aasx-template-tool validate template.aasx \
  --profile profiles/generic-smt-1.0.json \
  --report validation-report.json \
  --overwrite --verbose
```

Without `--report`, the JSON report is written to standard output. `--verbose`
writes only a deterministic summary to standard error. Add `--typed` to read the
package through the optional BaSyx SDK and report typed object counts plus
unresolved local model references. If BaSyx is not installed, this check is
recorded as `not-run`; it is never silently treated as passed.

For a bounded, read-only orchestration entry point, provide a local JSON request:

```bash
aasx-template-tool agent-plan review-request.json \
  --report review-evidence.json
```

The currently supported `review-template` operation composes inventory,
Semantic-ID policy and optional typed validation. It rejects URLs, mutation
fields and unsupported operations. Its decision evidence explicitly retains
external gates such as Package Explorer or PDF inspection instead of allowing
an LLM-style request to bypass them.

The bundled generic profile accepts Semantic IDs ending in a major version such
as `…/1` and reports `SEMANTIC-ID-MINOR-VERSION` for `…/1/0`.

Use `profiles/generic-smt-major-and-minor-1.0.json` only for a published template convention that explicitly requires Semantic IDs such as `…/1/0`.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Validation completed without error findings. |
| `10` | Policy validation completed with error findings. |
| `20` | Invalid invocation, command, option, or non-local path. |
| `21` | Input could not be read or is structurally invalid. |
| `22` | Policy profile is missing, malformed, or invalid. |
| `23` | Output is protected or collides with an input path. |
| `24` | Reserved for documented Package Explorer compatibility divergence. |
| `70` | Unexpected internal failure. |

Reports use envelope schema `1.0` and include the command, input SHA-256,
runtime provenance, findings, severity summary, and applicable profile and
inventory evidence. See [docs/CLI.md](docs/CLI.md) for the stable contract.

## Evidence boundaries

The tool keeps evidence sources separate.

| Surface | Role |
| --- | --- |
| Native Python validation | Local structural and policy evidence. |
| BaSyx | Optional standards-reader comparison. |
| FA³ST | Optional configured runtime smoke evidence. |
| Eclipse AASX Package Explorer | Separate manual compatibility oracle for assessment and export behaviour. |

A native pass does not claim BaSyx, FA³ST, or Package Explorer compatibility.
Package Explorer source, binaries, and runtime dependencies are not included.
The public [Skidzo Package Explorer fork](https://github.com/skidzo/package-explorer)
is recorded as Linux-port evidence only; the pinned Eclipse upstream revision
remains the separate compatibility oracle.

## IDTA 02033 advisory evidence

The first domain pack is `domains/idta02033-1.0/`. Its runner evaluates six
explicit review packages without changing them and writes evidence only to an
external directory.

```bash
python3 scripts/idta02033/run_advisory_evidence.py \
  --idta-repository /path/to/IDTA_submodel_metal_additive_manufacturing \
  --evidence-dir /path/to/idta02033-advisory-evidence \
  --dotnet /path/to/dotnet
```

This retained-reference runner records native, BaSyx, FA³ST, and Package
Explorer states independently. Package Explorer remains `not-run` until a
reviewer records the exact revision, input digests, options, warning/error
counts, and observation. Details are in
[scripts/idta02033/README.md](scripts/idta02033/README.md).

## Verify the repository

```bash
python3 -m pytest -q tests/python
```

The Python CLI is compared with ten frozen C# reference reports. To verify the
reference corpus locally, first build the retained solution and then run:

```bash
dotnet test AasxTemplateTool.sln --configuration Release
python3 scripts/verify_csharp_parity.py --dotnet dotnet
```

OpenSpec changes under [openspec/changes](openspec/changes/) define the
remaining assessment, export, interoperability, and cutover work.

## Safety and scope

The tool processes explicitly supplied local paths only. It never uploads AASX
packages, credentials, or test data and never silently overwrites output. Its
legacy template adapter creates a disposable normalized copy; it never modifies
the supplied package or patches the BaSyx-written output.

It is not an AAS editor, generic AAS runtime, network integration, registry
publisher, or automatic repair tool.

## Licence

Licensed under the [Apache License 2.0](LICENSE).
