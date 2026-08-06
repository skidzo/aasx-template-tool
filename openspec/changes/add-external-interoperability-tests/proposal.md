## Why

The native inventory must be checked against independent, standards-oriented
implementations before compatibility claims become release gates. BaSyx provides
an AASX reader/model oracle and FA³ST Service is the target runtime for
loading reviewed packages.

## What Changes

- Add a local, optional BaSyx inventory comparison harness with digest-pinned fixtures.
- Add an optional FA³ST Service smoke-contract harness and a precise skipped/not-run result when its endpoint is unavailable.
- Record command, dependency revision, fixture digest and normalized comparison in JSON evidence.
- Keep standard unit tests offline and independent of Python, Java, Docker, or a running service.

## Capabilities


### New Capabilities

- `external-interoperability-verification`: reproducible optional BaSyx and FA³ST integration checks with explicit evidence states.

### Modified Capabilities


None.

## Impact

Adds scripts, fixture manifests, schemas/report contracts and CI documentation.
No production runtime dependency on BaSyx, FA³ST Service, Python, Java, Docker,
or a network endpoint is introduced.
