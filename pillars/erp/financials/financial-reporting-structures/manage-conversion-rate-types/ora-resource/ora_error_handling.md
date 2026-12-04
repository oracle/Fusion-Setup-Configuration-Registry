# Manage Conversion Rate Types execution gate and errors

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
REST Evidence!A6:D11, Experiments!A6:D13 and FSCR Decision!A13:C17. Retain the
task's existing error contracts and distinguish prior qualification from the
outcome of the current run.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.GATE | step | 60 | execution_gate | ready->CRT.DONE;blocked->CRT.ISSUES | CRT.DESIGN | stop | Task rules passed; return eligibility to the invoking validator, not permission to submit |
| CRT.DONE | terminal | 70 | terminal | none | CRT.GATE | stop | Return validated eligibility to the caller; no mutation |
| CRT.ISSUES | terminal | 90 | terminal | none | none | stop | Any failed rule or unresolved requirement |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Pre-import gate | Require original target/task metadata, captured row validation, complete lookup receipts, scoped immutable import artifact and active matching project Run Book. Return VALIDATED or ALREADY_EXISTS to the caller. core.data-loader owns preview and approval; CRT.DONE here does not mean Fusion setup was created |
| Duplicate name | Disclose exact name and existing-state conflict. GL_DUP_USER_CONVERSION_TYPE or unique-name errors require reconciliation; do not rename or replay automatically |
| Currency/pivot rejection | Preserve GL_CRM_INVALID_CURR_CODE, GL_CRM_STP_SAME_PIVOT_CONTRA or GL_CRM_STP_DUP_CONTRA_CURRENCY when returned; map to affected parent/contra and refresh declared evidence |
| Invalid flag | Preserve GL_CRM_INVLD_SECRTY_FLAG, GL_CRM_INVLD_ENFRC_INVRSE, GL_CRM_INVLD_USR_OVRD_FLG or GL_CRM_INVLD_ENBL_CRS_RAT and the offending field, without sensitive payloads |
| Auth or permission failure | Use core authentication's permitted one refresh for a safe read. A write rejection is not permission to resubmit or switch to UI/DB |
| HTTP 500 or malformed read response | Record status, operation, safe server text and time. No-match is not established. Stop the affected lookup; no speculative endpoint fallback |
| Import partial/failed/unknown | Persist process status and ProcessLog where available, original ZIP hash and confirmed results. Reconcile through read-only status and a post-import task export before considering an approved retry |
| Polling timeout | Report target, task, process/request ID, elapsed wait and last status; stop submission work and retain next-check command. Never start a replacement import |
| Verification mismatch | Compare actual parent flags/pivot/description and contra membership to the expected state. Mark PARTIAL or FAILED and retain differences even when the import job said success |
| Historical experiment result | Prior successful create, additive update or deliberate replay does not authorize retrying a current uncertain write. Normal identical requests remain no-ops. Negative prompt review is not a live server-rejection result |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid field, duplicate batch name or unsupported operation | Correct input before a new preview |
| catalog mismatch | Wrong task, CSV flags, member/header/XML contract or task context | Resolve catalog/template mismatch; do not hand-build metadata |
| auth/authz | Token or privilege failure | Resolve through selected core auth workflow |
| transport/environment | Connection, TLS, wrong origin or service unavailable | Preserve evidence; safe read recheck only after cause is understood |
| Fusion API | Non-success response or invalid response shape | Record sanitized response and stop |
| process timeout | Deadline reached with nonterminal status | Continue checking the same process only |
| process failed | Import/ESS rejected or returned partial failures | Read ProcessLog and reconcile actual setup |
| artifact persistence | Cannot safely read/write/register current project artifacts | Stop before any submission |
| approval blocker | Missing current loader approval, invalid approval envelope or inactive binding | Resume the declared gate; no alternate client |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Exact task, per-record result, resolved currencies, defaults applied, blockers and warnings |
| Loader preview | Display core.data-loader's returned preview unchanged; retain target, identity and immutable source details in the retained preview and approval evidence |
| Completion | Distinguish validated, submitted, process completed and verified. Report created/updated/already-existing counts only from evidence; no silent partial success |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing baseline, failed lookup or unresolved state | No guessing from example data, another tenant, UI or database |
| Unknown prior write outcome | No automatic POST/import replay, cleanup deletion or replacement object |
| Sensitive authentication material | No credentials, tokens, private keys or token-cache content in repository artifacts or output |
