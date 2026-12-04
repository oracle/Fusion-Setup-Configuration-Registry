# Collections Methods errors and execution gate

Run Book owns inputs and orchestration; core.data-loader owns processing, immutable preview, approval and all Fusion writes. These task rules do not authorize a direct service call. Source IDs resolve in ora_input_validation.md.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Known input/type/scope violation | Return the exact field/key and source-backed rule before preview; do not use Fusion failure to discover known negative-grace rules. |
| Unqualified reference resolution | Disclose exact field/context and missing receipt/route. Preserve other valid design work; do not substitute an undocumented API or pretend zero-match. |
| Auth or privilege error | Use selected onboarding/auth workflow and approved token storage; never embed credentials or tokens in this skill or project. |
| Import failure | Persist prescribed sanitized status and available ProcessLog; report partial success and errors separately; fresh export detects possible persisted changes. |
| Timeout or unknown outcome | Report environment, operation/task, process/request ID, last status and elapsed wait; use status-only recovery; never resubmit automatically. |
| Restoration | Use separately validated exact baseline-derived update and normal Run Book/Data Loader approval route; verify restoration with fresh export. Delete cleanup and blank clearing remain unqualified. |
| Run Book sync failure | Keep Fusion outcome and progress-sync outcome distinct; do not replay successful Fusion work to repair bookkeeping. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid business inputs or typed values | Bounded correction |
| catalog mismatch | Task, BO, metadata/header or catalog conflict | Refresh exact task evidence |
| auth/authz | Identity, token or privilege failure | Selected auth workflow |
| transport/environment | TLS, network or target availability failure | Retain diagnostic; no write replay |
| Fusion API | Application rejection or failed import | Collect status/log and fresh state |
| process timeout | Polling deadline reached | Status-only follow-up with original ID |
| process failed | Terminal job failure | Preserve log and partial persistence evidence |
| artifact persistence | Unsafe/missing/changed source or destination | Stop and repair artifact before submission |
| approval blocker | Absent/stale candidate approval or context binding | Normal Core preview/approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design | Exact environment, set, operation, per-question before/after, reference evidence, expected Methods and Preferences preservation, restoration/retention plan. |
| Candidate | Final filename, SHA-256, row counts, validation results and Core-produced task preview; business confirmation and candidate approval remain distinct. |
| Outcome | Submission acceptance, terminal Fusion result, persisted-state reconciliation and Run Book synchronization are separate statuses. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Failed validation or absent receipt | No approval request or submission while applicable checks block. |
| Uncertain mutation | No automatic retry, new import or silent cleanup. |
| Unsupported workflow | No browser upload, direct PreferenceService call or replacement of Core/Task Hook. |
| Completion claim | A valid archive, READY rule plan, successful HTTP call or accepted job is not proof of completed business setup. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMETH_GATE | step | 6 | execution_gate | success->CMETH_READY;failure->CMETH_ISSUES | CMETH_DESIGN | stop | All applicable task checks passed; hand off to current Core preview/approval, never submit here |
| CMETH_READY | terminal | 7 | terminal | none | CMETH_GATE | stop | Task validation ALL_GOOD; this does not claim an import or authorize a mutation |
| CMETH_ISSUES | terminal | 8 | terminal | none | none | stop | Return exact MISSING, UNSUPPORTED or FAILED findings and one safe next action |
