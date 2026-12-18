# Template and type assignment handoff

Apply [assignment diagnostics and handoff](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_error_handling.md).
Core Data Loader owns immutable preview and subsequent approval. It must use
this task's exact identity and active same-environment Run Book entry.
Do not bypass missing guidance or incomplete qualification. Classify
authentication/authorization, transport, Fusion API and process failures
separately from invalid input. Never retry an uncertain write; retain
confirmed uploads and returned IDs, and retrieve available failure logs.
Verify saved values and preservation in FSM after completion. No access
provisioning or security synchronization belongs to this task.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TYPE_ASSIGN_HANDOFF | step | 5 | execution_gate | success->TYPE_ASSIGN_DONE;failure->TYPE_ASSIGN_ERRORS | TYPE_ASSIGN_DESIGN | stop | Assignment validation complete; return facts for subsequent governed import workflow |
| TYPE_ASSIGN_DONE | terminal | 6 | terminal | none | TYPE_ASSIGN_HANDOFF | stop | Return assignment validation facts without submission |
| TYPE_DEF_HANDOFF | step | 10 | execution_gate | success->TYPE_DEF_DONE;failure->TYPE_ASSIGN_ERRORS | TYPE_DEF_DESIGN | stop | Return definition validation facts and unresolved live qualification obligations, without import readiness |
| TYPE_DEF_DONE | terminal | 11 | terminal | none | TYPE_DEF_HANDOFF | stop | Return definition-only validation facts; qualification, shared validation and Data Loader approval remain subsequent workflow steps |
| TYPE_ASSIGN_ERRORS | step | 12 | error_handler | failure->TYPE_ASSIGN_RETURN_ISSUES | none | stop | An upstream gate fails in either mode |
| TYPE_ASSIGN_RETURN_ISSUES | terminal | 13 | terminal | none | TYPE_ASSIGN_ERRORS | stop | Return unresolved findings and known effects |

## Definition Failure Handling

| Situation | Result Category | What Happens |
|---|---|---|
| Missing fields, unsupported mutation or conflicting source aliases | input_validation | Gather missing values together; preserve original rows and stop candidate preparation |
| Failed or incomplete target evidence | catalog_or_metadata_mismatch | ReferenceEvidenceError is unavailable evidence; distinguish retained authentication, authorization, transport and Fusion API failures; HTTP 500 never proves an invalid business value |
| Local write failure | artifact_persistence | Retain successful artifacts and report the exact failed destination; never trigger another Fusion job to repair a file write |
| Export/import timeout or uncertain submission | process_timeout | Persist environment, task, known IDs and last status; no automatic resubmission; honor the governing service retry policy |
| Definition release unqualified | approval_blocker | Block normal import; separate current-request nonproduction qualification approval is required before Core load preview |

Persist redacted diagnostics, raw findings and actual external IDs under the
active project. Neither a valid ZIP nor a success exit is evidence of saved
values. Verify both Create and subsequent Edit in FSM UI and post-import exports.
