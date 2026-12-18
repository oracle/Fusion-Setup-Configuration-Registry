# Action Control Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| MAC.MISSING_INPUT — required business choice missing | Message: Supply the missing business choice. Fields/cases: affected row's source, action, From Date, original key or intended end effect. Owner: business owner. Next/user action: provide that choice; do not request internal keys or technical investigation |
| MAC.INVALID_DATE — invalid explicit date | Message: Supply an explicit real calendar date. Fields/cases: affected From Date or To Date in any proposed period. Owner: business owner. Next/user action: correct the date; native serialization remains a separate implementation check |
| MAC.DATE_ORDER — reversed finite period | Message: You must enter a from date that's on or before the to date. Fields/cases: affected From Date and To Date. Owner: business owner. Next/user action: correct the resulting interval; equality is allowed |
| MAC.DUPLICATE_REQUEST — repeated requested key | Message: The same source, action and From Date appears more than once. Fields/cases: all repeated request rows. Owner: business owner. Next/user action: resolve conflicting or duplicated intent before full revalidation |
| MAC.IDENTITY_CONFLICT — existing key conflicts with add intent | Message: This restriction already exists with a different requested end. Fields/cases: source, action, From Date and To Date of the affected add. Owner: business owner. Next/user action: state the intended same-key change; never silently convert add to update |
| MAC.OVERLAP — inclusive interval conflict | Message: The selected action is already associated with the source for an overlapping date range. Select another action or change the date range. Fields/cases: each affected source/action/From Date/To Date, including reopen and changed-From additions. Owner: business owner. Next/user action: correct the requested period |
| MAC.LOOKUP_UNAVAILABLE — reference service or supported reader unavailable | Message: The reference read could not complete; existence is unknown. Fields/cases: every source, action, schema or baseline dependent on the failed reader. Owner: implementation owner. Next: restore the supported access/service and rerun affected reads. User action: none; dependent checks Not assessed |
| MAC.LOOKUP_INCOMPLETE — partial, contradictory or wrong-scope observations | Message: Complete consistent target evidence is unavailable. Fields/cases: all affected reference identities and periods. Owner: implementation owner. Next: complete pagination/export coverage, correct target binding or reconcile contradictions. User action: none; dependent checks Not assessed |
| MAC.REFERENCE_NOT_FOUND — zero complete exact matches | Message: No exact reference matches in the verified scope. Fields/cases: selected source/action or exact existing key. Owner: implementation owner. Next: verify matching, aliases and owning prerequisite task. User action: none unless a genuinely missing business selection is established; do not label a failed read not found |
| MAC.REFERENCE_AMBIGUOUS — several distinct identities match | Message: The supplied label matches multiple references. Fields/cases: affected source/action meaning or existing selection. Owner: implementation owner. Next: check full keys/scope and deduplicate repeated history; when ambiguity is real present business-readable choices. User action: select the genuinely missing discriminator only |
| MAC.REFERENCE_INELIGIBLE — identity exists and a reviewed rule proves ineligibility | Message: The selected reference fails the stated applicability rule. Fields/cases: affected identity and explicit failed rule. Owner: implementation/functional owner. Next: show current evidence and permissible correction. User action: only the required business choice; disabled/date status alone is not proof of an active-only rule |
| MAC.VERIFICATION_UNAVAILABLE — identity or result is not fully verified | Message: Saved state or applicability could not be verified. Fields/cases: every affected result/key/period. Owner: implementation owner. Next: obtain complete supported independent evidence and reconcile. User action: none; do not claim success or invalid input |
| MAC.EXECUTION_UNSUPPORTED — operation or release route not implemented | Message: This operation is outside the supported action-control surface. Fields/cases: unsupported operation, extra field or unqualified release. Owner: implementation owner. Next: record the exact capability gap or route the distinct setup task. User action: none; do not change customer data to hide the gap |
| MAC.NATIVE_SCHEMA_MISMATCH — original package differs from supported profile | Message: The native package does not match the selected task, target, release or supported physical schema. Fields/cases: native metadata, members, headers, types and dates. Owner: implementation owner. Next: acquire correct current originals or review the changed profile. User action: none; no output ZIP is released |
| MAC.ROW_REJECTED — native row diagnostic reported | Message: The import rejected the identified row. Fields/cases: exact rejected business key/attributes. Owner: implementation owner. Next: retain the original native message/code separately, reconcile successful and unknown rows and prepare any correction as a new request. User action: only a proven missing business choice |
| MAC.EXECUTION_UNKNOWN — dispatch or partial effects uncertain | Message: The request's effects are not fully known. Fields/cases: every uncertain submitted key. Owner: implementation owner. Next: retain known identifiers and reconcile through owner status plus independent readback before any correction. User action: none; do not replay |
| MAC.VERIFICATION_MISMATCH — saved values differ | Message: Independent saved state differs from the intended result. Fields/cases: changed or missing key/end and protected baseline values. Owner: implementation owner. Next: report verified differences and reconcile before proposing a separately validated correction. User action: none until a new business decision is necessary |
| Independent input/reference failures | Consolidate established row and field findings. Do not hide independent failures behind the first missing lookup or manufacture dependent failures from an unavailable baseline |
| Invalid date ordering | Show affected source/action/From Date and finite To Date; explain that From Date must be on or before To Date. Equality is allowed. Retain the supplied calendar day rather than silently shifting it |
| Inclusive overlap | Report exactly: The selected action is already associated with the source for an overlapping date range. Select another action or change the date range. Identify the conflicting requested and existing business periods without exposing internal identifiers |
| Changed FSM From Date | Explain that it attempts an additional row, preserves the original and can produce the overlap error. Do not claim the original moved. Non-overlapping additions remain subject to all other checks |
| Native To Date missing, blank or null | Explain that the native result is an open-ended period. Preserve a finite end only by explicitly carrying its saved value after the high-level intent is resolved. Do not prescribe an unproven literal null sentinel |
| Unsupported rule-removal request | Stop that unsupported operation without preparing or submitting an instruction. FSM action-control rule removal is unsupported and no removal implementation is supplied. Do not interpret missing CSV rows as removal. The delivered action Delete Financial Task remains an allowed restriction choice |
| Native profile or context mismatch | Hold preparation and import; disclose the failed task/target/release/schema/hash check and assign the technical correction to the implementation owner |
| Native Windows project artifact access fails | Keep the request in its current project and hold package preparation or readback. Use the FSCR Python environment and an initialized project on a local fixed drive with Windows access controls. The project directories must be owned by the current user and permit writes only by that user, SYSTEM or Administrators. Report the access error and rerun the affected step after correcting it |
| MAC.ARTIFACT_PERSISTENCE — local output write or close fails | Report each completed project-relative output and the failed output that may be incomplete. Hold any package without its successfully written matching proposal receipt. Leave existing files in place and retry with fresh filenames for every requested output after correcting the persistence error |
| Invalid migration Action or row rejection | Report the affected row and resolved business diagnostic. An invalid action may reject that row while other rows process; do not claim all-or-nothing rollback or complete success |
| Empty data-export result collection | Apply resolve_mac_baseline_result before accepting the baseline. An explicitly empty successful collection can accompany a completed matching process and original native ProcessStatus COMPLETED. A missing or failed collection read, running process or contradictory status stays blocked. Retain the original process/collection/ZIP evidence; never fabricate a result row, promote ProcessCompletedFlag alone to success or resubmit the export to get past the check |
| Accepted Data Loader initiation | Follow core.data-loader's accepted-initiation response and return immediately. State in progress, not saved-state complete; do not poll status, errors or readback automatically |
| Later explicitly requested status/results | Use the owning Data Loader status workflow for returned dataset/request identity and all actionable row diagnostics. Obtain separately authorized independent task data readback for saved-state verification. Distinguish status, loaded/failed counts and actual business-state comparison |
| Lost response, timeout or uncertain partial result | Retain known returned identifiers and known effects through the owning framework workflow. Reconcile current execution and saved state before any later correction. No blind retry, replacement initiation or whole-package replay |
| Changed scope after preview | Invalidate the preview when business intent, dates, selected rows, target, evidence, schema or package changes. Return through fresh validation and approval; do not alter an already approved artifact |
| Missing owner workflow | Stop only the affected stage with its exact task/release capability gap and the owning workflow's next action; do not substitute an undeclared channel |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Missing input | Business identity, period or intended effect is unresolved | Request the missing business value; retain independently established findings |
| Blocked dependency | Declared authoritative evidence or supported workflow is unavailable | Name the exact failed read/contract and owner action; dependent checks remain Not assessed |
| Validation conflict | Required field, key, ordering, overlap or scope constraint fails | Correct the request and revalidate; no subset submission without new explicit scope |
| Already matches | Exact current rule and resolved intended period already match | Preserve state and report no change; no simulated write |
| Profile validation failed | Current native originals do not match the declared task profile or selected context | Retain the specific failed check and obtain correct originals; do not rewrite metadata or bypass validation |
| In progress | Owning loader accepted initiation | Return its friendly progress response immediately; await a later results request |
| Failed or partial | Owner reports actionable row errors or saved state differs | Report verified effects and unresolved rows separately; reconcile before a corrected request |
| Verified | Independently authorized complete target readback proves each expected row and protected state | Report exact verified scope; project-action effectiveness remains separately untested unless independently exercised |
| Unknown | Execution identity/effect or readback completeness cannot be established | Say unverified and retain a safe reconciliation stage; never turn unknown into failure, success or absence |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation findings | User-facing row/source/action/period, exact missing or invalid value, established error and concrete next action. Keep technical mechanics with the implementation owner |
| Proposed change | Exact target task context, resolved source/action, add versus same-key end change, original and resulting inclusive period, explicit retain/clear intent, changed From Date as an additional rule, no-op rows and preservation expectations |
| Native readiness | Disclose the checked task/target/release, exact profile match and original hashes. Delivered target IDs are resolved by native FSM; preparation and graph readiness are not approval or saved-state verification |
| Owning loader approval | Only core.data-loader constructs and verifies its immutable artifact, preflight, Task Hook and approval binding through the current documented workflow. Skill creation and this node do not grant live approval |
| Handoff result | MAC.RETURN_READY means task validation is ready for its declared owner handoff only; it is not import initiation, persisted state, implementation approval or business-effect verification |
| Execution and results | Follow owner response formats. Separate accepted initiation, later status/diagnostics, per-row saved-state proof and separately authorized project-action testing |
| Sanitized evidence | Framework-owned evidence records hold approved bindings. User output and reusable rules contain no credentials, raw payloads/responses, private source provenance, opaque links or internal identifiers |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Rule removal or absence from CSV | No removal instruction, operation implementation or inferred removal; preserve existing rules |
| Missing action/source | No implicit prerequisite creation, invented delivered code or unrelated lookup change |
| Native profile mismatch | No guessed date text, sentinel, shortened CSV, overwritten reference cell, fabricated template or cross-release/target substitution |
| Unknown transaction outcome | No atomicity promise, automatic compensation, resubmission or retry |
| Alternate channel | No guessed Action Control REST path, standalone ESS submission, FBDI/HDL substitute or generic export capability misreported as a mutation contract |
| Success claim | No saved-state or business-action claim from generation, a passing planner, initiation acknowledgement, archive validation or batch count alone |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAC.HANDOFF | step | 70 | execution_gate | ready->MAC.RETURN_READY;issues->MAC.ERROR | MAC.DESIGN | stop | All required task checks and native contracts must pass before the current core.data-loader owner workflow can prepare its immutable preview; this gate performs no upload, initiation or approval |
| MAC.ERROR | step | 80 | error_handler | reported->MAC.RETURN_ISSUES | none | stop | Consolidate established independent issues and exact owner next actions; mark dependent checks Not assessed and uncertain effects unverified |
| MAC.RETURN_ISSUES | terminal | 90 | terminal | none | MAC.ERROR | stop | Return blocked, conflict, missing-input or unverified results with safe next action; never continue to mutation |
| MAC.RETURN_READY | terminal | 100 | terminal | none | MAC.HANDOFF | stop | Return validated owner-handoff scope only; no task completion or live execution claim. Already-matching rows remain no-op |
