# Cash transaction type mapping error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| FND_CMN_INVALID_ATTRB_API_SERV | Disclose lookup membership rejection, affected field and corrected-input path; do not replace unknown codes by guessing. CODE-01. |
| CE_TRX_TYPE_MAPPING_UNIQUE | Disclose source uniqueness conflict and exact affected target; compare migration key separately. CODE-02. |
| Partial or unknown import outcome | Capture sanitized per-row/process outcome, preserve accepted request identity and reconcile current state; do not retry or announce atomic rollback. CODE-10 invokes partialFailureAllowed. |
| No/multiple reference matches or failed lookup | Stop candidate preparation and explain unresolved reference; no first-result selection. |
| Unsupported versus unresolved | Keep unqualified behavior unresolved; do not assert a product prohibition merely because evidence is absent. |
| Import handoff | Run Book obtains business-design confirmation; Data Loader owns immutable preview, candidate approval, submission and monitoring under the selected active contract. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Invalid shape, field, code or length | Correct business input and regenerate preview |
| Catalog mismatch | Wrong task, member, node or template | Obtain exact task artifacts |
| Auth/authz or transport/environment | Read or execution prerequisite fails | Stop and use routed onboarding/auth workflow |
| Fusion API/process failed or timeout | Accepted operation is unsuccessful or unknown | Retain request identity; use authorized status/reconciliation path |
| Approval blocker | Missing or stale design/candidate approval | Return to active approval gate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before handoff | Exact task, operation, intended target and changes, source gaps, reference readiness and preservation findings |
| After accepted attempt | Actual initiation/status and independently verified effects; distinguish acceptance from success |
| Failure | Sanitized evidence and one safe next action; no secrets or source export data |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Changed candidate or context | Reuse stale approval |
| Uncertain mutation | Automatically resubmit |
| Missing source semantics | Invent a CSV delete marker, PAYROLL category, direct write endpoint or arbitrary reference |
| Failure | Expose credentials or silently mutate inputs |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.HANDOFF | step | 60 | execution_gate | pass->CTTM.DONE;blocked->CTTM.STOP | CTTM.DESIGN | stop | Static design ready for governed handoff |
| CTTM.DONE | terminal | 70 | terminal | none | none | stop | Return validated design and safe Run Book/Data Loader next action; no import claimed |
| CTTM.STOP | terminal | 80 | terminal | none | none | stop | Return exact missing/failed boundary and safe next action |
