# AASX Template Tool

Linux-native, reproducible engineering toolchain for Asset Administration Shell
(AAS) submodel templates.

The tool is intentionally headless. It turns review-template AASX packages into
machine-readable findings and Package-Explorer-compatible AsciiDoc documentation
without requiring Wine, WPF, or a graphical desktop session.

The initial OpenSpec change is
[`establish-headless-template-toolchain`](openspec/changes/establish-headless-template-toolchain/).
It defines the product boundary, command-line contract, validation evidence,
documentation export, semantic diff, and release gate before implementation
starts.

## Product boundary

The tool complements, rather than replaces:

- a template-specific generator, which remains the source of the AASX input;
- BaSyx, for standards-oriented AASX I/O checks;
- the Eclipse AASX Package Explorer, whose assessment and export semantics are
  the compatibility reference.

It does not provide a graphical AAS editor or a generic AAS runtime.

## Intended command surface

```text
aasx-template-tool validate <package.aasx>
aasx-template-tool assess <package.aasx>
aasx-template-tool export-adoc <package.aasx> --output <submodel>.adoc
aasx-template-tool diff <before.aasx> <after.aasx>
aasx-template-tool release-check <directory>
```

See `openspec/project.md` and the active change for the normative requirements.
