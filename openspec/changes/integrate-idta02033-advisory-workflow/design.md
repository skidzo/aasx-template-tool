## Context

The IDTA repository at `/home/johannes/Dokumente/hub/IDTA_submodel_metal_additive_manufacturing` currently has major-only Semantic IDs at commit `c9457bc`. Its review packages remain subject to BaSyx and Package Explorer gates. aasx-template-tool is an independent public .NET tool and currently implements inventory and profile-driven Semantic-ID checks only.

## Goals / Non-Goals

**Goals:**
- add advisory evidence without mutating packages or definitions;
- establish explicit reports and external-reader comparison for all six review packages;
- preserve Package Explorer as the final reviewer-compatibility gate.

**Non-Goals:**
- duplicate the IDTA generator or move Package Explorer into the IDTA repository;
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
