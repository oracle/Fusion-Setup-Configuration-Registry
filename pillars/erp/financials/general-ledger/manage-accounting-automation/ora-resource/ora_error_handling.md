# Manage Accounting Automation Errors and Handoff

The rules graph validates a proposed setup change. MAA.READY_FOR_IMPORT means
ready for the runbook's Data Loader workflow, never that an import occurred.
Data Loader owns submission; requested status/verification uses its core helpers.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.HANDOFF_GATE | step | 60 | execution_gate | ready->MAA.READY_FOR_IMPORT;issues->MAA.REPORT_ISSUES | MAA.ENFORCE_DESIGN | stop | All applicable checks passed; runbook has the immutable ZIP, expected delta and current environment identity |
| MAA.READY_FOR_IMPORT | terminal | 70 | terminal | none | MAA.HANDOFF_GATE | stop | Return validation readiness and artifact references to the runbook; no mutation is performed by this graph |
| MAA.REPORT_ISSUES | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | A declared issues transition occurs; collect the owning node's failure and safe next action |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return MISSING, UNSUPPORTED or FAILED with the complete blocker list; do not proceed to import |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Handoff gate | Require exact task/environment, applicable successful lookup evidence, empty duplicate report, one preserved singleton, valid five-file immutable ZIP and expected before/after comparison. Return readiness only. core.data-loader owns its preview-bound approval; do not ask for the same approval twice |
| Unknown category input | Return the seed LoV choices. Do not pass through unknown text, use a live secured category endpoint as fallback, translate meanings or substitute All |
| GL_AUTORUN_SETUP_NO_USER | Role-only rows under global User mode triggered this error. Stop, retain object log and compare global mode/recipient shape. Do not retry by switching the mode or manufacturing user children |
| Successful import but intended rows absent | Treat as process/result failure. The header-only-global experiment was a successful no-op. Reconcile singleton and logs before any new submission; status alone is insufficient |
| Zero global export rows | Stop before import. Source joins DEFAULT_NOTIFY_USER_ID to PER_USERS.USER_ID and can omit a null/unmatched user. This is a source-derived boundary; do not claim null-user target round-trip support |
| Blank global role did not clear it | Report unchanged internal-reference behavior; preserving global references is required. Do not use blank or omitted rows as a deletion mechanism |
| UCM upload succeeded but Data Loader initiation denied | Record confirmed upload and stage failure separately. HTTP 403 at initiation is an execution-access blocker, not invalid CSV. No blind upload/re-initiation and no UI/DB runtime fallback |
| Import failed or partially processed | Retrieve process/object status and ProcessLog through core Data Loader when available. Preserve verified successes and errors separately. Inspect a fresh verification export before choosing any recovery |
| Requested verification after import success | Runbook re-exports the same task in the same environment after core status helpers confirm processing success. Match each expected new business key and User child, nonblank generated WHO values, preserved baseline rows and all global values. Unexpected changes block a success claim. Accepted initiation alone returns without polling |
| Polling timeout or lost response | Stop using the owning service's bounded timeout and report stage, last status, elapsed wait and existing process reference. Resume status checking for that process; never start another import merely because polling timed out |
| Persistent read failure | Permit only the shared client's one cached-token refresh for 401/403. Stop on persistent auth/authz, contract mismatch or transport failure. Any write retry must follow core approval/idempotency policy |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Required values, CSV shape, recipient structure or category choice invalid | Ask for exact missing/corrected values; rebuild local preview only |
| catalog mismatch | Task identity, CSV flag, files, headers or source contract changed | Review the contract against authorized current evidence before preparing another package |
| auth/authz | Lookup, export, content upload or initiation access denied | Use core auth once when applicable; otherwise obtain the required service privilege through its owner |
| transport/environment | Wrong environment or unavailable service | Stop and resolve environment/transport without changing request intent |
| Fusion API | Fusion rejected request or reference resolution | Capture sanitized response/object messages and correct the identified input or service issue |
| process timeout | Terminal result not obtained within the owning service limit | Resume read-only status checks using the existing process reference |
| process failed | Import error, successful no-op, partial result or verification mismatch | Preserve evidence and verified effects; reconcile before proposing recovery |
| artifact persistence | Missing, unsafe, conflicting or unwritable project artifact | Stop before a mutation; fix storage without overwriting baseline evidence |
| approval blocker | Data Loader approval missing, stale or not bound to exact artifact/environment | Return to its preview/approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation handoff | Task code/name, terminal Rule ID, completed path, canonical business choices, mode, per-file proposed row counts, seeded LoV version, blockers, immutable artifact reference and safe next action |
| Execution result | Distinguish export, upload, initiation, import processing and setup verification. Report only observed side effects and the current stage; a validation-ready graph is not an end-to-end import pass |
| Durable evidence | Persist sanitized project diagnostics, run results, artifact fingerprints and token estimate through the owning services. Keep protected response data/IDs in their authorized export/core records, not in the task-node record. Never expose credentials, tokens or private keys |
| Research boundary | Early research verified CSV content through native FSM imports and FSCR re-exports on 27B and encountered Data Loader initiation denial. The later five-import FSCR suite succeeded as recorded in SKILL.md; Role-positive creation and new exclusions retain separate native-FSM evidence. Neither the earlier denial nor the later passes establish another target's access or authorize a runtime UI workaround |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Scope says setup additions | No Submit Automation Now, task UI Save/Save and Close, accounting business ESS scheduling, direct setup REST writes or DB writes |
| Missing or ambiguous evidence | No fabricated ID, default recipient, category, duplicate resolution, ledger completion or successful outcome |
| Uncertain mutation | No automatic replay, cross-environment retry or cleanup import. First reconcile through the declared status/read/export route |
| Reference snapshot mismatch | No claim that static seed values represent every customized/translated tenant. Require an explicit reference revision for unsupported values |
