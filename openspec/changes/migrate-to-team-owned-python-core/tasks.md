## 1. Contract freeze

- [ ] 1.1 Capture the current C# validation fixture corpus, JSON reports and exit-code cases as language-neutral expected evidence.
- [ ] 1.2 Add the Python package, Python version policy and offline test tooling without changing the published CLI default.

## 2. Python parity

- [ ] 2.1 Implement deterministic report, path-policy and output-collision primitives with fixtures.
- [ ] 2.2 Implement read-only AASX inventory and the current structural diagnostics.
- [ ] 2.3 Implement profile-driven Semantic-ID validation.
- [ ] 2.4 Add parity tests over valid, corrupt, malformed, unsupported and policy fixtures.

## 3. Cutover

- [ ] 3.1 Document all intentional differences and obtain review of the parity evidence.
- [ ] 3.2 Make Python the documented CLI and CI path; retain external BaSyx and Package Explorer evidence boundaries.
- [ ] 3.3 Remove C# sources and .NET CI only after the parity gate is accepted.
