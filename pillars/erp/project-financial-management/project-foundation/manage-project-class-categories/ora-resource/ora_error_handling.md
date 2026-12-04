# Project Class Category Errors and Handoff

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, reference or design failure | Return every affected category/code/set and actionable finding; block the whole proposed hierarchy before import |
| Unknown category or set at import | Preserve exact row errors and reported successful rows; a rejected code does not prove the category was rolled back |
| Partial processing | Category processing can commit before class-code processing. Reconcile every intended object and baseline before approving a corrective delta; do not assume atomic rollback |
| Stale state or approval | Stop before upload; refresh evidence, regenerate exact bytes and obtain approval through the owning workflow |
| Accepted or In Progress | Follow the owning polling contract; not completion |
| Failed, timeout, lost response or receipt persistence failure | Retain request/process/content IDs, last status/logs and elapsed time; resume/reconcile the original operation; no automatic submission or alternate route |
| Terminal success | Independently export the task again; verify exact category/codes/set memberships, explicit defaults, dates and unchanged baseline. A mismatch keeps business completion blocked |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target/project/task, create scope, all proposed rows, supplied/defaulted flags/dates, set resolutions, baseline preservation and final ZIP SHA-256 |
| Outcome | Terminal status, external IDs, per-object dispositions, row errors, independently verified values and preservation; distinguish passed, failed, blocked and not-run |
| Redaction | Never expose credentials, tokens/cache contents, private keys, complete base64 packages or sensitive tenant details in diagnostics/shareable files |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported route/surface | No direct category/code REST CRUD, FBDI, HDL, standalone ESS or UI fallback |
| Existing-row ambiguity | No upsert, deletion inference, omitted-child replacement, explicit-null clearing or create defaulting of persisted values |
| Unknown outcome | No second submission, renamed test object or retry before reconciliation and fresh authorization |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.HANDOFF | step | 70 | execution_gate | ready->PJFCC.FSM_READY;blocked->PJFCC.ERROR | PJFCC.DESIGN | stop | Return validated package requirements to normal Task Hook/Data Loader preview and approval; this node performs no import |
| PJFCC.FSM_READY | terminal | 80 | terminal | none | PJFCC.HANDOFF | stop | Create hierarchy ready for immutable preview; not approved, submitted or business-verified |
| PJFCC.ERROR | terminal | 90 | terminal | none | none | stop | Return blocked/failed findings and safe next action without mutation |
