# External interoperability checks

These checks are advisory and local. They are not part of the default .NET CI.
They never install dependencies, start containers, send credentials, or make
write requests.

## BaSyx comparison

First create a native report, then compare it with a local BaSyx checkout:

```bash
dotnet run --project src/AasxTemplateTool.Cli -- validate package.aasx --report native.json
BASYX_PYTHON_SDK=/home/johannes/Dokumente/hub/basyx-python-sdk/sdk \
  scripts/interop/basyx_compare.py package.aasx native.json
```

A missing checkout/import produces `skipped`; equal sorted AAS and Submodel IDs
produce `passed`; a mismatch is `failed`.

## FA³ST Service smoke check

Start/configure FA³ST Service yourself, then provide an explicit local endpoint:

```bash
FAAAST_BASE_URL=http://127.0.0.1:8080 scripts/interop/faaast_smoke.py
```

The harness performs only `GET /submodels`, records a response digest, and
returns `skipped` when no endpoint is configured or reachable.
