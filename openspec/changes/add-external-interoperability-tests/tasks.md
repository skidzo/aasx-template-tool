## 1. Evidence contracts

- [x] 1.1 Define an external-interoperability evidence schema with harness, dependency revision, input digest, command, state, normalized result and reason.
- [x] 1.2 Add compact public fixture manifest and local-path-only execution documentation.

## 2. BaSyx harness

- [x] 2.1 Implement the optional BaSyx reader comparison with explicit checkout/path configuration and deterministic normalized AAS/Submodel identifiers.
- [ ] 2.2 Add fixture-based tests for passed, failed and skipped evidence without requiring a Python installation in normal CI.

## 3. FA³ST harness

- [x] 3.1 Implement a read-only optional FA³ST HTTP smoke check with explicit endpoint configuration and skipped evidence.
- [x] 3.2 Add response-normalization tests and document the manual local integration command.

## 4. Operations

- [x] 4.1 Validate the slice, run standard offline tests, and record that external harnesses remain advisory until a reviewed corpus exists.
