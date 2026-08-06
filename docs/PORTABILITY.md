# Portability policy

`aasx-template-tool` is a headless Linux `.NET 8` tool. Normal commands must not require a graphical session, Wine, WPF, WinForms, or network access.

## Enforced build boundary

- Every project targets `net8.0`, never `net8.0-windows`.
- `EnableWindowsTargeting` is false in `Directory.Build.props`.
- The test suite inspects all production project files and rejects Windows Desktop SDKs and WPF/WinForms properties.
- `make verify` restores, builds, and tests the complete solution.
