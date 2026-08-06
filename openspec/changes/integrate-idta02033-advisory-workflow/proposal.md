## Why

IDTA 02033 packages need reproducible advisory evidence from the independent
aasx-template-tool before it can complement the existing generator, BaSyx
reader and Package Explorer acceptance workflow.

## What Changes

- Add an explicit IDTA 02033 advisory profile and repeatable package discovery.
- Run native inventory and Semantic-ID evidence alongside the existing
  generator/validator, without replacing Package Explorer acceptance.
- Add a documented external BaSyx comparison and optional FA³ST smoke evidence.
- Prepare definition-to-documentation inputs without generating authoritative
  AsciiDoc until composed rendering is implemented and compared.

## Capabilities


### New Capabilities

- `idta02033-advisory-integration`: repeatable, non-mutating evidence workflow
  for the six IDTA 02033 review-template packages.

### Modified Capabilities


None.

## Impact

Adds profiles, scripts, fixtures and documentation to aasx-template-tool.
The IDTA repository remains source of definitions and generated packages.
