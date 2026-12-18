# Balance Group Usages Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return BGU.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| An operation-specific required identity or field is missing | Request only the fact required by that operation. Delete must not request create-only balance-group, format, or sorting values as HDL fields. |
| BalanceGroupCode is absent or blank and a balance-group name is supplied | Keep the supplied name unchanged; request the code or explicit authorization for a documented name-to-code resolution. Do not fill the code automatically |
| Create or Update has neither BalanceGroupCode nor a balance-group name | Request one; never infer the balance-group name from the usage name. |
| Create or Update has an unverified supplied BalanceGroupCode | Stop before HDL preparation and verify it exactly as a code. Zero matches do not authorize name fallback, value substitution, or a different target |
| A supported lookup returns a proven invalid, ambiguous, inaccessible or cross-LDG reference | Report the actual finding; request only the unresolved mapping or correction, and do not choose a different reference automatically. |
| An optional Create/Update reference precheck contract is unavailable but source values map completely | Record the check as deferred to Fusion and continue through the standard loader without a new permission/waiver prompt; do not fabricate an endpoint or claim reference validation succeeded. Delete scope requirements remain mandatory. |
| MATRIX Create or Update has missing/unmappable item values | Ask only for those required values or mappings. With complete mapped values and supported schema/types, unconfirmed position-runtime behavior is deferred to Fusion without a waiver prompt; preserve supplied positions. |
| An update, nonexample HDL shape, user-defined report type, or localization-specific rule is unconfirmed | Stop and request the relevant target metadata or product-owner evidence. |
| New sort name and code differ | Preserve both values and explain the current environment's reference constraint. Resolve with the user before submission; do not rewrite either value or copy between fields without explicit authorization |
| BGU reports an invalid ReportSortTypeId with LDG ID and ReportSortCode values | The tuple did not resolve to a report sort. Compare the exact submitted sort name/code, dependent BGU code, and LDG first. If the new-sort keys are already identical and its exact source succeeded, inspect the actual stored code/ID and LDG through a confirmed target read contract before retry. Do not invent an ID, substitute the LDG ID, silently change keys, or resubmit without authorization. |
| FormatType is changed after save | Reject the change and require a design consistent with the existing format. |
| Withdrawn attributes or fabricated source-system keys are included | Reject the HDL shape and rebuild using current metadata and an approved source-key strategy. |
| HDL METADATA and MERGE or DELETE rows differ in ordered fields or delimiter counts | Reject the file before packaging and report the mismatched row and field position. |
| Import result contains an error or nonterminal status | Review the terminal import result and sanitized error log; stop before correction or resubmission. |
| A submitted load has an uncertain outcome | Do not submit again; reconcile through the authorized loader result workflow first. |
| Access, an explicit HDL load request, or a validated exact preview is absent | Stop before live submission; absence of a second human confirmation is not a blocker for requested HDL loads. |

Only genuine mapping/input questions require user clarification. Report actual
technical failures with the failed stage and next action. Do not ask for a
confirmation to continue a mapping-complete HDL request merely because an
optional local precheck is unavailable. Reuse previously resolved exact mappings
within the same environment/reference context, preserving their provenance.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | A required input, metadata export, access grant, preview, approval, or terminal result is absent | Request the exact missing fact or artifact. |
| INVALID | A field, key strategy, format change, withdrawn attribute, or HDL shape violates the documented contract | Correct it and validate again. |
| NOT_FOUND | A required reference has no accessible match | Verify or create the prerequisite through an authorized workflow. |
| AMBIGUOUS | More than one accessible reference matches | Require a unique exact selection. |
| UNAUTHORIZED | Access or LDG data security denies the required operation | Correct access; do not infer nonexistence. |
| BLOCKED | Required input/scope evidence, target schema/action/key metadata, access, operation authorization, a prior-stage result, or the frozen preview is incomplete | Resolve the actual blocker; unavailable optional Create/Update prechecks are informational findings deferred to Fusion. |
| FAILED | A documented import or load result fails | Preserve sanitized evidence and stop before retry. |
| UNCERTAIN | A submitted load may have completed but isn't verified | Reconcile through authorized status review before another submission. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| HDL preparation | Show the environment, business-object components, operation, exact LDG and reference strategy, format, matrix-item and sort scope, expected effect, and metadata gaps. |
| Live execution handoff | State that core.data-loader submits a validated explicit HDL load automatically using its unchanged frozen preview; generation-only requests do not submit, and this rule resource is not an alternate executor. |
| Load-result review | Show terminal status, relevant sanitized error details, and whether success criteria are met. |
| Failure | Show the failed stage, classification, affected record when known, sanitized evidence, and one safe next action. |
| Sensitive evidence | Redact credentials, tokens, tenant values, protected IDs, audit identities, and routing details. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Reference contract is TBD | Do not call Fusion, fabricate an endpoint, or claim a reference was resolved. |
| Metadata, prerequisite, or identity is unresolved | Do not represent it as confirmed. Create or Update balance-group input values require environment verification before HDL; neither an explicitly labeled code nor an unresolved name may pass through unverified. |
| Validated frozen preview or the explicit HDL load request is absent | Do not submit; a second human approval is not required when both are present. |
| A load outcome is failed or uncertain | Do not retry automatically or report success. |
| A country-specific contract is unconfirmed | Do not invent an alternate HDL field, label, type, or validation. |

