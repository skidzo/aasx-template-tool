# IDTA-02033 documentation batch

This local batch builds the six Package Explorer documentation AASX packages,
renders their ordered AsciiDoc pages with tables and UML diagrams, and adds the
reviewed General/Use-Cases page. It does not publish files and does not claim a
Package Explorer or PDF acceptance result.

```bash
python3 scripts/idta02033/build_documentation.py \
  --review-root /path/to/03_Review \
  --output-dir /tmp/idta02033-documentation
```

The output is protected by default. Use `--overwrite` only for an intentional
regeneration. `manifest.json` records source hashes, resolved source
divergences, generated artifacts, automated checks, and the remaining manual
gates.
