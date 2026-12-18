# Manage Subledger Accounting Options Error Handling

## Read-Only HTTP 500 Retry Policy

Treat HTTP 500 from a declared reference GET, including describe, collection,
finder and pagination requests, as potentially transient. The lookup runner
re-invokes the shared core REST client for the identical request up to three
additional times: four attempts total, waiting 2, 4 and 8 seconds before the
respective retries. Keep the environment, endpoint, query, headers and identity
scope unchanged. This is task-level orchestration; it does not change the core
client's global retry behavior.

Stop retrying as soon as a response succeeds, validate its expected JSON shape
and lookup semantics, and continue normally when those checks pass. A recovered
500 is diagnostic information, not a validation blocker. For pagination, retain
successful pages, retry only the failing page and count its successful response
once. Do not restart the entire collection or reset the attempt budget when
handing an exhausted request to error handling.

Record the attempt count, sanitized status sequence and recovery or exhaustion.
After four failed attempts, report a service-unavailable evidence gap only for
checks that still need the read; continue independent checks and use existing
authorized evidence when it fully supplies the required facts. Do not mark an
unverified fact as valid or treat failed reads as zero matches. If another status
or an invalid successful response occurs, use its own error policy rather than
continuing the HTTP 500 retry loop. Honor the active workflow's overall deadline.

HTTP 500 does not trigger OAuth renewal. Existing core authentication handling
remains authoritative for 401/403. This policy applies only to declared read-only
GETs; it does not retry FSM exports/import initiation, uploads, POST, PATCH,
DELETE, ESS submission or other mutating operations.

## Error Situations

| Situation | What Should Happen |
|---|---|
| FSM specification, task identity, CSV support, or package structure does not match | Stop before upload; identify the mismatched contract and obtain a compatible target template through the owning export route |
| Export application scope is absent, unsupported or mismatched | Stop before dispatch or reject the returned package. Require the canonical application criterion; never use a broad export or retry a POST with guessed scope. A template-only scoping limitation does not authorize another unfiltered route |
| UI editability/visibility or a separate UI-only account-type receipt is absent | Do not prompt for a UI check or block an otherwise supported FSM change on UI rendering. Use automatic FSM/reference evidence; report only genuinely missing technical business facts |
| An explicit blank fails mandatory/nullability, pair or transition validation | Report the specific final-state error before core approval; preserve clear intent. Do not default it, drop its column, convert it to zero/N/false or ask the operator to verify UI behavior |
| Ledger or application is unresolved | Stop on the exact portable key. The FSM migrator can remove unresolved rows and attach row errors; never equate absence of a thrown exception with success |
| Journal category or application/entity/event-class identity is invalid | Report the object, portable row key, and missing dependency without substituting a display label or another application's row |
| Source domain accepts a value that UI context excludes | Apply the context-sensitive preflight gate; report the application/ledger restriction instead of relying on a generic lookup validator |
| Supporting-reference transition is rejected | Preserve the current state and report the target restriction. Do not activate an internal override or bypass the FSM entity validator |
| Capture-event validation fails | Distinguish the primary-ledger invariant from the secondary-ledger valuation prerequisite; review only the proposed change and target state |
| Error-limit or processing validation fails | Report the final-state conflict, required numeric constraint, and owning object; do not reset to a sample/default count |
| Authentication or privilege failure | Follow the owning core executor's auth policy; refresh a cache-managed token at most once when permitted, then stop on a repeated rejection |
| A declared reference GET returns HTTP 500 | Apply the Read-Only HTTP 500 Retry Policy within the lookup node before reporting a blocker; a recovered read proceeds through normal response and evidence checks |
| Describe succeeds but a required data query remains unavailable after permitted retries | Report the failing read, attempt count and sanitized status sequence as an unresolved service/evidence gap, not missing setup. Retain successful evidence separately; do not claim the failed identity or type check passed or switch to an undeclared endpoint |
| Core accepts import initiation | Return core's complete Data Load In Progress report and stop. Retain accepted identifiers and target context for a later explicit request; do not poll, retrieve logs, export verification data or claim semantic success |
| Later requested status is pending or unknown | Return core's status for the accepted import and stop without continued polling, semantic readback or resubmission |
| Later requested status is failed or partial | Return core's diagnostics, completed-object evidence and errors, then stop. The reviewed migrator commits per object, so a later rollback does not prove earlier objects were undone. Any subsequent reconciliation or new submission needs its own requested workflow; do not start it automatically |
| Later requested status check times out | Stop at the owning executor's configured deadline; report environment, task, operation, ProcessId or requestId, last status, elapsed wait, and safe status-check path in the permitted diagnostic record |
| Post-import values differ | Return verification failure with requested versus observed differences, including null-versus-derived distinctions; do not automatically reimport |
| Artifact cannot be persisted safely | Stop before losing auditability or overwriting unrelated data; use project-approved paths and never store secrets or customer exports in tracked skill files |
| User supplies a UI label such as Up or Change sign | Resolve automatically through the declared domain policy. Do not reject it as a code error or ask for its technical mapping |
| Generic domain read is denied, missing or unavailable | Retain its actual failure and follow only the explicit UI Value Resolution source-contract policy. Distinguish normalization from target validation; never change lookup security, silently pick a different view or claim tenant evidence was retrieved |
| Known target evidence contradicts a source mapping or shows a disabled/effectively invalid value | Block the affected value as catalog_or_metadata_mismatch or input_validation as appropriate; no source fallback over a positive target restriction |
| Source-compatible native metadata lacks EO ranges or label lists | Use reviewed source constraints and domain policy; do not invent a target metadata lookup or ask the operator to supply schema details |
| Essential capability has no supported producer on the target | Return failure_class catalog_or_metadata_mismatch and reason_code capability_not_exposed with the requested control, missing fact, support owner and resumable next action. Conditional primary-amount/history limits do not block unrelated supported controls |
| Formatted number has unknown locale or malformed grouping | Ask for the intended business number/locale when ambiguous; reject malformed input before preview. Never guess from timezone/currency or strip punctuation blindly |
| Stop-at-error input is incomplete or contradictory | Ask only for a missing desired error limit; report contradictory Yes/blank or No/nonblank pairs without a load-approval question |

