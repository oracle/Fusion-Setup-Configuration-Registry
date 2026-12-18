# Workforce Management Rule Sets Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Contract separation | Keep Rule Set header authoring separate from Rules V2 authoring. |
| 2 | Template selection | Use an exact TemplateCode, never a UI label unless they are identical. |
| 3 | Payload shaping | Include only template-applicable inputs, clear hidden inputs, and preserve REST JSON types. |
| 4 | Draft and publish | Keep a scheduling or attendance Rule Set as draft until Conditions authoring is designed. |
| 5 | Operation contract | Require the Operation enum check owned by ora_input_validation.md to pass before design approval. |
| 6 | Complete Summary | Generate the required business-only summary from verified structured values after validation, lookup resolution, defaulting, and design enforcement, then hand it to the unchanged provider-owned approval process. |

## Design Rules

Before approval, enforce Fixed Scheduling Violation Types in ora_defaulting_rules.md. Block new scheduling rules with non-default violation types, updates that change or clear saved violation types, and copies that hide a source-to-default difference. Do not offer alternative severities or silently repair existing rules.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Profile-option resolution is required | Blocker | | The consumer bypasses the Workforce Scheduling Manage Profile Options provider | Invoke hcm.workforce-scheduling-management.workforce-scheduling-common.manage-profile-options with the documented profileOptionCode only. Do not call core.fusion-api.apps-common.profile-options or profile-option REST endpoints from this consumer. Stop on missing or unresolved provider evidence. | No |
| Always | Error | | Rule Set header fields and Rules V2 items are mixed into one contract without preserving the parent RuleSetId to WorkforceRuleSetId handoff | Persist or resolve the Rule Set first, then use its returned RuleSetId as WorkforceRuleSetId | Yes |
| Existing Rule Set configuration is modified | Error | resolve_existing_rule_set | The exact target or its current header values are unverified, or the pre-modification comparison is absent or incomplete | Require the Pre-Modification Comparison below before provider-owned approval | Yes |
| Any supported mutation is prepared for approval | Error | | The Approval Review below omits the verified target environment, operation, complete proposed business configuration, or actual validation results, or disagrees with the pending provider submission | Complete the review from the same validated configuration and provider target before requesting approval; stop on missing or conflicting evidence | Yes |
| An existing workforce rule is modified | Error | resolve_existing_workforce_rules | The selected rule is ambiguous, its current inputs are unavailable, or its attribute-by-attribute comparison is absent or incomplete | Require the Pre-Modification Comparison for each affected rule before provider-owned approval | Yes |
| A workforce rule is supplied | Error | resolve_rule_template | TemplateCode is derived from a UI label or is not valid for the selected RuleType | Resolve and use the exact TemplateCode | Yes |
| An existing Scheduling rule is updated | Error | | The approval review omits Scheduling Update Timing or implies that saving the update regenerates or changes an existing schedule | Before the provider-owned approval question, show the notice defined in Scheduling Update Timing below. Regenerate an incomplete or misleading review before requesting approval. | Yes |
| Any Scheduling duration is converted | Error | | The approval review omits an original duration, its units, or the exact converted value and units, or a reviewed conversion differs from the validated configuration | Apply Scheduling duration conversion fidelity in ora_input_validation.md. For every converted attribute, show the Rule Set, distinguishable rule, business attribute, requested duration with unit, and duration to configure with unit in a populated Duration Conversions section of Complete Summary before provider-owned approval. Include both minimum and maximum when converted. For Minimum Rest Days, use Minimum Rest Duration Conversion and show days alongside hours and minutes. Treat conversion as a representation of the user request, not an applied default. Include resulting changes in Change Summary for updates. Stop on missing conversion evidence or mismatch; regenerate the review and provider preview after any correction. | Yes |
| An FTE Validation rule is created, copied, duplicated, or updated | Blocker | resolve_evaluation_level | The effective Level is not Assignment (ORA_HWM_ASSIGNMENT), is explicitly cleared, or cannot be verified | FTE Validation supports Assignment level only. Apply the existing Assignment default when omitted on creation; accept an explicitly supplied Assignment value. Reject Person or any other level even if returned by the application LOV; do not silently replace the requested value. On update, preserve an omitted level from the verified saved baseline and require the resulting level to be Assignment. If a saved or copied rule has another level, report it and require an explicit supported correction through the existing validation, comparison, and approval flow. This restriction does not change other templates' allowed levels. | Yes |
| A Scheduling Rule Set is created, copied, or its rules are changed | Blocker | resolve_rule_template | The proposed resulting Rule Set contains more than one rule of the same resolved Scheduling type outside the four repeatable types listed below | Enforce Scheduling Rule Type Uniqueness below. Display all conflicting configurations and require the user to choose which to retain before approval or execution. Allow multiple instances of the four listed repeatable types. Never silently select, merge, overwrite, or save conflicting instances of other Scheduling types. | Yes |
| A Time rule mutation is prepared within WFM Rule Sets | Blocker | resolve_rule_template | The rule is not a Time Entry Break Validation rule, or its resolved template cannot establish that scope | Support only Time Entry Break Validation rules in the Time scope. Evaluate every affected rule, including copied rules; a template being available in the application does not make it supported by this skill. Stop the affected operation before approval or execution and follow the unsupported Time type disclosure in ora_error_handling.md. Do not substitute a Break rule or silently omit an unsupported rule. This restriction does not limit multiple Break Validation rules in one set and does not apply to Attendance or Scheduling templates. | Yes |
| A conditional template input is hidden | Error | | A stale category, type, type-family, period, or acknowledgment-dependent value remains in the payload | Follow Conditional input clearing in ora_input_validation.md; do not treat omitted update inputs as cleared saved values | Yes |
| An attendance rule is supplied | Error | resolve_rule_template | The selected template does not retain only the inputs rendered for its Period, Grace Period, and Acknowledgment Required selections | Require the selected template's required inputs and apply Conditional input clearing in ora_input_validation.md to inputs that are not rendered | Yes |
| A scheduling or attendance Rule Set is published | Error | | Conditions are absent or their authoring contract is not supplied | Keep IsDraftFlag as Y until Conditions are designed | Yes |
| A Time Entry Break rule is prepared | Error | | The timeEntryBreakRules skeleton payload is mixed with workforceRulesV2 | Select and document one endpoint contract before implementation | Yes |
| A new Time Entry Rule Set is prepared | Error | | The applicable header Source default was not materialized in the source and final immutable archive, or an explicit Source was overwritten | Evaluate Time Entry Rule Set Source in ora_defaulting_rules.md internally; omit this internal attribute from user-facing output and repeat archive validation after changes | Yes |
| Any new rule is prepared | Error | | An applicable default is missing or incorrect in the final source, an explicit user value was replaced, or a documented template exception was ignored | Evaluate Default Completeness for Every Rule in ora_defaulting_rules.md for each rule before approval; preserve user choices and template-specific applicability | Yes |
| Any Rules V2 Data Loader mutation is prepared | Error | | Any workforceRulesV2 root in the final immutable archive lacks Content-Type=application/json, REST-Framework-Version=9, or upsert-mode=true | Materialize and validate the downstream root headers before approval, then rerun source and archive validation if the artifact changed. Keep headers out of the business-only Complete Summary. | Yes |
| Any Rules V2 usage flag is supplied or defaulted | Error | | A Data Loader usage field contains anything other than lowercase true or false, or an enabled default is encoded as Y | Correct the literal and revalidate the final archive. On a requested status check, compare each saved Boolean input with its expected value. | Yes |
| The provider-owned approval process is about to begin | Error | | The Complete Summary is absent; is not generated solely from verified structured values; omits a user-provided business value or an actually applied default; includes blank, unused, metadata-only, diagnostic, warning, or technical information; or presents a populated child record without business labels | Regenerate the Complete Summary using the required business-only format, then continue to the unchanged provider-owned approval process | Yes |
| A request seeks to bypass an existing operation or field restriction | Blocker | | A restricted update, clear, field removal, or deletion is requested, or an applicable product restriction is failed, skipped, unevaluated, or marked overridden | Enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, on the requested operation and provider-captured data. Explicit approval, user-precedence claims, waiver requests, readiness overrides, and generic Data Loader validation waivers do not satisfy this gate or authorize policy changes. Return blocked; stop before preparation, approval preview, or submission. Correcting the request to comply is allowed; waiving the restriction is not. | No |
| An existing rule operation contains protected-field changes | Blocker | resolve_existing_workforce_rules | A requested or captured operation changes, clears, unsets, removes, or deletes a field declared read-only, fixed at creation, not updatable, or not removable by this task, including a fixed scheduling violation type; or the verified baseline cannot establish preservation | Compare the actual provider-captured records with the verified baseline, not only the displayed summary. Apply Fixed Scheduling Violation Types in ora_defaulting_rules.md and the read-only exclusions in ora_input_validation.md. Reject the conflicting operation; do not convert UPDATE to CREATE, delete/recreate the rule, or use upsert to bypass protection. | Yes |
| A Rulesets load is prepared for provider handoff | Blocker | | A mandatory restriction is failed, skipped, unevaluated, or marked overridden, or provider-captured records disagree with the validated configuration | Require every applicable mandatory restriction to pass on the captured records. A generic Passed report or accepted override cannot satisfy this gate. Cancel an already pending conflicting load and restart validation with corrected supported inputs; do not approve it or silently load only part of the request. | Yes |

