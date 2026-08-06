## Context

The tool has a native .NET ZIP/JSON inventory. BaSyx Python SDK (MIT) supports
AASX v3.1 I/O and FA³ST Service (Apache-2.0) supports AASX v3.1 at runtime.
They are independent cross-language checks, not production dependencies.

## Goals / Non-Goals

**Goals:**

- provide repeatable optional local commands and machine-readable evidence;
- compare normalized AAS/Submodel identities and input digest with BaSyx;
- smoke-check a locally reachable FA³ST endpoint without credentials or mutation.

**Non-Goals:**

- start containers, install dependencies, call public endpoints, or replace
  native unit tests with external tests;
- reuse the unmaintained Package Explorer Converter.

## Decisions

### 1. Optional harnesses with explicit state

Harnesses return `passed`, `failed`, or `skipped` evidence. A missing local
runtime or endpoint is `skipped`, never a passing compatibility result.

### 2. Small normalized comparison surface

The initial BaSyx comparison covers input digest and sorted AAS/Submodel IDs.
Element-level comparisons are added after the native typed-model inventory.

### 3. Read-only FA³ST smoke check

The FA³ST harness queries a configured local HTTP base URL only. It performs no
write operation and reports endpoint/version and response digests.

## Risks / Trade-offs

- [Library API drift] → pin the local checkout revision in evidence.
- [Service endpoint differs by configuration] → require explicit base URL and
  report a skipped result when absent.
