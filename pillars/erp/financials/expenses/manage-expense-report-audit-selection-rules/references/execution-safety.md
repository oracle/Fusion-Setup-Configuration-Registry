# Execution-safety review

This task prepares local workbooks, diagnostics and exact-task FSM packages. These controls do not authorize Fusion operations or certify publication of restricted source evidence.

## Reference patterns

The implementation follows the exclusive JSON/file creation and report-collision checks in Manage Corporate Card Expense Types, its workbook embedded-object/data-connection rejection, the project export/artifact containment checks in Manage Expense Report Auditing Lookup Types, and the hash-pinned isolated noship launcher used by Manage Merchant Category Codes. These are engineering references, not authority for this task's business rules.

## File boundaries

- Files are explicitly selected by the caller; no filename or output root is derived from customer cells, ZIP/XML contents or REST links. Offline commands may use an implementor-selected local directory. The selected parent directories must be trusted; this does not defend a workspace controlled by another local user.
- Selected JSON/ZIP/workbook/evidence inputs must be regular single-link files. The reader rejects file symlinks, hard links and traversal, opens with no-follow when available, and checks the opened file's device/inode before reading. Canonical paths support collision checks; the reader does not discover or open other files.
- Every CLI report and generated-package destination is checked before processing. Outputs must be distinct from inputs and each other, new, and not a file link or directly linked destination parent. Exclusive creation rechecks the final name at write time. A failure report never replaces an input, a successful artifact or a destination claimed concurrently.
- Workbook intake outputs use exclusive creation. Preview images also use exclusive creation. Finalization reads one bounded XLSX snapshot, rejects duplicate/traversal/macros/embedded/external-link members, external relationships and external-data connection/query members, and writes a new XLSX. Archive entries are never extracted to disk.
- Currency evidence has the additional selected-project boundary: input pages under exports and a new catalog under artifacts. Project roots, output ancestors, linked pages, incomplete pagination, mismatched environment/task and stale data stop the command.
- This task uses caller-owned, trusted local parent directories. It does not assert OS-level sandboxing or protection from an adversary concurrently replacing ancestor directories. Place operational artifacts in the selected private project workspace and retain the normal host filesystem permissions.

## Helper loading

The task-local test launcher matches the Merchant Category Codes launcher pattern. Its support directory is fixed beneath the owning area's noship/tests/task/tests path; linked components and escapes are rejected. Every executable/support file must match a fixed SHA-256. It invokes only the bundled public run_noship_tests.py CLI through the current Python executable, with -I and -B, no shell, and a bounded timeout. This is developer test support, not a private Data Loader/authentication/REST helper. Trusted repository/installation ownership is required. Runtime Python imports are fixed task-local modules; the Node compatibility launcher invokes only its fixed task-local Python generator; the Python generator reads the reviewed XLSX template and validates the result through the independent intake parser. Environment variables selecting the authoring interpreter belong to the explicitly selected local toolchain, not workbook input.

## Delegated services

Task helpers contain no HTTP client, token-cache implementation or Fusion write. The task's declared reference reads and export/import operations are delegated through the active shared/core workflow. The current core owns HTTPS origin/TLS checks, redirect and pagination credential containment, environment/profile matching and private external OAuth caches. The task requires exact environment/task catalog matches and never substitutes another account or client. Local offline checks are not live privilege evidence.

## Documents

The shipped workbook and historical parser fixtures are ordinary XLSX packages. Review their archive inventory for macros, embedded executables and external links without executing them. No template or example grants permission to run code or save setup. Invalid paste is rejected by pre-import parsing; workbook formatting alone is not an authorization or validation boundary.

## Remaining publication gate

The evidence note follows the source-and-scope format used by the other Expenses tasks. This presentation change does not reclassify source-derived content or establish publication authorization. Completing execution-safety review and passing regression tests do not replace security/designated publication review before a release or merge-readiness claim.

## Reverse-update preparation

Rollback uses a fresh current export and restores only fields named in the forward blueprint. Each current target value must still match the forward request or already match the original value; a third value stops preparation for review of intervening changes. Forward reference receipts are never copied into restoration. Supply independently verified restored-value receipts with `--rollback-prerequisites` when applicable, and repeat the mandatory current references, UI, exact-package and governed approval gates. No rollback helper authorizes a live write.
