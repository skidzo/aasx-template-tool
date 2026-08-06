## Why

aasx-template-tool must remain a generic, profile-driven engineering tool for any AAS Submodel Template. IDTA 02033 is the first reference domain pack and needs reproducible advisory evidence before the tool can complement its existing generator, BaSyx reader and Package Explorer acceptance workflow.

## What Changes

- Establish the reusable core-versus-domain-pack boundary; IDTA 02033 is profile, fixture and evidence data, not a hard-coded product rule.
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

Adds generic architecture documentation plus IDTA-specific profiles, scripts, fixtures and evidence data to aasx-template-tool. The IDTA repository remains source of definitions and generated packages.
