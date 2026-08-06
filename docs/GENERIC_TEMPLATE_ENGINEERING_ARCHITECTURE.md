# Generic submodel-template engineering architecture

`aasx-template-tool` is a generic, Linux-native engineering toolchain. It
consumes a template definition and/or generated AASX; it does not own a domain
generator or encode IDTA 02033 as a global rule.

## Reusable core

- read-only AASX inventory and provenance;
- versioned JSON reports, deterministic paths and exit codes;
- named policy profiles for identifiers, semantic IDs, cardinality, data types,
  units, qualifiers, references and ConceptDescriptions;
- definition adapters, content manifests and deterministic per-submodel AsciiDoc;
- external evidence adapters for BaSyx, Package Explorer and FA³ST;
- semantic diff and release evidence aggregation.

## Domain packs

A domain pack is explicit, versioned local data: a definition adapter selection,
policy profile, documentation-content manifest, fixture corpus, compatibility
baseline and release evidence. It can be IDTA 02033 or any future Submodel
Template; domain code must not be required for the generic CLI to run.

## IDTA 02033 role

IDTA 02033 is the first reference domain pack and interoperability corpus. Its
major-only Semantic-ID policy is profile data, not a hard-coded default. Its
generator and authoritative source artifacts remain in the IDTA repository.

## Engineering rule

Add generic capabilities to Core/CLI/Renderer with fixture-based contracts.
Add domain-specific requirements only through a versioned pack. Never weaken
Package Explorer, BaSyx or FA³ST evidence by treating native inventory as a
universal conformance verdict.
