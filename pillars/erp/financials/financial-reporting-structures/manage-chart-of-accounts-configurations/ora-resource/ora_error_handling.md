# Segment value security results and error handling

Authoring source: FSCR-Segment-Value-Security-Assignment.xlsx,
Inputs and CSV, rows 25–32; Lookups and evidence, rows 22–31, together with
the existing task's core-service recovery contract. Success here concerns the
selected policy-creation or user-assignment action, not completion of all
ORA_MANAGE_COA_CONFIG features.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SVSA.READY | terminal | 160 | terminal | none | SVSA.RESULT | stop | Result=new; return validated values to runbook, not import success |
| SVSA.NOOP | terminal | 170 | terminal | none | SVSA.RESULT | stop | Result=existing; return already-existing, no mutation |
| SVSA.ERROR | step | 900 | error_handler | reported->RETURN_ISSUES | none | stop | Any declared failed outcome |
| RETURN_ISSUES | terminal | 910 | terminal | none | SVSA.ERROR | stop | Return failed or missing requirements and safe next action |
| SVSP.READY | terminal | 320 | terminal | none | SVSP.RESULT | stop | Policy result=new; return validated conditions, not import success |
| SVSP.NOOP | terminal | 330 | terminal | none | SVSP.RESULT | stop | Complete identical definition exists; no mutation; report grant state separately |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, policy or static map invalid | Stop before package submission. Identify row and field without inventing a replacement. |
| Requested operation is outside the selected action scope | Return unsupported with the requested operation. Policy creation is permitted only in its explicit branch. Policy edits, CoA changes and role provisioning remain unsupported. |
| Token rejected with 401/403 | Let managed core authentication refresh once. If still rejected, classify access separately from no-match. |
| Read-only transport failure | At most one retry after 2 seconds for a known transient GET failure. Otherwise stop with endpoint path, environment and safe error summary. |
| Partial/uncertain export or import | Retain confirmed process/request references via owning core service. Do not replay a POST, upload or initiation automatically. Reconcile before a separately authorized retry. |
| Export polling exceeds 300 seconds | Stop with task, environment, ProcessId, last status and elapsed wait. Resume status for that process instead of submitting another export. |
| Loader accepted the request | Report accepted, not completed. Use its later status/verification workflow; do not start an independent polling loop. |
| Completed assignment load but assignment absent | Report verification failure with missing rows. The adapter may skip unresolved rows. Do not claim success from job status alone. |
| Only some rows verified | Preserve confirmed outcomes and return partial failure with an errors array. Do not resubmit the full batch. |
| Source or target changes after preview | Cancel the pending loader session; prepare and validate a new artifact/session under the loader contract. |
| Cannot persist an artifact | Stop before losing the proposed package or diagnostics. Report the safe existing artifact reference and recovery action. |
| Policy definition verified with blank StatusCode or GrantGuid | Report definition_imported_pending_grant_processing separately; continue a requested assignment after its remaining validations. Do not wait for synchronization, reimport the policy, synthesize status, require ADFdi upload, or report effective access |
| Policy reports explicit StatusCode=ERROR | Preserve the definition result and report a processing error; diagnose through the owning route before assignment. The blank-grant import test did not establish behavior for an explicit error |
| Policy definition missing or mismatched after successful load | Return verification_failed with per-row differences; import can skip unresolved value-set/tree rows. Never treat job success alone as creation success |
| Combined request blocked during assignment | Preserve the verified policy result and requested assignment inputs; report the actual incomplete stage and next action. Blank grant/status is not an assignment blocker. Do not recreate or roll back the policy. Resume with fresh policy existence and date checks, then the assignment pass through its existing route |
| Policy grant/status is ready | Report definition_verified and grant_ready separately. User access remains not_verified unless independently tested |
| Verification export has missing CSVs, COMPLETED_ERRORS or JBO-26022 | Preserve partial artifact and process log; classify transport/environment or Fusion process failure. Do not interpret absent members as zero rows, rearrange assignment columns, or replay the import |
| Optional database lookup unavailable | Stop only the dependent policy request with missing lookup adapter/privilege/identity; do not guess a REST endpoint or weaken hierarchy validation |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid values, incompatible context, dates or assignment conflict | Correct only the identified input and revalidate |
| catalog_or_metadata_mismatch | Wrong task/environment/release contract, unexpected header or stale registry | Obtain the correct target baseline or repair authored contract |
| auth_expired_or_invalid | Managed token rejected | One core refresh, then login if needed |
| authorization_or_privilege | Access denied after refresh or required privilege unavailable | Resolve environment access through core diagnostics |
| transport_or_environment | DNS, VPN, connection or read timeout | Bounded read recovery only |
| fusion_api_error | Fusion returns an error response | Report safe status/error details and owning resolver |
| process_timeout | Declared polling window exceeded | Resume existing process status when requested |
| process_failed | Terminal load/export failure or missing verification row | Retrieve safe process diagnostics and reconcile partial results |
| artifact_persistence | Unsafe path or failed project artifact write | Correct project destination before continuing |
| approval_blocker | Owning service requires authorization that is unavailable | Follow that service's current authorization contract |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Rule result | Exact task identity, current node/outcome, row-level issues, validated facts, verified side effects and one next action |
| Default applied | The optional EndDate default and its policy source; never silently override a supplied value |
| Import result | Distinguish ready, accepted, completed and verified; expose partial failures |
| Diagnostics | Stage, failure class, safe message, environment, artifact references and owning service's permitted process references |
| Policy creation result | Separate ready_for_import, import_accepted, definition_verified, definition_imported_pending_grant_processing and grant_ready; report enforcement/access separately |
| Combined result | Show policy and assignment outcomes separately. A verified policy alone does not complete create_and_assign_policy. For create_policy, stop after policy-definition verification and report grant state separately; do not demand assignment inputs |
| Verification mismatch | Preserve source/import/readback identities and exact field differences. A known assignment export column permutation is a contract mismatch, not permission to shuffle fields automatically |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing/ambiguous lookup | No guessed role, context, policy or user; no automatic dependency creation |
| Existing assignment conflicts | No overwrite or hidden update |
| Effective access not tested | No claim that the user can now transact merely because a CSV row exists |
| Sensitive data | No credentials, bearer tokens, private keys, auth-cache contents, raw protected responses or internal lookup IDs in reusable artifacts |
| Uncertain mutation | No automatic retry and no destructive rollback |
| Assignment-only authorization | No unrelated task action, policy change, role grant or broad all-users assignment |