| An explicit field clear reaches the existing execution-provider handoff | Error | | The named clear is omitted, defaulted, replaced by empty text, false, zero, or the text null; or the Data Loader source does not preserve the exact #NULL string required by ora_input_validation.md | Preserve semantic null in the requested change set and use the source-defined #NULL string for the existing Data Loader DAT route. Keep the source field present and the marker unchanged through provider capture and serialization. Do not switch routes, invent another marker, add a direct REST mutation, or modify an approved artifact. Preserve provider-owned approval and deferred in-memory DAT generation; no pre-approval DAT artifact is required. | Yes |
| A preview includes an explicit field clear | Error | | The proposed removal is hidden by blank/null summary suppression or its current value is unverified | Show the business field and Current Value to Clear in the task's existing preview/comparison structure. Show Not configured only when the verified current value is absent. Clear is a meaningful business operation, not an unused null to suppress; keep it visible in the Complete Summary using its existing Business Setting and Selected Value columns. Internal Source remains excluded from business-facing output; preserve its clear in the technical artifact and internal verification evidence. It is not a default. Preserve the existing provider-owned approval gate. | Yes |
| The task's existing post-success verification evaluates an approved clear | Error | | The saved value is still populated or null cannot be confirmed from the existing authoritative readback | Require the returned field to be null or explicitly absent under an already documented provider null-response contract. A missing projected attribute is not proof of null. Report any mismatch or unavailable verification; do not claim the value was cleared. Do not add polling or a new read route. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_evaluation_level | An FTE Validation rule is created, copied, duplicated, or updated | Verified Assignment meaning and ORA_HWM_ASSIGNMENT code for the effective level | ora_reference_lookups.md |
| resolve_existing_rule_set | Existing Rule Set configuration is modified | Verified target identity and current header baseline | ora_reference_lookups.md |
| resolve_existing_workforce_rules | An existing workforce rule is modified | Verified parent and rule identities, template, and current inputs | ora_reference_lookups.md |
| resolve_rule_template | A workforce rule is added or changed | Exact TemplateCode | ora_reference_lookups.md |
| resolve_shift_type | Shift Classification selects Shift Type | Integer ExtendedLookupCodeId | ora_reference_lookups.md |
| resolve_fixed_duration | A Fixed attendance period is selected | RepeatingTmPeriodId | ora_reference_lookups.md |
| resolve_absence_type | Type of Absence is selected | AbsenceTypeId for the logged-in PersonId | ora_reference_lookups.md |

