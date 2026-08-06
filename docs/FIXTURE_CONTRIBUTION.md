# Fixture contribution rules

Fixtures are test evidence, not templates for publication. Keep each fixture
minimal and dedicated to one positive, negative, or compatibility condition.

Every fixture requires a neighbouring manifest entry containing:

- relative filename and SHA-256 digest;
- origin or a statement that it was created solely for this test;
- applicable licence and attribution;
- the intended assertion and expected stable diagnostic codes; and
- Package Explorer baseline revision and options when it is a compatibility
  fixture.

Use separate negative fixtures for corrupt ZIP, missing environment, malformed
model, and policy violations. Never include production customer data,
unpublished IDTA material, credentials, personal data, proprietary codelists,
or any asset without redistributable rights. Redact rather than anonymise when
the original data is not needed to prove a behaviour.

Generated outputs are checked in only when they are compact golden evidence,
their producing command is recorded, and the input digest is known. Fixtures
must be deterministic, offline, and small enough for ordinary code review.
