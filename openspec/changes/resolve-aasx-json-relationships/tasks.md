## 1. Review and verification

- [ ] 1.1 Approve the relationship and legacy fallback rules before implementation.
- [ ] 1.2 Reproduce the current failure with a generated local package and record both reader results.
- [ ] 1.3 Add tests for a non-default name, a decoy JSON member, ambiguous or non-local targets, and both legacy names.

## 2. Implementation after approval

- [ ] 2.1 Update the inventory lookup, keeping all reads in memory and inside the supplied package.
- [ ] 2.2 Verify the input digest, exact ID sets and deterministic diagnostics, then run the Python suite and C# parity checks.
- [ ] 2.3 Document supported layouts and any reviewed reference differences.