## Mapping Errors

| Situation | What Should Happen |
|---|---|
| A supplied field is unknown, ambiguous, or conflicts with a proposed mapping | Preserve the original pair and request the user's exact mapping or correction; do not silently choose another attribute |
| A provided identifier would be normalized or copied into another business field | Keep its literal value and original field; require explicit authorization for the specific change |
| An export contains only a similar name or unproven base-name field and no explicit scoped code/name association | Report unknown identity mapping, not code absence. Do not rename the code or borrow that row's format/children |
| The user explicitly identifies a supplied code and name as the same usage in the selected LDG | Accept that association, resolve one exact name-and-LDG record, and use its current state and complete child evidence while preserving the supplied HDL code. Do not ask again solely because the strings differ |
| An older task rule suggests automatic name fallback or counterpart copying | Follow the current field-value fidelity instruction; the old default does not grant consent |

## Delete Errors and Loader Handoff

An explicit HDL load request authorizes automatic submission after successful preparation and validation; do not request a second human approval. Necessary lookups and
setup-data exports, and generation/validation of actual HDL source files, proceed
automatically for a uniquely resolved valid record. The standard Data Loader
frozen preview and automatic session release bind UCM upload and load initiation to the validated request. If preparation cannot complete,
report the specific unresolved fact and actual artifact status; do not request
permission to generate a file whose data and identity are already established.

| Situation | What Should Happen |
|---|---|
| Delete is requested | Classify it as a supported operation and enter BGU.VALIDATE_DELETE; do not reject it because the earlier example used MERGE |
| Target component does not support DELETE or its key contract is unavailable | Report the unsupported component or missing target metadata; do not claim that generic schema validation established deletion support |
| A prompt-driven parent usage deletion has not yet resolved existing state | Run resolve_existing_usage_state automatically using the supplied LDG and usage code; do not stop at intake or ask the user for FormatType or manually collected children |
| Automatic state resolution fails or returns incomplete evidence | Report the actual route, failure class, and missing identity/mapping/coverage evidence. Automatically use the routed task-scoped export alternative when available under the HDL preparation authorization; request only the unresolved access, mapping, environment, or source decision. Never generate sample children or assume zero children |
| Child-and-parent deletion is requested | Prepare one combined BalanceGroupUsage.dat by default, retaining every verified child DELETE with SourceType, Position and BalanceDimensionCode before the parent DELETE; validate and submit it once. Do not split merely because the request says “first” or “then” |
| Separate-stage mode is selected and child deletion is accepted but not yet verified | Retain the blocked parent stage and automatically check intermediate child results using core.data-loader status helpers and its bounded polling policy; refresh complete child evidence before validating and submitting the parent |
| A combined or separate-stage deletion fails, partially succeeds or has an uncertain result | Report accepted load identifiers and actual results; stop without retrying the file or any subset automatically. In separate-stage mode keep the parent stage blocked |
| Separate-stage mode is selected and terminal child success is established but child enumeration is stale or incomplete | Refresh complete child evidence before parent deletion; prior source rows or an old export are not proof of zero remaining children |
| Separate-stage mode is selected and all child-result and fresh zero-child prerequisites are verified | Start a fresh standard loader session for the parent-only source and apply its own full validation and automatic HDL session release under the original Delete request |
| An existing usage is not found during a confirmed lookup | Report not found; do not create or recreate it, treat access failure as absence, or claim a deletion succeeded |

