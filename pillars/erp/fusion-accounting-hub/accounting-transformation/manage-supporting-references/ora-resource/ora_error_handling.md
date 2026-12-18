# Supporting References Error Handling

Classify errors at the failed stage. Preserve sanitized diagnostics and partial
successes; do not change transport, metadata, ownership or payload to bypass a
rejection. Metadata/GET success is not mutation acceptance.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Supplemental formula-definition lookup is skipped, unavailable, empty, ambiguous or incomplete | Do not block an independently complete and eligible task-specific source-finder result solely for missing catalog metadata. Retain the lookup limitation and actual failure class when applicable; do not mark requested diagnostics successful. If required source identity, datatype or eligibility remains unproved, block that assignment under its resolver contract |
| Verified formula definition disagrees with the selected source tuple or supplied identifiers | Block selection and report the conflicting fields as catalog mismatch or input validation, as applicable. Do not ignore a confirmed conflict, overwrite the finder tuple or broaden the search |
| XLA_COMMON_INVALID_CODE | Report invalid code and require [A-Z0-9_]{1,30}; no silent rewrite |
| Generated name/code candidate is occupied before submission | Advance its numeric suffix and recheck complete global scope under the naming resolver. If preflight already retained an archive with the old values, invalidate it and repeat preflight, archive inspection and Task Hook validation/approval; never silently change an explicit field |
| XLA_COMMON_DUP_CODE / XLA_COMMON_DUP_NAME | Reconcile current REST identity and global collision evidence; report rejected parent. A server rejection is not permission to repeat submission with a new generated candidate. Do not retry with altered metadata or a guessed name |
| Invalid Boolean or dimension | Require REST Boolean types; no-balances dimension must be omitted/null, not false. Report XLA_DIM_ENBL_SR_NOBAL_ERR without coercing explicit intent |
| Parent deletion targets DimensionFlag true | Block before loader preparation. Report dimension-enabled deletion policy; do not disable dimension automatically or infer that no JERS usage permits deletion |
| Parent deletion finds an exact SR code/type in a JERS line | Block with matching JERS/line context. Do not remove the JERS assignment or force deletion automatically |
| Parent-delete dimension/JERS readiness is unknown | Block before payload/preview on missing/invalid dimension, unsupported metadata, denied/failed reads, missing child links, incomplete/non-advancing pages, known visibility restrictions or 300-second timeout. Report actual stage, failure class, checked coverage and next action; a failed read is not absence |
| XLA_TAB_INVALID_APPLICATION_ID / XLA_TAB_INVALID_TYPE_CODE | Re-resolve current application and exact typed SR source candidate; never guess IDs/types |
| XLA_AMB_MAX_SR_ASSIGNS or capacity failure | Report the 5 seeded + 25 customer / 30 total limits with existing seeded/customer counts, requested and projected counts, and remaining capacity. A preflight breach stops payload preparation upfront. A later server rejection may reflect concurrent changes; disclose it without automatic removal or retry |
| XLA_SR_MULTIPLE_SRC_CLASS / XLA_AB_SAME_APP_EVENT_CLASS | Reconcile exact parent/event scope; require explicit supported replacement intent instead of adding another source |
| XLA_SR_SRC_ASSGNED_TO_SEG or cross-parent conflict | Preserve target diagnostic and full semantic context in a redacted receipt; do not infer unsupported segment behavior or prohibit all cross-parent reuse |
| XLA_SR_DEL_OWNED_BY_ORACLE / XLA_AB_SR_NO_DELETE | Seeded parent deletion remains protected; seeded-parent dimension changes, source additions and custom-assignment removal are not blanket-prohibited. Stop on the actual Fusion rejection; preserve the returned code, sanitized reason and affected identity. Do not infer broader usage coverage or require a new lifecycle scan; no profile change, dependency cleanup or automatic retry |
| Hidden field rejected | Remove unsupported field only by returning to intent validation and re-preparing a new artifact; never modify approved bytes or claim requested unsupported behavior was applied |
| Source finder returns zero | A complete scoped SR finder result means no eligible exact candidate. Unscoped empty LOV, failed finder or incomplete pages cannot establish absence |
| Identity tie | Show candidates tied at highest code/name/description match; require selection without structural tiebreaks |
| No identity match for JERS | Prepare the new definition through this task's REST/Data Loader workflow; verify it and requested sources before JERS handoff |
| Dimension enable update failed | Preserve false/null, disclose failure and allow independently approved JERS work to proceed with actual state |
| Missing publication, cube/provisioning or journal/balance usage evidence | These generic lifecycle checks remain backend-enforced and require no canDelete proof. Whole parent deletion still requires the separate dimension/JERS readiness guard; unknown JERS evidence blocks it. Other operations keep their existing exact identity, ownership, intent, mapping and archive-record checks. Actual Fusion rejection stops the operation without automatic replay or cleanup |
| A source replacement stage fails or its outcome is uncertain | Stop the remaining stages; preserve the exact stage and available core request/status diagnostics. Do not create the replacement after a failed or uncertain deletion. Report a possible assignment gap if deletion succeeded but insertion did not; require status reconciliation and separately approved recovery, with no automatic replay or compensation |
| Loader registration/mapping missing | Stop affected mutation with Unsupported target contract; no undeclared execution route |
| Partial or uncertain load | Obtain core status/error report and reconcile exact parent/children before any separately approved retry; never blind replay |
| Terminal load success but state mismatch | Report semantic verification failure separately; compare requested and preserved fields plus complete affected source scope |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid business input, type, length or conflicting identifiers | Correct intent then rerun applicable validation |
| catalog mismatch | Resource, registered BO, action, field or key mapping unavailable | Stop affected route and obtain current supported contract |
| auth/authz | Authentication failure or denied read/write | Core may refresh cached-token 401/403 once; fail after repeated denial. No privilege-bypass route |
| transport/environment | Wrong target, failed network request or incomplete pagination | Preserve stage and target; retry only known recoverable reads, never interpret failure as absence |
| Fusion API | Server rejects supported operation/business rule | Preserve code and sanitized reason; reconcile before any changed artifact |
| process timeout | Loader status does not become terminal within core's bounded wait | Report target, operation, request ID, last status, elapsed time and next status path; do not resubmit |
| process failed | Terminal failure or partial row success | Use core errors/status and reconcile successful rows; no whole-batch replay |
| artifact persistence | Required archive/preflight/preview/approval or sample/status artifact is unavailable, changed or unsafe | Stop and report the intended destination and known outcome. Core owns protected project storage and retention. Do not fabricate an envelope or reconstruct an approved archive; missing/changed artifacts require fresh preflight, Task Hook validation and approval |
| approval blocker | Missing/stale approval or incomplete task validation | Finish concrete preparation; core owns the single approval gate |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Display core's official Markdown verbatim: only the Business Object Validation heading, the existing Task / File / Validation status / Errors table, and the exact final question: Do you want to proceed with the data load? Keep target settings, IDs, load options, routes, row counts, mappings, Task Hook details, exceptions, identity rationale, defaults, exact deltas, preserved fields, removals, dimension state and impact checks in the protected preflight/preview artifacts bound to approval. Add no separate task approval or payload table. Validation blockers receive actionable errors without an approval question |
| Failure | Affected operation/row, failure class, sanitized diagnostic, coverage limit and one safe next action |
| Verification | Loader status separately from exact REST parent/child verification and unproved downstream behavior |
| Evidence persistence | Write redacted stage/status/target/resource/artifact references and required external job IDs in the authorized project audit. Never store tokens, authorization headers, raw customer data or opaque item URLs in reusable guidance |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unverified endpoint | Do not invent accountingSetupSupportingReferences, a usage service, canDelete action or entity resolver |
| Uncertain mutation | No blind retry, automatic rollback, detach or cleanup |
| Unsupported REST operation | No undeclared execution route or direct SQL/browser mutation |
| Missing identity or origin | No copied prior-run IDs, type inference or unconditional blank-origin default |
| Graph readiness | A ready registry never waives required identity, ownership, supported operation/mapping, archive-record validation or core approval. Publication, provisioning and usage proofs are not preflight gates; Fusion enforces its lifecycle restrictions during the approved operation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SR.RETURN_VALIDATED | terminal | 70 | terminal | none | SR.ENFORCE_DESIGN | stop | Return validated task-rule results to core; no mutation performed by the graph |
| SR.HANDLE_ERROR | step | 90 | error_handler | reported->SR.RETURN_ISSUES | none | stop | Classify and disclose any declared failure |
| SR.RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return issues and safe resume context |
