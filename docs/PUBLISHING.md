# Standalone Submodel Template publishing

`aasx-template-tool export-adoc` replaces the repetitive documentation-editing
loop with a local, reproducible publication command. It reads AASX packages,
generates one AsciiDoc page and UML diagram per Submodel Template, and records
the input/output digests in a publication manifest.

The workflow does not use Docker, a browser, a remote rendering service, or a
Package Explorer runtime.

## Installation

Python 3.11 or newer is required. The Python package has no third-party runtime
dependencies.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

For SVG diagrams, install PlantUML locally. On Debian or Ubuntu:

```bash
sudo apt install plantuml
```

PlantUML is executed as a local subprocess. No diagram source is uploaded.
Use `--diagram-format puml` if only PlantUML source is required, or
`--diagram-format none` for a text-only publication.

## Publish one or many templates

```bash
aasx-template-tool export-adoc \
  examples/idta-validation/*.aasx \
  --manifest examples/idta02033-documentation-content.example.json \
  --output-dir publication \
  --diagram-format svg
```

The output layout is stable:

```text
publication/
├── pages/                   one AsciiDoc page per AASX
├── diagrams/                deterministic PUML and optional SVG
└── publication-manifest.json
```

Each AsciiDoc page contains:

- Submodel identifier, Semantic ID, source filename, and source SHA-256;
- an embedded SVG diagram when `--diagram-format svg` is selected;
- a complete flattened element table;
- a ConceptDescription table;
- selected, provenance-bearing editorial content; and
- generation and content-manifest provenance.

## UML model

The independent Python renderer follows the relevant Package Explorer class
diagram conventions:

- Submodel, SubmodelElementCollection, SubmodelElementList, Entity, and
  Operation are rendered as classes;
- direct child elements are rendered as typed attributes;
- `SMT/Cardinality` or legacy `Cardinality` becomes UML multiplicity;
- nested class-like elements are connected with composition relationships;
- class aliases are derived deterministically from their structural path; and
- PlantUML uses an orthogonal, left-to-right layout.

`--uml-depth N` limits class recursion while preserving the direct attributes
of the last rendered class.

## Editorial content manifest

Editorial text is optional and is never inferred from the AASX. A JSON manifest
selects explicit, reusable blocks:

```json
{
  "id": "example-documentation",
  "version": "1.0",
  "blocks": [
    {
      "id": "machine-general",
      "placement": "section-1-general",
      "selector": {"idShort": "Machine"},
      "source": "Public specification section 1",
      "licence": "CC-BY-4.0",
      "body": "Approved AsciiDoc-compatible paragraph text."
    }
  ]
}
```

Supported placements are:

- `section-1-general`
- `uml-diagram`
- `tables`
- `section-2-2`
- `applicable-standards`
- `use-cases`
- `back-matter-annex-a`
- `bibliography`

Every block requires source and licence metadata. Duplicate identifiers,
unknown placements, digest mismatches, document headers, attribute mutation,
conditional directives, and external `include::` directives are rejected
before publication starts.

## Output and failure guarantees

- Input AASX files are opened read-only.
- All files are built in a temporary staging directory first.
- Invalid input, invalid content, or diagram-rendering failure leaves no new
  publication tree.
- Existing target files are rejected unless `--overwrite` is explicit.
- The output manifest records input and output SHA-256 digests.
- Generated paths use portable slugs rather than absolute source paths.

## Evidence boundary

The publisher is an independent implementation. Its output is suitable for
review, version control, CI, and website pipelines, but it does not silently
claim byte-for-byte Package Explorer equivalence or Package Explorer
compatibility. If a release process requires Package Explorer acceptance,
record that result separately with the tested files, digests, version, warnings,
errors, and reviewer observation.
