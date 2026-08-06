## Context

The first accepted toolchain change establishes a headless AASX-based export
path, but JSON definitions remain outside the canonical documentation model.
Template engineers also maintain recurring, domain-specific text such as
applicable standards, use-cases, scope notes, and references. Manual copy and
paste makes those sections diverge across submodels and leaves their origin
untraceable.

## Goals / Non-Goals

**Goals:**

- ingest a declared supported JSON definition as independent documentation
  evidence;
- select reusable, versioned content blocks through a manifest and profile;
- render the selected blocks deterministically in each submodel document with
  provenance;
- reject unsafe or ambiguous content before any document is written.

**Non-Goals:**

- modify JSON definitions, AASX packages, or source text automatically;
- scrape standards, use-cases, or references from the web;
- convert arbitrary office documents into authoritative content blocks;
- make domain claims without an explicitly maintained source reference.

## Decisions

### 1. Separate evidence channels

AASX inventory and JSON definition import produce separate source records in
one documentation model. A block or definition never silently overrides an
AASX-derived fact. When both provide the same conceptual value, the document
labels their source and profiles define which one is normative for the export.

### 2. JSON-only, versioned content manifest

The first format is `documentation-content.json`, validated against a bundled
schema. It has a manifest identity/version and named blocks with an immutable
content digest, source references, licence, selector, placement, and body.
JSON avoids adding a YAML parser and enables deterministic offline processing.

### 3. Closed placement and selection vocabulary

Profiles select block identifiers and define only documented placements such as
`document-introduction`, `applicable-standards`, `use-cases`, and
`further-reading`. A block is rendered only once per matching submodel. The
renderer rejects duplicate identifiers, unmatched required selectors, and
unknown placements rather than guessing.

### 4. Constrained AsciiDoc fragments

Blocks may contain authored AsciiDoc inline/block markup, but the first
implementation rejects `include::`, executable extensions, document headers,
and attribute mutation. This permits links, lists, and citations while keeping
all generated content local and reviewable.

### 5. Definition adapters are explicit

Definition import is an interface with a named format/version adapter. The
initial adapter supports the repository JSON-definition shape only after a
fixture documents it; unsupported definitions yield a stable diagnostic rather
than heuristic field extraction.

## Risks / Trade-offs

- [Definition schemas evolve] → pin adapter versions and report unsupported
  shapes before rendering.
- [Editorial text carries licensing restrictions] → require source and licence
  fields for every external block.
- [Embedded AsciiDoc becomes unsafe or non-deterministic] → validate a small,
  explicit prohibited-directive list and forbid external includes.
- [AASX and JSON diverge] → render source provenance and emit a diagnostic;
  do not silently reconcile values.

## Migration Plan

1. Add schemas, fixtures, and parser contracts without changing existing
   AASX-based exports.
2. Add composed rendering behind explicit manifest/profile options.
3. Run against IDTA 02033 public definitions and compare the generated text
   with approved `.adoc` material.
4. Make content-manifest validation required only after the corpus has been
   reviewed. Rollback consists of omitting the optional manifest/profile inputs.

## Open Questions

- Which definition format version is the first supported adapter: the current
  IDTA 02033 repository format only, or a generic mapping contract as well?
- Which editorial body format is needed beyond constrained AsciiDoc fragments:
  plain text, Markdown, or both?