## Error Classifications

A requested nonblank TAD assignment with canonical numeric ApplicationId > 30000
returns failure_class input_validation with reason_code
fah_tad_assignment_not_allowed. Missing/invalid/ambiguous or conflicting
application identity blocks assignment as catalog_or_metadata_mismatch; do not
require a separate FAH classification lookup for a resolved ID. Do not
retry through another route or request approval to bypass this policy; paired
clears and unrelated changes retain their normal validation paths.

Throughout this task's guidance, capability_not_exposed is a reason_code, not
a failure_class. Map it to failure_class catalog_or_metadata_mismatch in every
returned or persisted diagnostic. Preserve the affected control, missing fact,
support owner and resumable next action; block only the affected operation.

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing keys, duplicate rows, conflicting intent, invalid values, or malformed ZIP | Correct inputs and revalidate |
| catalog_or_metadata_mismatch | Unsupported task flags, fields, layout, application/release behavior, or an essential conditional fact with no supported producer | Obtain target-compatible catalog/specification evidence; include reason_code capability_not_exposed for the missing-producer case |
| auth_expired_or_invalid | Authentication rejected | Use the selected core authentication policy |
| authorization_or_privilege | Missing permission or ledger access | Resolve access through the owning workflow |
| transport_or_environment | Network or target identity failure | Verify target and reconcile uncertain operations |
| fusion_api_error | Core's FSM transport returns an API error, or a declared REST reference read remains failed after its applicable retry policy | Preserve sanitized status and service diagnostics; a failed read supplies no absence or classification evidence |
| process_timeout | FSM job remains nonterminal at the deadline | Check existing job status before considering another submission |
| process_failed | Failed, completed-with-errors, or partial object load | Retrieve core FSM ProcessLog and reconcile successes |
| artifact_persistence | Invalid destination or failed write | Restore safe project persistence before continuing |
| approval_blocker | Missing approval, stale preview, unsupported retry, or destructive change | Return to core's current workflow and preview workflow |

## Disclosure Rules

Never expose an application ID when reporting a blocker to the user. This
includes numeric identifiers, the technical field name, classification
thresholds, and raw diagnostic/code excerpts containing those details. Use the
application's business display name when needed. Internal identity resolution
and validation remain unchanged; sanitize the presented message rather than
altering prepared source evidence or core's protected session.

For the TAD application-policy rejection, report: "TAD assignment is supported
only for seeded applications." Do not explain the internal classification
formula. If application identity cannot be resolved, report: "Unable to verify
the selected application. TAD assignment is supported only for seeded
applications." Do not claim that an unresolved application was proven to be FAH.
Apply this presentation rule to user-facing blocker summaries, report tables
and diagnostic excerpts; it takes precedence over showing technical keys below.

| Gate | What Must Be Shown |
|---|---|
| Validation | Task identity, failed rules, missing business evidence, affected business object/display name and safe next action; never expose application IDs or the internal classification threshold |
| Preview | Target, exact change scope, retained/null/cleared values, application/ledger effects, and material warnings through core's approval report |
| Completion | Submitted, loaded, failed, skipped, and verified scope distinguished; no success claim from initiation alone |
| Later verification | Explicit verification request, the exact accepted import and target, core-confirmed terminal success, and requested-versus-observed setup differences; status alone does not authorize an export |
| Persistence | Sanitized project result and allowed artifact references; core retains protected archive/preflight/preview/approval artifacts in permitted project paths under its lifecycle policy |
| UI normalization | Original business value, resolved canonical meaning and source_contract versus target_domain evidence basis in internal validation; user-facing errors name the control and business choice rather than demanding technical codes |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| FSM route or prerequisite is unavailable | No direct business REST write, SOAP invocation, browser save, or database update fallback |
| Unknown identity, label, default, date, or numeric bound | No guessed value or copied tenant example |
| Missing launch or event-class row | No incidental creation of dependencies or implicit ESS execution |
| Failed or uncertain import | No automatic mutating retry or assumption of transaction-wide rollback |
| Changed target evidence or source artifact after preview | No reuse of the old approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.CORE_GATE | decision | 60 | execution_gate | ready->MSAO.READY_FOR_CORE;blocked->MSAO.HANDLE_ERROR | MSAO.ENFORCE_DESIGN | stop | Require resolved checks, the selected FSM route and active core runbook binding; return preflight facts for core's own validation/approval without uploading or requiring a duplicate pillar approval |
| MSAO.READY_FOR_CORE | terminal | 70 | terminal | none | MSAO.CORE_GATE | continue | Return VALIDATED_FOR_CORE with validated scope and warnings; this is not import completion, approval, or post-import verification |
| MSAO.HANDLE_ERROR | step | 90 | error_handler | reported->MSAO.RETURN_ISSUES | none | stop | Classify a failed gate, missing evidence or executor failure without retrying a mutation. Apply Disclosure Rules: never expose application IDs or classification thresholds in user-facing blockers or diagnostic excerpts; report a TAD application-policy rejection as TAD assignment is supported only for seeded applications |
| MSAO.RETURN_ISSUES | terminal | 100 | terminal | none | MSAO.HANDLE_ERROR | stop | Return BLOCKED with affected business scope, failure class, missing business evidence and one safe next action under Disclosure Rules; no application IDs or internal classification threshold |