## Scheduling Rule Type Uniqueness

Source: user-provided Scheduling requirement, amended 6 November 2026: allow multiple rules for the four types below in the same Rule Set; retain the one-rule-per-type restriction for other Scheduling types.

WMR.DESIGN evaluates uniqueness separately for each Scheduling Rule Set using the exact TemplateCode resolved by resolve_rule_template, not display spelling or rule identifiers. Different Scheduling types may coexist. Multiple rules of the same type remain permitted for Attendance and Time Break Validation; this restriction is Scheduling-only.

The following Scheduling types permit more than one rule in the same Rule Set, including creation, addition to an existing set, and copied rules:

| Scheduling Rule Type | Exact TemplateCode | Multiplicity |
|---|---|---|
| Ignore Work Pattern Validation | WORK_PATTERN_VALIDATION_OVERRIDE | Multiple rules allowed |
| Fair Shift Distribution | FAIRNESS | Multiple rules allowed |
| Number of Shifts per Period | Number of shift-type shifts per period | Multiple rules allowed |
| Weekends in Schedule Period | Number of weekends in a schedule period | Multiple rules allowed |

Do not require a retain-one choice or deduplicate these four types merely because their TemplateCode repeats. Preserve every requested instance and validate its applicable inputs, lookups, defaults, and restrictions independently. Updates and deletions must still resolve the exact rule identity; a shared TemplateCode alone does not identify an existing instance. All other Scheduling types remain limited to one rule per type per Rule Set.

