# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing project binding, access, or registered metadata | Report the failed prerequisite using the Data Loader failure classification. Resolve the binding, privilege, or publication issue and start a fresh validation session |
| Invalid source, missing linkage, or unsupported target | Report input_validation with the affected request key and fields. Correct the source and revalidate before requesting approval |
| Option array or child array cannot be verified | Report catalog_or_metadata_mismatch. Obtain target-release loader template and serialization evidence before restarting |
| Load accepted or action returned a job ID | Record the Data Loader dataset and the distinct copy job ID when exposed. An accepted load or submitted job establishes submission only. Check completion and reconcile each target name, code, location, master, and selected setup options through the project workflow |
| Copy job ID or target evidence unavailable | Report the copy as unverified and identify the missing status or reconciliation evidence |
| Failure, partial success, timeout, or uncertain outcome | Record the last status, safe identifiers, elapsed wait, available process diagnostics, and confirmed targets. Reconcile existing effects through routed status and business verification before any new approval. Exclude confirmed targets from a corrected request |
| Artifact or evidence persistence fails | Report artifact_persistence and preserve known external status. Retry evidence persistence independently of the copy operation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Ready for handoff | Return rule outcomes to the current Data Loader session. Use its immutable preview and approval before execution |
| Outcome unknown | Distinguish loader submission, copy job completion, and business verification. Persist redacted results and partial errors through the project workflow |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COPYORG.CHECK_HANDOFF | decision | 3 | execution_gate | ready->COPYORG.READY;blocked->COPYORG.BLOCKED | COPYORG.ENFORCE_DESIGN | stop | Confirm selected environment, active Run Book binding, privileges, valid captured source, and availability of the Data Loader preview and approval route |
| COPYORG.READY | terminal | 4 | terminal | none | COPYORG.CHECK_HANDOFF | stop | Return passed task validation to the active Data Loader session for preview |
| COPYORG.BLOCKED | terminal | 5 | terminal | none | none | stop | Return the failed prerequisite and correction before preview |
