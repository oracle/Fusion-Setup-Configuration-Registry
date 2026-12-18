# Journal Reversal Criteria Sets Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, catalog or package mismatch | Stop the affected package; report file,row,field and source/schema mismatch without silently rewriting metadata or choosing another task |
| Missing/ambiguous reference | Report the exact unresolved business selector and failed resolver stage; retain successful evidence; request explicit disambiguation |
| Authentication/authorization failure | Delegate to approved core auth/client behavior; preserve safe status/diagnostic and distinguish expired authentication from missing privilege. Never infer a role or named relay-account identity from HTTP status |
| Transport or API failure | Core owns bounded read timeout/retry; record target context, relative operation and last safe diagnostic in project evidence. Never interpret failure as zero matches |
| Import warning or partial failure | Confirmed missing-category QA skipped the invalid requested child with a native Completed with warnings result while the parent and native category defaults persisted. Data Loader still reported success counters. Preserve both outcomes; never infer every requested row imported from loader success. Retrieve ProcessLog and reconcile the parent, every requested/retained child and native initialization before any separately approved correction. Keep the missing-category preflight blocker; never claim atomic rollback |
| Required stored reversal flags missing | The first native create pilot rejected blank AutoreverseFlag and AutopostReversalFlag even with AutorevUIFlag supplied. Preserve that failed result; reconcile actual target state, prepare the coherent required transport pair and repeat normal validation/approval for a new immutable candidate. Do not replay the failed import or claim a successful round trip from preflight alone |
| Import/export timeout | Use the owning core/shared polling bounds. Stop at timeout with task, process/request ID, last status, elapsed wait, evidence and next-check path; do not resubmit |
| Evidence persistence failure | Stop before external side effects; retain the last known process ID and reconcile uncertain state before recovery |
| Unknown native transport behavior | Use only the confirmed blank-description cell and NEXT_PERIOD/FIRST_DAY/P/Y/Y to NO_DEFAULT/blank/N/N/N update contract. The omission QA retained one saved child unchanged, but full-baseline preparation remains required. Hold omitted business columns, alternative null encodings, other explicit-clear transitions and general sparse-create/update requests pending qualification. Internal setter order cannot be established by final-state read-back |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid supplied value or inconsistent final state | Correct explicit input and revalidate |
| catalog_mismatch | Wrong catalog task, flags, schema or package | Resolve exact task/compatible metadata |
| auth_authz | Invalid authentication or denied scope/privilege | Use owning auth/access workflow |
| transport_environment | Unavailable service or incomplete response | Preserve failed-read evidence and retry only through core policy |
| fusion_api | Safe server business diagnostic | Inspect actual field/process evidence without inventing correction |
| process_timeout | Polling bound exhausted | Check the existing process through the owning status route |
| process_failed | Terminal warning/error or partial state | Reconcile exact parent/children before a corrected proposal |
| artifact_persistence | Durable receipt or immutable package unavailable | Restore persistence before submission |
| approval_blocker | Missing/mismatched Data Loader preview, digest or approval | Complete the owning Data Loader lifecycle |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation result | Per-rule actual outcomes, missing evidence, no_change or validation-ready state. READY means task-rule checks passed, not submitted/imported success |
| Data Loader handoff | Exact task, requested parents/children and business diff; live import remains separately authorized through core.data-loader, Task Hook, immutable preview, Run Book binding and approval |
| Verification | Real process/log outcome and complete fresh native-export comparison of parent and every linked child; exclude managed audit values from requested business comparison and retain opaque DFF |
| Evidence boundary | Distinguish source/UI/REST mappings, offline graph checks and confirmed native create/update, blank-cell clear, omitted-child retention and warning/partial-state observations. Keep untested encodings, transitions, sparse preparation and internal setter order explicitly unqualified |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain/failed mutation | No automatic POST/PATCH/DELETE/import replay; reconcile existing side effects and require the owning core workflow's correction approval |
| Secrets or private record values | Do not print/store credentials, tokens, private keys or token-cache contents. Keep environment and target record evidence in ignored project artifacts; reusable skills contain no tenant values |
| Unsupported execution shortcut | No direct import adapter, browser save, guessed REST write or core/config edit as a fallback |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JRC.RESULT | decision | 60 | execution_gate | valid->JRC.READY;invalid->JRC.RETURN_ISSUES | JRC.DESIGN | stop | Return task-rule results after applicable checks and safe error disclosure; Data Loader approval/submission belongs to the enclosing workflow |
| JRC.READY | terminal | 70 | terminal | none | JRC.RESULT | stop | All applicable task-rule checks pass; report no_change when appropriate, otherwise validation-ready. This terminal is not a live-import claim |
| JRC.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Any failure path; retain per-rule diagnostics and block dependent mutation |
