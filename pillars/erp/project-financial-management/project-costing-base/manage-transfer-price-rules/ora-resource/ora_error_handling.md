# Transfer Price Rule Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/invalid input or scope | Identify the exact field/operation and stop before packaging or approval |
| Reference failure | Distinguish absent, ambiguous, incompatible, inactive and failed-read evidence; preserve current rules |
| Package/schema conflict | Stop; do not substitute a DAT, direct REST write, UI save or another loader |
| Accepted import | Retain returned request/process/content IDs and durable approval/artifact binding immediately; acceptance alone is not completion |
| Process timeout or lost response | Report target, task, original request/process ID, last state and elapsed wait; reconcile the same request before any separately approved retry |
| Terminal failure or partial result | Retain ProcessLog and row diagnostics, independently read every intended rule and compare the baseline; valid rows may persist despite invalid references in other rows |
| Terminal success | Independently initiate fresh current-rule export and compare every intended field plus unrelated baseline rows; missing/mismatched readback is not verified completion |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required/precision/date/enum failure | Correct input and restart validation |
| Catalog mismatch | Task, target, native header or member mismatch | Obtain the correct current template |
| Auth/authz | Permission or token failure | Use the core authentication policy; stop after its permitted retry |
| Transport/environment | Failed target/reference read | Restore access; do not infer absence |
| Fusion API/process failed | Returned validation or processing error | Retain actual diagnostics and reconcile persisted rows |
| Process timeout | No terminal result in declared polling window | Resume read-only status of the original process |
| Artifact persistence | Missing immutable artifact or durable receipt | Stop; reconcile before another submission |
| Approval blocker | Missing/mismatched exact-artifact approval at execution | Use the authoritative Data Loader approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target, operation create, exact new names, all ten fields, defaults, references, dates, native package and validation findings |
| Execution result | Accepted versus terminal versus independently verified, actual IDs, failed/persisted rows and safe resume stage |
| No-op | Exact existing rule and matching intended state; no submission |
| Diagnostics | Actual localized Fusion messages and redacted technical records; no credentials, tokens or private product research |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown earlier mutation | No automatic resubmission or duplicate creation |
| Changed target, input, package or mapping after preview | No reuse of approval for different bytes or context |
| Failed row within a batch | No claim of whole-batch rollback or whole-batch success without independent readback |
| Missing task/read contract | No invented adapter, guessed endpoint, UI fallback or readiness bypass |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.GATE | step | 60 | execution_gate | ready->PJFTPR.READY;issues->PJFTPR.ERROR | PJFTPR.DESIGN | stop | Exact normalized native artifact is ready for Data Loader preview; no upload is authorized by this node |
| PJFTPR.READY | terminal | 70 | terminal | none | PJFTPR.GATE | stop | Return VALIDATED; Data Loader still owns immutable preview, approval, submission and runtime verification |
| PJFTPR.NOOP | terminal | 75 | terminal | none | PJFTPR.REFERENCES | stop | Return ALREADY_CONFIGURED with matching current-state evidence and no submission |
| PJFTPR.ERROR | step | 80 | error_handler | blocked->PJFTPR.BLOCKED | none | stop | Disclose exact failed check and safe next action |
| PJFTPR.BLOCKED | terminal | 90 | terminal | none | PJFTPR.ERROR | stop | Return BLOCKED; no package submission or inferred business success |