During Task Hook evaluation, check data and planned execution constraints. A not-yet-created loader preview is not a task-validation failure: the loader produces it after rule evaluation. The validated frozen preview is required before automatic release; pending human approval is not a blocker for an explicitly requested HDL load. Actual prior child results and fresh zero-child evidence are mandatory only before a separately executed parent stage. The default combined source does not require a prior child load or a post-child export before submission.

The task resource returns the validated combined source scope, or an explicitly selected separate stage, to core.data-loader; it does not upload or initiate from the rule node. Use the existing selected project/task context, exact task name Balance Group Usages, and task sequence. The loader session owns source capture, Task Hook evaluation, frozen preview, automatic HDL release, upload, and initiation. Native DAT/ZIP bytes remain unchanged; generated DAT/ZIP is deferred to approval. A sample-only request never initiates a load.

For Delete, hdl_preparation_ready means the selected source has passed operation-specific metadata, identity, complete-scope, field-mapping and source-shape checks. For the default combined source, prior child-load results and post-child zero-child evidence are not prerequisites. Those gates apply only to a separately executed parent stage. Readiness is not proof that a load ran or deletion completed. A skill edit alone never authorizes resubmission of an earlier load.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BGU.RELEASE_BLOCKED | terminal | 21 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| BGU.EXECUTE_OR_RETURN | decision | 8 | execution_gate | hdl_preparation_ready->BGU.DONE_HDL_PREPARATION;guidance_ready->BGU.DONE_GUIDANCE;blocked->BGU.HANDLE_ERROR | BGU.ENFORCE_DESIGN | stop | Validation, dependency, lookup, and design checks completed |
| BGU.HANDLE_ERROR | step | 9 | error_handler | disclosed->RETURN_ISSUES | none | continue | A prior node reports invalid, blocked, unsupported, unauthorized, ambiguous, not-found, failed, or uncertain |
| BGU.DONE_HDL_PREPARATION | terminal | 10 | terminal | none | BGU.EXECUTE_OR_RETURN | continue | Documented HDL preparation is ready for a separately authorized executor; no write is authorized by this terminal |
| BGU.DONE_GUIDANCE | terminal | 11 | terminal | none | BGU.EXECUTE_OR_RETURN | continue | Conceptual or design guidance is ready for return; no mutation occurred |
| RETURN_ISSUES | terminal | 12 | terminal | none | BGU.HANDLE_ERROR | continue | Blocking or failure details are safely classified and disclosed |

## Sources

- User-confirmed V2 diagnostic outcome: creating a new report sort with identical SortName and ReportSortCode, then using that exact key in the BGU after the sort load succeeded, resolved the earlier reference failure in the current environment. This evidence does not establish a universal Oracle name/code equality requirement for existing sorts.

- Developer-provided BalanceGroupUsage-HDL.md.

- Current user instruction: preserve supplied field-value pairs exactly. Do not reassign a code to a name field, change identifier punctuation or case, or copy a value into another business field without explicit user authorization. This supersedes earlier automatic name fallback and single-value sort copying; prior diagnostic outcomes are evidence, not mapping authorization.

- User-requested standard HDL Delete support, including explicit child-first removal for MATRIX usages.
- Oracle, The DELETE Instruction: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-delete-instruction.html (DELETE syntax, component support from View Business Objects, and unpredictable instruction processing order).
- Oracle, Example of Loading Payroll Balance Group Usages: https://docs.oracle.com/en/cloud/saas/human-resources/fapus/example-of-loading-payroll-balance-group-usages.html (component and field names; this MERGE example alone does not prove DELETE support or deletion keys).
