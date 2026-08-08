# Package Explorer compatibility baseline

Initial reference:

```text
repository: https://github.com/eclipse-aaspe/package-explorer
ref: main
commit: 87120be6012545ae44d1ba9ab45123471902d00f
observed: 2026-08-06
license: Apache-2.0 (upstream repository)
```

The Linux Blazor port is proposed in [PR #333](https://github.com/eclipse-aaspe/package-explorer/pull/333). It is not part of the baseline until merged and deliberately rebaselined.

The public [Skidzo Package Explorer fork](https://github.com/skidzo/package-explorer)
is the operational Linux-port reference. Its observed `agent/linux-blazor-port`
revision `839507a6549707b5293db9e6ad2b5c67987bb408` supplies local runtime/export
evidence only; upstream `87120be...` remains the compatibility baseline.

No Package Explorer source code is copied in this initial slice. Any later reuse must record source files, license notice, upstream revision, local adaptation, and fixture provenance.
