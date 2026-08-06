## Context

The IDTA repository at `/home/johannes/Dokumente/hub/IDTA_submodel_metal_additive_manufacturing` currently has major-only Semantic IDs at commit `c9457bc`. Its review packages remain subject to BaSyx and Package Explorer gates. aasx-template-tool is an independent public .NET tool and currently implements inventory and profile-driven Semantic-ID checks only.

## Generic product boundary

aasx-template-tool is a reusable template-engineering core. A domain integration is a versioned pack of profile, definition adapter, content manifest, fixture corpus and compatibility evidence. IDTA 02033 supplies the first pack; no generic Core, CLI or Renderer behavior may assume its identifiers, Semantic IDs, file names or six-package set.

## Goals / Non-Goals

**Goals:**
- add advisory evidence without mutating packages or definitions;
- establish explicit reports and external-reader comparison for all six review packages;
- preserve Package Explorer as the final reviewer-compatibility gate.

**Non-Goals:**
- duplicate the IDTA generator or move Package Explorer into the IDTA repository;
- make future Submodel Template work depend on IDTA 02033 assets or code;
- declare automatic Package Explorer or FA³ST compatibility from native inventory alone.

## Decisions

### 1. Explicit local input/output paths

The integration accepts review-package paths explicitly and writes reports only to an explicitly created evidence directory outside generated inputs.

### 2. Major-only semantic profile

The IDTA 02033 advisory profile expects semantic IDs ending in `/1`; independently versioned AAS, asset and SubmodelTemplate identifiers may end in `/1/0`.

### 3. Layered evidence

Native reports, BaSyx comparison, Package Explorer result and optional FA³ST result are distinct evidence entries. A skipped external harness never becomes a pass.

## Risks / Trade-offs

- [Current native inventory is partial] → retain existing validator and Package Explorer gate.
- [Public package contents change] → record SHA-256 for every input/report.
- [External runtimes absent] → emit skipped evidence and retain a reproducible command.