For a new set, evaluate all proposed rules, including copied rules. For an existing set, use the complete saved membership from resolve_existing_workforce_rules and apply the validated proposed changes by exact rule identity. An update replaces that rule's candidate state for comparison; do not count its before and after values as two rules. Unchanged existing rules still count. Do not assume that selecting a proposed rule authorizes deletion or overwriting of an existing one.

If two or more candidates share a Scheduling type outside the four repeatable types above, stop before approval and display every candidate with its full applicable business configuration: level, period, bounds, classification and selected lookup values, usage selections, and violation types. Distinguish candidates with review labels such as Option 1 and Option 2 and whether they are existing or proposed; retain server identifiers internally. Even identical configurations require an explicit choice. Ask: Which configuration should be retained for this Scheduling rule type? Do not silently deduplicate, combine values, choose the first candidate, or submit any conflicting rules.

| Rule Set | Scheduling Rule Type | Option | Existing or Proposed | Configuration |
|---|---|---|---|---|
| <verified business name> | <verified type name> | <review option> | <candidate origin> | <all applicable business settings> |

After the user chooses, remove only the explicitly rejected proposed candidates from the proposal and revalidate uniqueness, the Complete Summary, and any Change Summary before the normal provider approval. A choice involving a saved record must follow the existing modification or deletion restrictions and approval flow; if the required operation is unsupported, remain blocked. This choice is clarification, not execution approval. If the user does not choose, leave the affected operation blocked.

## Pre-Modification Comparison

Source: WFM-82578 Manage Rules and Rule Sets requirement supplied by the user: show current values, proposed values, and attribute-by-attribute changes before modification.

WMR.DESIGN requires a verified comparison baseline; WMR.COMPLETE_SUMMARY displays the comparison before handing off to provider-owned approval. Use the existing authoritative lookups above, not requested values or a previous completion message, as evidence of current configuration. This requirement applies to supported modifications of Rule Set headers and existing rules; it does not authorize Conditions, protected-field edits, or new execution routes.

Identify the selected Rule Set by its business name and type. Identify each affected rule by its verified template and distinguishing business settings; retain exact server identities internally. If repeated templates cannot be distinguished, stop for selection rather than choosing the first match.

Append a populated Change Summary to Complete Summary for modifications, using one row per business attribute in the affected header or rule. Include requested changes, required consequential changes such as supported conditional clears, and retained settings of that affected record. Derive proposed values from the validated change set and verified baseline: omitted update fields retain their current values; explicit supported clears remain clears. Do not reapply creation defaults to existing records. Keep false, zero, empty text, and confirmed absence distinct. Use Not configured only for verified absence; an unreturned or unreadable attribute is unavailable, not empty. Stop before approval when a required comparison value cannot be verified.

| Configuration | Business Attribute | Current Value | Proposed Value | Change |
|---|---|---|---|---|
| <verified Rule Set or distinguishable rule> | <business label> | <verified current display value> | <validated proposed display value> | Set, Update, Clear, or Unchanged |

Use business display values and the existing internal-field exclusions from Complete Summary. A clear must remain visible even though blank values are normally omitted. If all requested values already match, report No changes required and do not submit an update. Preserve the reviewed baseline for the existing post-status comparison; do not reconstruct it from saved values after execution. A changed target or proposed value requires a regenerated comparison and the provider's normal fresh preview and approval. This table supplements the existing approval flow; it does not introduce a second approval question.

## Complete Summary Contract

Always generate the Complete Summary only after validation, lookup resolution, defaulting, and design enforcement have succeeded. Build it solely from verified structured values. Do not add warnings, diagnostics, or technical notes. Retain technical values internally for validation and the provider-owned approval process.

