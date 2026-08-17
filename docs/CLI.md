# CLI reference

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | successful execution; no error-severity finding |
| `10` | policy failure; a completed evaluation emitted error-severity findings |
| `20` | invalid invocation or unsupported command/options |
| `21` | input failure, including unreadable or structurally invalid package |
| `22` | invalid, unavailable, or contradictory policy profile |
| `23` | output collision; an existing output was protected because `--overwrite` was absent |
| `24` | Package Explorer compatibility divergence outside approved normalizations |
| `70` | unexpected internal failure |

Future commands always write their complete report before returning `10` for a
policy failure. Invocation, input, profile, output-collision, compatibility,
and internal failures remain distinct so CI can act on them deterministically.

## `export-adoc`

```text
aasx-template-tool export-adoc INPUT.aasx [INPUT.aasx ...]
  --output-dir DIRECTORY
  [--manifest CONTENT.json]
  [--diagram-format svg|puml|none]
  [--uml-depth INTEGER]
  [--plantuml-command COMMAND]
  [--overwrite]
```

The default diagram format is `svg`. SVG mode requires a local PlantUML CLI;
`puml` and `none` do not. The command writes a publication tree only after
all inputs, content blocks, AsciiDoc pages, and requested diagrams have been
built successfully in staging.

Publication and rendering failures currently return `21`. Existing protected
targets return a coded `PUBLICATION-OUTPUT-EXISTS` diagnostic and are not
changed. The publication tree includes its own versioned JSON evidence manifest.

## `build-doc-aasx`

```text
aasx-template-tool build-doc-aasx TARGET.aasx
  --template PACKAGE-EXPLORER-TEMPLATE.aasx
  --spec DOCUMENT.json
  --output OUTPUT.aasx
  [--overwrite]
```

All four paths are required local paths. The document schema is
`schemas/package-explorer-document-1.0.schema.json`. The command writes a BaSyx
JSON AASX with the target Submodel reference first and generated documentation
Submodel reference second. It performs a BaSyx read-back and raw JSON order
check before atomically placing the output.

An evidence file named `OUTPUT.aasx.manifest.json` is written beside the AASX.
It records SHA-256 hashes and keeps Package Explorer acceptance and publication
explicitly at `not-run` and `not-performed`. Existing output or manifest files
return `23` unless `--overwrite` is supplied.

## `export-doc-adoc`

```text
aasx-template-tool export-doc-adoc INPUT.aasx
  --output OUTPUT.adoc
  [--diagram-dir DIAGRAMS]
  [--diagram-format none|puml|svg]
  [--plantuml-command COMMAND]
  [--uml-depth N]
  [--overwrite]
```

The command reads the Package Explorer AsciiDoc semantic Submodel and its
referenced target from a BaSyx JSON AASX. It preserves document-element order,
checks every UML/table ReferenceElement against the selected target, emits the
structural table, and optionally creates local PUML and SVG artifacts. It does
not invoke Package Explorer, publish, or render PDF. Existing output paths are
protected unless `--overwrite` is explicit.

## `migrate-basyx`

```text
aasx-template-tool migrate-basyx INPUT.aasx
  --domain DOMAIN.json
  --output OUTPUT.aasx
  [--report REPORT.json]
  [--overwrite]
```

The command accepts one local XML AASX and one explicit versioned migration
domain. It fails with `21` when required domain identifiers do not match or a
BaSyx/equality check fails. Existing output or report paths return `23` unless
replacement is explicit.

Without `--report`, evidence is written to
`OUTPUT.aasx.migration.json`. Successful placement requires unchanged source
SHA-256, BaSyx normalized-input read, BaSyx final write and read-back, equal
Identifiable IDs, equal supplementary-file names, and an equal canonical model
projection. `valueReferencePairs` are treated as the semantically unordered set
defined by IEC 61360; document element order remains comparison-relevant.

The report schema is `schemas/basyx-migration-report-1.0.schema.json`.
Package Explorer remains `not-run` until separately recorded manual evidence is
available.

## `validate --typed`

```text
aasx-template-tool validate INPUT.aasx
  --profile PROFILE.json
  [--typed]
  [--report REPORT.json]
  [--overwrite]
```

`--typed` adds a lazy BaSyx read-back after ZIP/JSON and policy evaluation. The
`typedValidation` object records `passed`, `failed`, or `not-run`, deterministic
model counts, local model-reference diagnostics and the BaSyx SDK version. A
missing optional SDK yields `not-run`; an unreadable typed package or unresolved
local reference yields a stable error finding and exit code `10`.

## `agent-plan`

```text
aasx-template-tool agent-plan REQUEST.json
  [--report REVIEW-EVIDENCE.json]
  [--overwrite]
```

The request must conform to `schemas/agent-request-1.0.schema.json`. Version 1.0
supports only the read-only `review-template` operation with local input and
profile paths. `typedValidation` defaults to enabled. `requiredExternalGates` can retain
independent checks such as `package-explorer` or `pdf-inspection`.

The command rejects URL inputs, unknown operations and mutation-oriented fields.
It emits `schemas/review-evidence-1.0.schema.json`, including the deterministic
checks, decision (`accept`, `reject`, or `review-required`), evidence references
and unresolved gates. This command does not modify AASX packages, contact a
repository, invoke an LLM, or execute a remaining external gate.

## JSON reports

The canonical JSON envelope is version `1.0`; its schema is
`schemas/report-envelope-1.0.schema.json`. Every report contains the command,
UTC generation time, tool/runtime provenance, findings, and an aggregated
severity summary. Input, profile, and compatibility provenance are included
when the selected command has them.
