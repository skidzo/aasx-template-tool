# IDTA 02033 advisory evidence runner

This domain-pack runner creates one native report and one aggregate evidence
manifest for the six review-template AASX files. It reads every selected input
without modifying it. The output directory must be explicit and must not be
inside `examples/idta-validation/`.

```bash
python3 scripts/idta02033/run_advisory_evidence.py \
  --idta-repository /path/to/IDTA_submodel_metal_additive_manufacturing \
  --evidence-dir /path/to/idta02033-advisory-evidence \
  --dotnet /path/to/dotnet
```

The aggregate manifest keeps the evidence layers separate:

- Native inventory and major-only Semantic-ID policy are passed or failed by
  the CLI.
- BaSyx runs `AASXReader.read_into`; an unavailable SDK is `skipped`.
- FA³ST runs only its configured GET smoke. Without `FAAAST_BASE_URL` it is
  `skipped`.
- Package Explorer remains `not-run` until a reviewer records its revision,
  checked input digests, warning/error counts, and observation separately.

The runner never generates AsciiDoc and does not claim Package Explorer or
FA³ST compatibility from a native inventory result.
