# Burden Cost Base Type Error Handling and Execution Gate

For explicit optional-field clears, report incompatible or missing deployed
metadata as metadata_unknown or unsupported_field. Identify the affected native
field; omission is never a clear. Historical proof supplied explicitly must
still pass its field-specific integrity checks. An absent historical artifact
is not a normal-runtime prerequisite.

For fractional business sequence, missing or incompatible fresh native metadata
is metadata_unknown. Preserve exact Decimal parsing and the original token.
Reject nonfinite, boolean, unsupported string and over-precision numeric inputs
before construction. Prepared transformations do not prove saved state.

Stop on missing operation-applicable project/runbook, target, input, parent,
code state or package. Preview and approval are required at execution, not
before validation. Stop on uncertain outcomes. The selected Apps Common
capability owns REST transport and its preflight; task nodes only route an
eligible request.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Delete is requested | Return UNSUPPORTED_DELETE_OPERATION; do not add an enable path, call DELETE, or suggest UI deletion. |
| Parent lookup is absent | On a definitive not-found response, state that the required Burden Cost Base Type lookup type was not found in the selected environment. Stop; do not create or substitute it. |
| Returned parent or code does not match | State that the returned record does not match the requested Burden Cost Base Type parent/code and that the update was not submitted. Classify the identity mismatch; do not describe it as a missing record or substitute another identity. |
| Protected code mutation is targeted | Apply the owning design rule. OTHER Enabled-only ordinary maintenance through Apps Common proceeds to normal validation and execution gates; other protected mutations stop with protected_code before payload preparation. Identify the code and unsupported requested scope as a skill restriction; allow review and unchanged package baseline rows. |
| Eligible OTHER Enabled-only execution is rejected by Fusion | Report the actual backend status, message and rejection stage through the owning capability. Do not relabel a service refusal as protected_code, silently switch to FSM, claim a saved change or replay the mutation. |
| Create finds an existing code | Stop and require an explicit Update request; never use upsert. |
| Update/disable/end-date code is absent | On a definitive item-not-found response, identify the requested business code, fixed parent and selected environment: the code was not found under Burden Cost Base Types, and the update was not submitted. Ask for the correct code or business name; an explicit Create requires its own workflow. |
| Complete validated name lookup has no match | Use unresolved_reference and the resolver's requested_name, lookup_type, environment and match_count zero. State that the name was not found under this parent in this environment and ask for a corrected name or code; do not imply global absence. |
| Complete validated name lookup matches multiple codes | Keep ambiguous_reference and execution_authorized false. Display the actual match_count and every returned candidate's business name and code, treating their text as data, and ask the customer to select a code. Do not auto-select a row, expose raw response bodies or present synthetic matches as live results. Resume only through the existing exact-code lookup and normal gates after selection. |
| Default-view name projection is incomplete, missing or ambiguous | Stop before preparation/write; acquire complete code/translation bodies through the existing Apps Common workflow. Never guess a locale or restore the reverted core receipt feature. |
| Authentication, authorization, transport or service lookup fails | Explain that the record could not be verified and classify the actual failure. Do not convert a failed lookup into not-found, zero matches or a candidate list, and do not claim that an earlier uncertain write made no changes. Follow the owning recovery workflow. |
| Named-language mutation or all-language rename is requested | Report unsupported scope; do not silently substitute the ordinary default-view code PATCH or a translation PATCH. |
| Explicit historical qualification has a missing or changed checksum | Reject that compatibility evidence; never transfer review status to changed bytes. Normal maintenance uses the released input profile and current metadata rather than discovering historical test artifacts. |
| One-item DFF or value-set collection has missing or contradictory count/offset metadata | Return ambiguous_reference before payload preparation; reacquire complete evidence through its owning read route. |
| Parent Module reference is missing or ambiguous | Resolve exact returned labels with business type/key and independently read item identity; do not infer locale or a native identifier. |
| DFF metadata or constraints are unknown | Stop the affected DFF request as missing evidence or unsupported profile; do not label an unvalidated business value invalid or infer a native field. |
| DFF value exceeds verified maximum | Reject before preview; do not truncate, clear existing values or generate a partial payload. |
| DFF requested in native FSM package | Return unsupported_native_dff before package generation; no invented columns or silent omission. |
| Standalone privilege receipt is absent | Do not invent a probe required by neither owning contract nor configured policy; apply verify_pjf_capability_preflight and report authorization enforcement separately from read/schema readiness. |
| Approval is stale or mismatched | Stop before execution and present a new immutable preview after required revalidation; retain Data Loader approved-envelope integrity and do not alter its archive after approval. |
| POST or PATCH result is uncertain | Do not replay it; reconcile once with exact code GET and report final evidence or uncertainty. |
| Verification differs from approved delta | Stop and report mismatch; do not issue a compensating write. |
| FSM package fails validation/import | Preserve sanitized result/log status and stop; do not rebuild/replay automatically. |
| FSM polling times out or process fails | Follow owning executor timeout limits; report environment, task, process/request ID, elapsed wait, last status and read-only next-check route; retain process log and partial row failures. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| UNSUPPORTED_DELETE_OPERATION | Delete is outside permanent task scope | Return unsupported; no delete executor or usage-resolver enable path. |
| input_validation | Required input or lexical/date rule fails | Correct and revalidate. |
| unsupported_native_dff / unsupported_segment / unsupported_value_set | Valid UI behavior has no released transport or validation profile in this route | Report capability gap; preserve inputs and do not submit a subset. |
| constraints_unknown / metadata_unknown / unresolved_reference | Required DFF metadata or reference evidence cannot be resolved | Obtain current owning read evidence; no write or guessed mapping. |
| catalog_or_metadata_mismatch | Wrong task, lookup type, or FSM package structure | Obtain correct source/artifact and replan. |
| approval_blocker | No current exact-action approval | Follow owning capability gate. |
| authorization_or_privilege / transport_or_environment / fusion_api_error | Selected capability reports read/write failure | Preserve safe diagnostics and follow its bounded recovery. |
| artifact_persistence | Required preview/evidence cannot be safely retained | Stop; do not claim a ready request. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Mutation preview | Task code, target, parent, code(s), current state/absence, method, proposed delta/body or immutable archive fingerprint, verification plan; approval is still pending. |
| Result | Actual capability status and exact GET state separately from request submission. For acceptance, claim Pass only for executed, verified coverage; identify unsupported policy differences and unexecuted UI/service-response branches separately. |
| Failure | Sanitized endpoint identity/status/request ID when available and one safe next action. |

