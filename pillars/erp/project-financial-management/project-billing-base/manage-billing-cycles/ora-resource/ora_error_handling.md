# Billing Cycle Errors and Handoff

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.BC.HANDOFF | terminal | 60 | terminal | none | PJB.BC.DESIGN | stop | Return validated preparation or qualified workflow handoff; never claim saved business state |
| PJB.BC.ERROR | step | 70 | error_handler | reported->PJB.BC.STOP | none | stop | Any missing input, scope, reference, qualification, contract or workflow failure |
| PJB.BC.STOP | terminal | 80 | terminal | none | PJB.BC.ERROR | stop | Return blocked, unsupported, failed or missing state with one safe next action |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Duplicate Name | For a collision reported by read_billing_cycle_collision_inventory, preserve the target and report: A billing cycle with this name already exists. Enter a unique name. Do not convert create into update. Do not report a case-only custom-name difference as a duplicate |
| Missing days/date/weekday | Preserve the applicable task validation: You must enter the number of days in the billing cycle.; You must enter a valid date for the billing cycle.; You must enter a day of the week. Retain actual localized messages and do not promise a universal first-error order |
| Range/date/required-field failure | Identify field, requested value category and permitted range from input validation; retain the actual safe target message. No rounding, truncation or committed change is expected from a failed preparation check |
| ALWAYS_ELIGIBLE with non-null slots | Reject: No billing values are allowed for the billing cycle of type ALWAYS_ELIGIBLE. Do not silently clear a supplied request |
| Used-cycle removal | Report: You can't delete this billing cycle because it's attached to a bill plan. No implicit plan reassignment or deletion |
| Unsupported translation request | Return unsupported for non-English maintenance or explicit native translation rows. Preserve the request and explain English-only scope; never silently discard rows, translate text or substitute another integration |
| Unsupported mutation or implicit intent | Reject seeded updates, rename, deletion, From Date clears, ambiguous/unrequested Description clears, ambiguous/unrequested To Date clears, implicit upsert and unsupported fields before handoff. Every row needs explicit create/update intent; separate mixed intents into operation-specific artifacts without silently dropping rows |
| Ambiguous To Date or intent mismatch | Ask whether to preserve or explicitly clear an unqualified blank To Date and stop preparation for that row. Reject conflicting intent or a native empty EndDateActive cell without its explicit clear intent; never infer a clear from a shared header. A rejected combined request must not become a partial update |
| Incomplete collision coverage | Block create unless the maintained seed catalogue plus complete fresh unfiltered FSM export and batch matching pass. Export zero-match alone is insufficient; no controlled-test, random Name or approval bypass |
| Seeded update | Reject before mutation even if the seed appears in export or all requested values are unchanged; preserve original state. Known seeded-origin evidence overrides a catalogue-negative name |
| Missing or ambiguous update | Stop; never use a near match, silently choose a parent, rename or create instead |
| Eligible unchanged update | Return no_change without import only after exact identity, seed eligibility and requested-field validation |
| Reference failed or denied | Hold; a failed read is not absence. Use the declared owner to resolve authentication/privilege/transport issues |
| Accepted import or uncertain response | Acceptance is not verified state. Preserve original IDs and artifact binding through the core workflow; no automatic resubmission. Reconcile the original request before any separately approved correction |
| Partial errors | Preserve successes and an errors array. Row-error collection and attempted row undo do not establish whole-batch rollback. The inspected task commit path does not gate commit on an error-free result; other rows may persist. Stop and reconcile every requested parent/language row, row/processing diagnostics and preserved fields before a separately approved correction. Never replay the entire batch automatically |
| Process timeout | Stop at the owning workflow's limit. Report task/environment/operation, process or request ID, last status, elapsed wait and safe next-check path. A new check/retry follows that owner's approval policy |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing identity, field, malformed value/date/package or unsupported intent | Correct the requested inputs before any side effect |
| catalog_or_metadata_mismatch | Wrong task, unsupported flags, schema/parent-link mismatch or ambiguous resource | Resolve exact catalog/native identity; no guessed substitute |
| auth_expired_or_invalid | Managed cached token rejected | Owning authentication workflow may refresh once under its declared policy |
| authorization_or_privilege | Missing access or repeated denial | Stop for privilege/target diagnosis; do not switch endpoints to bypass it |
| transport_or_environment | Network or selected-environment failure | Preserve diagnostics; only known recoverable reads may use bounded owner retries |
| fusion_api_error | Fusion validation or API error | Retain safe status/message/ECID when available and identify the affected operation |
| process_timeout | Owner polling limit reached | Stop; preserve original process identity for an authorized later check |
| process_failed | Terminal failed job or partial error state | Retrieve supported status/ProcessLog through the owner and reconcile partial state |
| artifact_persistence | Output, diagnostic or project path cannot be safely persisted | Stop affected handoff, preserve known state and explain intended destination |
| approval_blocker | Qualification, exact execution approval, active Run Book or immutable preview binding unavailable | Hold execution; no fallback integration or imported private helper |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation result | Exact task/target, operation, completed pre-import rule path, per-check observed facts/evidence, supported/held rows, missing facts and safe next action. Retain verification_plan separately; current-run post_import_verification is not_executed. A passed Task Hook resource covers applicable pre-import checks only |
| Core load preview | Use core.data-loader's current verbatim report and retained preflight/Task Hook preview approval contract. Validate the final immutable artifact before approval; submission verifies the approved envelopes and artifact without repeating business validation. This task never creates a second approval protocol |
| Verification | Separate accepted, terminal, independently verified, no-op, partial, failed and not-run outcomes. Store durable sanitized results and token usage under the selected project |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing route or baseline | No invented direct billing-cycle REST resource, task-local transport, SOAP call, browser fallback or neighboring-task package |
| Core integration | Do not import or invoke private framework Python functions. Delegate through supported skill workflows/Codex directives and documented public CLI entry points only |
| Credentials and diagnostics | Never persist tokens, secrets, private keys, credential-bearing URLs or caches in the repository/project. Keep development research outside reusable resources |
| Changed artifact or approval context | A missing/changed approved artifact, mismatched environment/Run Book context or invalid approval envelope requires fresh owner validation and approval. Original source edits do not alter an intact approved artifact. Do not reopen sources, rebuild the artifact, repeat lookups or rerun Task Hook during approved-preflight submission; never reconstruct an envelope |
| Future results as preview evidence | Never assert import acceptance, terminal success, readback or preserved-after-state before those stages execute. Missing required pre-import evidence blocks; a future verification plan does not replace it. Missing future readback alone is not a pre-import failure |
| Testing | No configuration test, cleanup or deletion is authorized by rule compilation or this skill's presence |
