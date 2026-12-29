# Resolve an AASX JSON environment through package relationships

## Why

The native reader at 01013438e accepts two filename conventions. A BaSyx
package with a single JSON environment at another internal path can produce
AASX-ENV-MISSING even though the SDK resolves the shell and its submodels.
The failure happens before semantic policy checks.

## What Changes

The existing validate command would follow package relationships to one
internal JSON environment. Keep the existing filename fallback for legacy
fixtures that lack a relationship chain. Preserve the input bytes, report
schema, profile semantics and exit codes.

Limit work to the Python inventory reader, synthetic fixture tests and CLI
documentation. No network resolution, ZIP repair, generalized XML model
import, input uploads or claims of Package Explorer compatibility.

## Impact

Review the collision policy before implementation. This proposal rejects
ambiguous or invalid relationship targets instead of selecting the first
JSON member. Use a standard writer to generate a synthetic fixture. Compare
inventory IDs and input digest with an independent SDK read. Run the existing
Python tests and the retained reference comparison, tracking any intentional
difference separately. Revert the implementation commit to restore the
existing lookup. No stored data migration is involved.
