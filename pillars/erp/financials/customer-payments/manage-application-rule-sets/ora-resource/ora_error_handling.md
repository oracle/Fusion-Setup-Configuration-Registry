# Preview, submission and reconciliation

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input or freeze fails | Identify the set, rule, offending detail and expected correction. Offer an unfrozen draft only if the user chooses it. |
| Duplicate or ambiguous name | Stop CREATE for that name. Report batch findings together and get a revised batch before packaging a subset. |
| BOSS read unavailable or incomplete | Preserve the cause and use the declared FSM backup. If that evidence is also insufficient, report unknown. |
| Export/import process fails or times out | Record stage, environment, task, process/request ID, elapsed time, last status and next status check. Retrieve available sanitized process log and retain partial successes. |
| Payload or approval changes | Invalidate preview and fingerprints. Reconcile uncertain prior submission before requesting another import. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation or catalog_or_metadata_mismatch | Invalid input, wrong task, unsupported schema, stale routing | Resolve the exact field, task binding or artifact mismatch |
| auth_authz or transport_environment | Missing role or scope, network or service failure | Let the owning client apply its bounded read policy, then select the declared fallback where applicable |
| fusion_api, process_failed or process_timeout | Server rejection, failed job, uncertain completion | Persist redacted status/log, reconcile and use the original job for follow-up |
| artifact_persistence or approval_blocker | Required evidence cannot be saved or approved bytes differ | Repair the project artifact or renew Data Loader approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Exact target, names, allocation groups in order, effective detail type/tax/rounding, freeze consequences, defaults, DFFs, duplicate source and time, row counts and candidate digest |
| Concurrency | RODS can lag, and FSM alternate-key import may merge. Refresh stale evidence when target state changes. No pre-read provides atomic create-only semantics. |
| Completion | Terminal successful import and matching fresh target readback for each hierarchy. Count discrepancies, changed values or failed compilation leave verification incomplete. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown duplicate result or existing name | No silent overwrite, unapproved update or inferred absence |
| Fault after submission | No blind resubmission, deletion, or compensating unfreeze |
| Evidence | No credential or sensitive source values in reusable guidance. Keep project audit records redacted. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.GATE | decision | 70 | execution_gate | ready->ARS.READY;blocked->ARS.ERROR | ARS.PACKAGE | stop | Return validated immutable candidate and evidence to Task Hook for preview and approval |
| ARS.ERROR | step | 80 | error_handler | handled->ARS.RETURN_ISSUES | none | stop | Persist classified issues and the safe resume stage |
| ARS.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Stop with actionable findings |
| ARS.READY | terminal | 100 | terminal | none | ARS.GATE | stop | Return validated task guidance to the owning Data Loader workflow |