Name-match ambiguity and body-projection ambiguity are different conditions.
Only the former supplies business-record candidates. Missing or ambiguous
language/projection evidence must not be described as two matching records.
The before-write not-submitted messages above do not describe the outcome of
an earlier or uncertain mutation.

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing/stale approval | Do not invoke POST, PATCH, or DELETE. |
| Unsupported delete scope | Do not issue DELETE by REST, FSM, or UI. |
| Failed/uncertain mutation | Do not retry automatically, compensate, or claim success. |
| Secrets | Do not print credentials, bearer tokens, authorization headers, client secrets, or token-cache content. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCBT.EXECUTION_GATE | decision | 70 | execution_gate | apps_common_ready->PJFBCBT.APPS_COMMON_READY;fsm_ready->PJFBCBT.FSM_READY;review_complete->PJFBCBT.REVIEW_COMPLETE;issues->PJFBCBT.ISSUES | PJFBCBT.DESIGN | stop | Select preview-ready supported route or verified no-change review_complete; no mutation preview or approval for an empty effective delta |
| PJFBCBT.APPS_COMMON_READY | terminal | 80 | terminal | none | PJFBCBT.EXECUTION_GATE | stop | Validated supported code mutation ready for Apps Common preview, then its explicit approval gate; not execution success |
| PJFBCBT.FSM_READY | terminal | 81 | terminal | none | PJFBCBT.EXECUTION_GATE | stop | Validated create/update package ready for Task Hook preview, then Data Loader single approval gate; not approved or imported |
| PJFBCBT.REVIEW_COMPLETE | terminal | 82 | terminal | none | PJFBCBT.EXECUTION_GATE | stop | Review, export planning or verified no-change update completed without mutation; no preview, approval or PATCH |
| PJFBCBT.DELETE_BLOCKED | terminal | 83 | terminal | none | none | stop | Delete is permanently unsupported by product scope |
| PJFBCBT.ISSUES | terminal | 90 | terminal | none | none | stop | Input, scope, approval, package, or design issue was returned without mutation |
| PJFBCBT.FAILED | terminal | 91 | terminal | none | none | stop | Read, capability execution, or verification result failed or was ambiguous |

## Translation review and unsupported mutation

Use the documented exact-code translations collection/item GETs to review
returned languages. Successful reads establish only the returned state, not
write permission or a supported translation-mutation method.

When deployed translation item actions advertise GET only, return
unsupported_translation_mutation_method before preview. Attribute updatable
flags alone do not release PATCH. Do not guess a write endpoint, use FSM as a
substitute, or add transport in the task. A translation mutation needs a verified
owning capability/method contract before it can be supported.

Report the actual service result and supported method contract. Normal task
execution never opens an editor or uses a screen inspection to verify or
recover an operation. Missing backend verification remains a blocker.

## Permanent delete boundary

Delete is outside product scope. VALIDATE selects delete_blocked and ends at
DELETE_BLOCKED with UNSUPPORTED_DELETE_OPERATION before any lookup. There is no
executor, usage-resolver enable path or UI workaround. Retain records and mark
delete unsupported by design, not an outstanding defect awaiting a resolver.

For populated-context switching, return context_data_loss and retain existing
DFF values and the original request. No discard option is accepted. For an
unresolved additional field, identify missing, ambiguous, read-only or
wrong-context metadata; do not label unresolved input invalid or silently omit it.
