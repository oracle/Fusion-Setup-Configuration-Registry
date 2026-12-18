# Manage Period Profiles: Error Handling and Execution Gate

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business input during collection | Ask for the exact missing value, including number of groups, counts and current group if unspecified. Do not invent grouping or report an unavailable execution provider |
| Template/baseline not yet acquired | Present exact task template/data export requests and obtain owning approvals, then acquire both through shared.setup-export.task-level-export. Waiting for export approval is an approval blocker, not an unavailable workflow |
| Task Hook plan not yet available during preparation | Expected: finish local preparation and owning core preflight, then resolve Task Hook data-load. Never require the user to supply a session |
| Core preflight or Task Hook plan resolution fails | Record the failing declared phase, redacted error and known IDs. A missing final ZIP, digest or selected plan blocks evaluation; no alternate importer or fabricated core output |
| Missing/invalid export qualification or unevaluated graph node | Stop before preview. Record the failed node/resolver and evidence finding; recover genuine download-log/current-use evidence through the owning workflow. Expired or changed qualification at matching approval cancels before upload; qualify fresh and obtain a fresh validation/preview/approval. Never replace missing evidence with a pass flag |
| Invalid profile in a bulk request | Report PROFILE_index with its field/check code; collect independent profile findings where supported and mark dependent checks not assessed. Block the entire local package/preview; do not write a partial ZIP or skip that profile. Server batch failures require per-profile reconciliation, not an assumed rollback |
| Input, date, name, count or language invalid | Stop before preparation and identify exact offending field; preserve actual Oracle messages separately from FSCR preparation wording. |
| Acquired export invalid or declared acquisition/readback fails | Block the affected phase with the exact error or invalid evidence and the declared next action. A failed read is not absence; a file not yet acquired follows the acquisition step above. Independent readback is required only at the later explicitly requested verification phase |
| Import fails or has an uncertain result | Treat persistence as potentially partial. Independently read header, every group and translation through the selected workflow. Reconcile before recovery; no automatic replay or assumption of rollback |
| Timeout or lost response | Retain through the owning workflow the environment, task, operation, known ProcessId/request ID, last status, elapsed wait and next-check path. Resume/status-check same request; unknown identity requires reconciliation. |
| Retained preflight/artifact failure | Stop further side effects; reconcile any known accepted request; do not silently generate another package. |
| Already matches | Return verified no-op only after exact full-state comparison; not a claimed changed-state pass. |

Before classifying an export outcome as indeterminate, reconcile the approved invocation with existing project exports and the owning exporter log. Validate/reuse an already downloaded matching artifact or resume a known process through its result helper. Missing terminal output alone does not authorize a new export. Preserve redacted command/exit diagnostics when no usable evidence is found.

## Calendar Lookup Diagnostics

These are FSCR codes, not Oracle message codes. Preserve supplied calendar text. Consolidate shared failures across affected profiles; dependent checks are Not assessed. A failed lookup never means invalid customer data.

| Situation | What Should Happen |
|---|---|
| CALENDAR_CHOICE_REQUIRED | Calendar choice is missing; ask the user for the business selection before preparation |
| CALENDAR_LOOKUP_UNAVAILABLE | Calendar service/read failed; implementation owner diagnoses the core lookup route, authentication or access. User action: none; stop dependent preparation, no fallback |
| CALENDAR_LOOKUP_INCOMPLETE or CALENDAR_LOOKUP_AMBIGUOUS | Incomplete/malformed collection or duplicate code identity; implementation owner verifies scope, pagination and response contract. No absence or validity conclusion |
| CALENDAR_LOOKUP_TARGET_INVALID, CALENDAR_LOOKUP_TARGET_MISMATCH, CALENDAR_LOOKUP_TIME_INVALID or CALENDAR_LOOKUP_EXPIRED | Lookup evidence cannot establish the selected target/current-use scope. Implementation owner reacquires evidence and starts fresh preparation/validation; no automatic upload |
| CALENDAR_REFERENCE_NOT_FOUND | No exact code/meaning in a complete verified lookup. Implementation owner checks spelling and scope; offer returned business choices. Do not silently correct a typo |
| CALENDAR_REFERENCE_AMBIGUOUS | Several returned identities match. Implementation owner verifies scope and asks for an explicit code only if that is a genuinely missing business discriminator |
| CALENDAR_REFERENCE_INELIGIBLE | Exact identity exists but its code is excluded, it is disabled, or its inclusive active-date window excludes the current UTC day under the explicit FSCR policy; explain the failed check and returned choices |
| ASM_PROCESSRELEASE_REQUIRED, CURRENT_NATIVE_SCHEMA_MISMATCH, BASELINE_RELEASE_MISMATCH or READBACK_SCHEMA_MISMATCH | Native release is missing, or current artifacts disagree on release/schema. Stop before dependent preparation, approval or verification; obtain consistent current target artifacts and review any changed native schema. No fixed release allowlist |
| CALENDAR_CHOICE_CODE_MISMATCH | Supplied native code disagrees with the resolved business choice; preserve choice and correct package before fresh validation |

## Source Language Diagnostics

These are FSCR diagnostics. The default is an explicit FSCR policy, not an Oracle FSM default.