- Include every user-provided business value and every business-facing default actually applied. Internal implementation attributes are excluded even when supplied or defaulted.
- Place actually applied business-facing defaults only in Defaults Applied. Render that section only when a business-facing default was actually applied; do not show empty sections.
- Omit blank, null, unused, and metadata-only values. Explicit supported business-field clears are meaningful changes: retain them in Complete Summary as "Clear (current value: <verified business display value>)" in Selected Value; use "Not configured" only for a verified absent current value. Do not list clears as defaults. A child section containing a requested clear is populated for this purpose. The Rule Set header Source is explicitly internal: do not render it or its value in Complete Summary, Defaults Applied, routine status/progress, or approval prose. Internal source fields must still be authored, validated, and read back; suppressing their display must not remove them from the technical artifact.
- Add a populated child section only when it has values and use business labels for its records and values.
- For modifications, append the Change Summary defined in Pre-Modification Comparison before provider-owned approval. Its verified current values and explicit clears are not suppressed as unused values.
- Present the Approval Review below with the Complete Summary before the provider's approval question. Validation results belong in their separate review section, not inside the business configuration tables.
- Convert verified internal values to business display values before rendering: resolved identifiers to display names, codes to verified meanings, Boolean values to Selected or Not selected, Enabled or Disabled, or Yes or No, and statuses to business-friendly wording such as Draft or Submitted.
- Do not put IDs, codes, keys, internal identifiers, opaque links, request IDs, fingerprints, REST fields, API paths, methods, payload fields, DAT columns, directives, discriminators, database columns, resolver names, rule IDs, task-node names, internal statuses, technical file names, raw Boolean values, warnings, diagnostics, or technical notes in the summary.

## Scheduling Update Timing

Source: user-provided requirement to explain Scheduling update timing before approval and repeat it in the completion summary.

For an existing Scheduling rule update, WMR.COMPLETE_SUMMARY must display the following business notice with the approval review, outside the configuration and Defaults Applied tables, before the single provider-owned approval question:

> The revised rule applies when the next schedule generation runs. Saving this update does not regenerate or change an existing schedule.

This notice describes when a successfully saved revision takes effect; it does not claim that the pending update has already succeeded. Repeat it after verified completion as required by ora_error_handling.md. Do not imply that approval, submission, or saving initiates schedule generation. Do not trigger schedule generation as part of this rule-update workflow. Scope the notice to Scheduling updates, not Time or Attendance rules.

## Approval Review

Source: user-provided WFM-82578 requirement to present environment, operation, complete configuration, and validation results for approval.

WMR.COMPLETE_SUMMARY must present the following review for every supported create, modify, delete, duplicate, or copy operation. WMR.EXECUTION_GATE requires this review before handing off to the unchanged provider-owned approval process. Use the target captured by the existing Data Loader session and the same validated configuration and task-rule results used by that session; do not infer the environment from a Rule Set name or a previous conversation. No new environment lookup or execution route is introduced.

| Review Component | Required Content |
|---|---|
| Target Environment | Display the verified environment name and non-secret Fusion hostname from the selected provider target so the specialist can distinguish environments. Never include credentials, authentication URLs, URL queries, or tokens. If the target cannot be established, stop before approval. |
| Operation | Show the business operation and exact selected Rule Set name and type, with each affected rule distinguished by its business settings. For mixed operations, identify the operation for each affected record. Keep server identifiers internal. |
| Complete Proposed Configuration | Present Complete Summary, actually applied business defaults, and every affected rule with its applicable attributes, dates, draft state, evaluation level, periods, bounds, usage selections, and violation types. Include supported explicit clears and verified retained values for modifications, plus the existing Change Summary. For deletion, show the verified configuration selected for removal rather than a proposed surviving configuration. Keep internal-field exclusions and existing scope restrictions. |
| Validation Results | Present the actual results of applicable input, identity, lookup, default, design, and provider source validations. Distinguish Passed, Failed, Not applicable, and Not completed; do not report a skipped or unavailable check as passed. Identify business-level issues and the next corrective action separately from Complete Summary. |

Render environment and operation in a separate Approval Context table with Business Setting and Selected Value columns. Render task validation results separately using Check, Result, and Details columns. Preserve the provider's Business Object Validation report and its final approval question verbatim; display this task review before that report, not as a replacement or an extra approval question. This task-specific environment disclosure is required even though the generic provider preview suppresses target settings. Keep all other provider internals excluded.

Only request specialist approval when all applicable checks have passed and the review matches the pending submission. Pending Conditions or other unsupported requested changes remain explicit blockers, not silently omitted configuration. If the environment, operation, configuration, or validation outcome changes, invalidate the old review and use the provider's normal fresh preview and approval flow. Reviewing or approving prose alone does not authorize a different submission. This requirement does not expand deletion eligibility, Conditions support, or any other task restriction.

Use this exact user-facing structure for the configuration portion of the review:

## Complete Summary

| Business Setting | Selected Value |
|---|---|
| \<business label> | \<verified business display value> |

## Defaults Applied

