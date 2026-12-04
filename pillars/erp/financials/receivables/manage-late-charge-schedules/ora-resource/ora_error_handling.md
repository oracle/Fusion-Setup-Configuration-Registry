# Manage Late Charge Schedules: failure handling

The active Run Book/Data Loader owns transport, immutable preview, approval, submission and retention. Task validation is offline. A validation-handoff terminal is not Fusion completion.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing context, unqualified lookup contract or absent current evidence | Return MISSING for affected work and name exact required evidence; root-only work does not inherit unrelated child/DFF prerequisites |
| Invalid input, unsafe identity, conflicting operation or candidate tamper | Reject atomically before candidate acceptance; no silent field correction or weaker validation |
| Uncertain mutation outcome | Keep outcome unknown; obtain supported status and fresh export before any new candidate; never retry automatically |
| Reported import success | Require fresh same-task/environment/release export and full requested-value/preservation reconciliation |
| Requested cleanup or key mutation | Retain explicit unsupported/unqualified operation boundary; no delete/cascade/rekey inference |
| Static checks or simulated export passes | Report only offline proof scope; never claim deployed parity, live persistence or maintenance qualification |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Handoff | Exact task, selected identities, requested effects, passed rules, applicable missing evidence and remaining source limitations |
| Reconciliation | Requested values, exact ancestor context, qualified unrelated-row preservation and opaque-row multiset preservation separately |
| Evidence | Approved workflow provenance and environment/release scope; nonempty supplied text alone is not authenticity verification |

No task-owned endpoint, browser import fallback, approval token, source authority, tenant value or cryptographic evidence-verification claim is introduced.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCS-CENTRAL-HANDOFF-GATE | decision | 60 | execution_gate | ready->LCS-VALIDATION-COMPLETE;missing->LCS-RETURN-MISSING;failed->LCS-HANDLE-ERROR | LCS-ENFORCE-DESIGN | stop | Only after all preceding task nodes are complete; central execution remains a separate governed workflow |
| LCS-HANDLE-ERROR | step | 70 | error_handler | reported->LCS-RETURN-ISSUES | none | stop | A declared validation/dependency/lookup/design/gate failure; preserve exact known versus unknown outcome |
| LCS-RETURN-MISSING | terminal | 80 | terminal | none | none | stop | Return MISSING for required context or source contract; no candidate or mutation |
| LCS-RETURN-ISSUES | terminal | 90 | terminal | none | LCS-HANDLE-ERROR | stop | Return FAILED or UNSUPPORTED with exact evidence; no automatic retry |
| LCS-VALIDATION-COMPLETE | terminal | 100 | terminal | none | LCS-CENTRAL-HANDOFF-GATE | stop | Return task-validation handoff only; do not report Fusion completion, execute writes or infer approval |