| Situation | What Should Happen |
|---|---|
| SOURCE_LANGUAGE_CHOICE_REQUIRED or SOURCE_LANGUAGE_AMBIGUOUS | Verified catalog has no single base language, or explicit label matches several identities. Ask a business-language question using returned choices; never select the first row or another fallback |
| SOURCE_LANGUAGE_CHOICE_INVALID, SOURCE_LANGUAGE_NOT_FOUND or SOURCE_LANGUAGE_NOT_INSTALLED | Explain the invalid explicit choice and offer verified business labels. Do not replace it with the base language |
| LANGUAGE_LOOKUP_UNAVAILABLE, INCOMPLETE, AMBIGUOUS, TARGET_INVALID, TARGET_MISMATCH, TIME_INVALID or EXPIRED | Implementation owner obtains complete fresh evidence through the declared route. Dependent default/label checks are Not assessed; no conclusion that customer language or descriptions are invalid |
| SOURCE_LANGUAGE_PAIR_NOT_DEMONSTRATED | Installed/base catalog membership does not establish the task import relationship. Retain the existing task-export pair requirement and report the evidence gap; do not label it uninstalled |
| SOURCE_LANGUAGE_RESOLUTION_CHANGED or FINAL_SOURCE_LANGUAGE_CHANGED | Stop before upload; correct evidence/request and prepare a new package/validation/preview. Never mutate the final archive |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Invalid supplied fields | Correct exact field before preparation |
| catalog mismatch | Task, eligibility, native member or header mismatch | Stop and acquire correct contract |
| auth/authz | Authentication or privilege failure | Use owning core policy; never treat as absence |
| transport/environment | Unavailable target or readback | Resolve target/access; preserve request identity |
| Fusion API | Service or row-level processing error | Retain sanitized response and partial state; reconcile |
| process timeout | Known operation has no terminal result | Resume known request; no duplicate submission |
| process failed | Terminal process failure | Retain ProcessLog/status and partial successes; reconcile |
| artifact persistence | Required preflight, final package or before-state cannot be retained | Stop and reconcile accepted effects |
| approval blocker | Required export approval pending/denied, import approval pending or held scope | For export present the exact target/task/request before acquisition; for import use core's later immutable preview and approval. Do not require a Data Loader preview before exporting |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before mutation | The owning Data Loader's internal immutable preview retains exact target, task, operation, grouping and preserved fields. Disclose sourceLanguages label/code, explicit or target-base origin and policy alongside its prescribed user-facing Markdown; preserve that Markdown verbatim. Task rules return before preview creation; preparation does not authorize an import. |
| Completion | Terminal result and row-error inspection plus independent comparison of exported Name, calendar, dates, classification, ordinary/boundary positions/counts/anchor flags and translations. Expected derived ranges are calculated consistency checks, not independently observed stored offsets. The downstream consumer checks its own calendar and availability. |
| Current readiness | Local preparation and shared export/readback use their declared workflows. A ready planner still requires fresh runtime evidence, valid the final immutable archive and owning core approval. Every create requires resolve_period_profile_calendar; usage lookup remains outside create scope. Updates, clearing and replacement are unsupported. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain mutation | No replay without idempotency or renewed explicit approval after reconciliation. |
| Declared capability actually missing, disabled or failed | No browser, direct REST, loader or import substitution. The prohibition does not prevent acquiring exports or starting the declared Data Loader preflight at their scheduled phases |
| Delete request | Refuse the operation. No human or CSV deletion execution route is selected by this create-only skill |
| Existing-profile end-date change | Refuse as an unsupported update. Optional EndDate on a new create is validated separately and never implies deletion |
| Cancellation | Do not claim a prior successful save was rolled back; cancel affects uncommitted changes. |
| Incomplete verification | Do not call an accepted request, completed export, schema-valid package a successful configuration change. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PP_GATE | step | 60 | execution_gate | passed->PP_READY;issues->PP_ERROR | PP_DESIGN | stop | Task Hook evaluation after core preflight and data-load plan resolution after prior rules passed with qualified evidence and the selected task binding; return findings before core preview; not an initial preparation prerequisite |
| PP_READY | terminal | 70 | terminal | none | PP_GATE | stop | Return runtime validation findings to the owning Data Loader workflow before preview; no mutation or business PASS implied |
| PP_ERROR | step | 90 | error_handler | recorded->RETURN_ISSUES | none | stop | Evaluated Task Hook runtime failure; collection and acquisition pending actions use their declared earlier phases |
| RETURN_ISSUES | terminal | 100 | terminal | none | PP_ERROR | stop | Return exact blockers, preserved state and one safe next action |

The owner supplies the final immutable archive and selected Task Hook plan after its core preflight. The task evaluator reads those exact archive bytes and qualified independent evidence, returns ordered rule results, and performs no preview, approval, network or upload operation. Use core Task Hook to build/approve/verify the actual preview and archive, and pass its returned taskValidationEnvelope unchanged to core's retained-preflight submission. Never manually create or modify approval/envelope outputs. Corrections require fresh validation and preview. Display core's prescribed Markdown unchanged and apply its authoritative approval workflow without another approval prompt.
