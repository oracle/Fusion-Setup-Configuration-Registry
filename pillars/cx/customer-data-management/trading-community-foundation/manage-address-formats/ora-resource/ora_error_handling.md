# Error Handling

For `Manage Address Formats`, bind the exact task `HZ_MANAGE_ADDRESS_FORMATS`, selected project and configured
environment. Before export or import, validate canonical project paths, symlinks,
overwrite policy, privileges and the exact task lookup evidence.

For import, require an original whole-task ZIP. Run `scripts/validate_task_package.py`
before Core Data Loader preflight. Require the matching task metadata, completed
export and populated CSV data. Preserve its bytes, basename and SHA-256.
Delegate source review, Task Hook rules, immutable preview, approval, FSM upload,
initiation and recovery to `core.data-loader`. All task preflight nodes finish
before Core requests approval. Follow Core's supported revision behavior.

For export, use `shared.setup-export.task-level-export` after one approval binding
the full task scope, environment, destination and options. Persist its ProcessId
and poll the same process within the declared window. Resume read-only on timeout.

Classify input validation, metadata mismatch, approval blocker, authorization,
transport, Fusion API, timeout, failed process and artifact persistence failures.
Retain redacted diagnostics, accepted-upload state and process/request identifiers.
On uncertain initiation, reconcile the existing operation through Core. Stop on
unsupported contracts. Core owns retries and approval-state cleanup for imports.
A missing or modified approved archive requires fresh Core validation and approval.
Never log credentials, tokens, headers or Base64 content.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AF.ERROR | step | 4 | error_handler | handled->AF.ISSUES | none | continue | Before Core preview or export execution |
| AF.VALIDATED | terminal | 5 | terminal |  | AF.VALIDATE_OPERATION | continue | Before Core preview or export execution |
| AF.ISSUES | terminal | 6 | terminal |  | none | continue | Before Core preview or export execution |