| Business Setting | Default Applied |
|---|---|
| \<business label> | \<verified default display value> |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WMR.DESIGN | step | 26 | design_enforcement | passed->WMR.COMPLETE_SUMMARY;blocked->WMR.ERROR | WMR.DEFAULTS | stop | Always; enforce Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, against requested changes and provider-captured records; failed, skipped, unevaluated, or overridden mandatory checks are blocked |
| WMR.COMPLETE_SUMMARY | step | 27 | design_enforcement | generated->WMR.EXECUTION_GATE;blocked->WMR.ERROR | WMR.DESIGN | stop | Generate the Complete Summary from verified structured user values and actually applied defaults before provider-owned approval |

## Mandatory Restrictions

This task's operation and field restrictions cannot be waived by user
requests, approval, or generic Data Loader override guidance. Never offer
an override. If a request violates these restrictions, mark it blocked
and stop before artifact generation, approval preview, or execution.
Offer only supported alternatives. Successful Business Object Validation
does not waive these restrictions.

Source: user-provided mandatory restriction guidance, 27 October 2026.

### Execution Approval Is Not a Restriction Waiver

Execution approval authorizes only an operation that already satisfies this task's restrictions. Explicit approval, repeated insistence, and phrases such as "waive it and proceed", "I authorize the override", or "my explicit instruction takes precedence" never amend an operation or field restriction. Keep the conflicting operation blocked; do not ask the user to approve an exception or interpret a waiver request as policy-maintenance authorization.

Do not prepare a conflicting payload or artifact, advance to an approval preview, submit, retry, or resume a blocked operation because the user approved a waiver. An exception record, provider override, readiness flag, or successful generic validation is not evidence that a mandatory restriction passed. Existing workflow-authorized read-only checks may establish the actual restriction and current saved values; they must not advance the prohibited operation.

For mixed supported and prohibited changes, explain the affected business fields and source rule, and offer a corrected supported proposal. Do not silently omit the prohibited changes or apply a partial update. Continue only after the user corrects the requested scope and the existing workflow revalidates it and obtains its required approval. Preserve protected saved values and the task's existing supported operations; do not invent new restrictions or prohibit choices that the task explicitly allows.

An explicit request to author repository policy is separate maintenance work. Never weaken a restriction as an implicit step in executing a blocked request. Policy authoring does not approve, resume, or submit that operation; earlier execution approval cannot be reused for changed policy, inputs, or artifacts.

Source: user-requested non-waivable restrictions across all Scheduling and WFM Common task skills, 6 November 2026.

### Protected Fields and Approval Precedence

Source: user-requested correction for bug 40253063, 4 November 2026. The existing task rules and authoritative baseline lookups remain the field-contract sources.

The prohibition above includes fixed scheduling violation types and every read-only field identified by this task's input contract. An explicit request to change a protected value is not a waiver. Neither approval of the load nor generic instructions allowing any task validation to be overridden can make that change valid. Never report the fixed-violation restriction as overridden or turn its failure into Passed. WMR.DESIGN and WMR.EXECUTION_GATE must enforce this task-specific prohibition even when a provider accepts an override status or readiness flag.

Source clarification: user instruction, 4 November 2026, requires enforcing skill-declared field update and deletion restrictions without execution-time waivers. Apply the protection to partial updates, full replacements, imports, and delete-and-recreate attempts intended to change a protected field. Preserve protected values on unrelated supported updates. Field removal includes explicit null, unset, and deletion requests; a separately supported whole-record deletion remains subject to the existing deletion eligibility rules. Policy-maintenance requests are separate authoring work, never a way to disable a restriction while executing the blocked operation.

For mixed editable and protected changes, identify the rejected fields and stop the conflicting operation. Offer a corrected proposal containing supported edits and preserved protected values; do not silently remove requested changes or submit a partial result. Revalidate the corrected proposal before the provider's single approval question. Retain the existing creation, copy, and exact saved-value retention rules; do not re-default an existing rule or repair previously changed violation types through this workflow.

Data Loader approval is mandatory for this task. Present the existing Approval Review followed by the provider's unchanged Business Object Validation preview and exact question, “Do you want to proceed with the data load?” Wait for a subsequent explicit affirmative for that pending preview before sending approve to the same live provider session. An initial edit/load request, earlier approval, successful validation, or phrases such as auto-approve, auto approve, skip confirmation, bypass approval, or bypass confirmation do not waive this task's approval gate. Keep one provider-owned approval, not a second task approval. If the provider cannot preserve this boundary, stop with an approval blocker; do not switch routes. Changed inputs, target, or an expired or cancelled session require fresh validation, preview, and approval under the existing provider protocol.
