# AASX Template Tool

[![CI](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml/badge.svg)](https://github.com/skidzo/aasx-template-tool/actions/workflows/ci.yml)

A Linux-native, headless tool for producing reproducible validation evidence
for Asset Administration Shell (AAS) submodel-template packages.

It reads local AASX packages without modifying them, inventories their AAS
environment, applies an explicit Semantic-ID policy, and writes a versioned JSON
report suitable for local review and CI.

## Status

The Python 3.11+ `validate` command is the active implementation. It is checked
against a compact, owned fixture corpus containing valid, corrupt, malformed,
unsupported, and policy-violating AASX packages.

The retained C# implementation is a behavioural reference during migration. It
will remain until the Python corpus and an IDTA advisory run have been accepted
in a separate cutover review. .NET is not required to run the Python CLI.

The current scope is deliberately narrow:

- read-only AASX ZIP/JSON inventory;
- deterministic JSON validation evidence;
- versioned major-only or major-and-minor Semantic-ID policies; and
- explicit local-path and overwrite protection.

`assess`, `export-adoc`, `diff`, and `release-check` are planned capabilities,
not current release features.

## Install

Python 3.11 or newer is required. The runtime has no third-party dependencies.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --no-deps .
```

For repository development without installation:

```bash
PYTHONPATH=src python -m aasx_template_tool --version
```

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
writes only a deterministic summary to standard error.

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
packages, credentials, or test data; never repairs ZIP members; and never
silently overwrites output.

It is not an AAS editor, generic AAS runtime, network integration, registry
publisher, or automatic repair tool.

## Licence

Licensed under the [Apache License 2.0](LICENSE).
