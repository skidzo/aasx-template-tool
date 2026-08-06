# Interoperability harness tests
The BaSyx harness tests cover deterministic failed and skipped precondition states using checked-in fixtures. The passed state is an integration test against an explicitly supplied standards-readable AASX fixture, so the tool repository does not embed a domain-specific generated package.

```bash
IDTA02033_FIXTURE_AASX=/path/to/template.aasx \
IDTA02033_NATIVE_REPORT=/path/to/native-report.json \
python3 -m unittest tests/interop/test_basyx_compare.py
```
