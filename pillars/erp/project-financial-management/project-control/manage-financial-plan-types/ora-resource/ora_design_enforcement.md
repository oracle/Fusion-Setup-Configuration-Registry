# Financial plan type design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 10 | Operation/intent | Resolve supported new class/mode/calendar or sparse existing mask; reconcile every recorded original request |
| 20 | Data and references | Validate native bytes, aliases/tuples and complete same-target evidence; no defaults at capture time |
| 30 | Readiness | Require no issues or missingDependencies; return ordered findings to the same live core session |

## Design Rules

Enforce the exact ExlPeriodicLayout create default and applicability owned by
the Standard Defaults table in ora_defaulting_rules.md. A missing or conflicting
value fails that profile. Other periodic-layout customization holds and
historical update-preservation rules remain unchanged.

Enforce the Combined Budget revenue date types rule owned by Standard Defaults
in ora_defaulting_rules.md. Validate original explicit conversion choices before
allowing a generated date-type-only triplet; generated defaults cannot supply a
missing customer choice. Preserve the existing validated copy-action contract.

Apply the narrow planning-currency cost setup-date exception in
`references/failed-case-native-contracts.md` before interpreting the general
conversion rule below. It changes only R23-b's source-qualified requiredness;
it does not waive a validation finding. R10-c's non-A/Y summary combination is
explicitly rejected by the native FinancialPlanTypeServiceAM doDML guard and
must remain rejected here, even when an earlier UI pending-value flow saved it.

The Excel-child route gap below concerns arbitrary caller customization. The
exact fixed customer-selected profile in
`references/native-ui-create-defaults.md#explicit-customer-choice-execution-083`
is internally generated and separately qualified by both typed actions and all
header, option and 202-field child checks; it is not a waiver of that gap.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any operation | Error | find_financial_plan_type | Missing target/baseline/receipt, invalid native schema, exact/near collision or unresolved requested choice | Obtain correct evidence and correct preparation before fresh capture | No |
| G/P profile | Error | find_period_profile | Wrong calendar, incomplete selected children/anchor or date coverage failure | Select a compatible complete profile; apply the same FSCR coverage policy to relevant EndDate updates | No |
| Inherited Award alias | Error | resolve_inherited_award_profile | Missing or unqualified derivation authority, mismatched generated alias, or customer-supplied nonblank Award profile | Apply the Award calendar default only after qualified resolution; keep selected-profile refusal and update preservation separate | No |
| Create provenance | Error |  | Missing date origin or unexplained header override; workflow treated as approved-budget designation; missing/contradictory project decision | Ask for From Date or retain its confirmed project decision; keep approved budget flags N unless explicitly requested/confirmed; show inputOrigins before core preview | No |
| New header | Error |  | Budget primary/Forecast flags, Forecast approved-budget flags, AutoSubmit without primary cost, workflow with AutoApprove, designations without the corresponding cost/revenue side, sponsored Forecast, mixed sponsorship or unsupported default/control branch | Respect class and side applicability. Enable the budgetary controls header flag only for a new nonsponsored Cost Only Budget with a retained explicit user request or confirmation | No |
| Measures and planning level | Error |  | No applicable measure, non-N inapplicable measure, invalid COST/REVENUE/combined tuple, Any non-null Budget MapActSummaryFlag (including explicit N or Y; the native Budget create import requires an explicit null cell), Forecast Y summary association outside project/all-task level A, or manual spread outside G/P | Cost supports quantity/raw/burdened/rates; Revenue supports quantity/revenue/bill rate; combined supports all quantity plus cost/revenue/rates. Preserve A project/all tasks, P project and T project/top tasks meanings; never interpret UI indices as native codes. Never default or coerce a Budget summary flag to N. Sparse Budget updates omit the field and preserve an unrequested retained value; Forecast N remains valid and Forecast Y requires level A. Native create AsgnResInSingleCurrFlag Y requires multicurrency Y (PJO-2205503); the single-currency standard-default mapping remains held pending qualification, without substitution. Unchanged historical update values remain preserved | No |
| Generation choices supplied | Error | resolve_task_choice | Open Commitments outside a cost-capable Forecast, retain-manual-lines without a resolved existing financial source, or revenue method on a cost-only option | Resolve the applicable target generation choices; resolve a source only when Name4 is supplied/required. Do not add a per-BU RATE_BASED exclusion to the PLAN_TYPE binding | No |
| Name4 financial source supplied | Error | resolve_generation_source | Source/version/class/availability conflict, expired source, new/self-source qualification unresolved, or other source kind requested | Use an existing same-task FINANCIAL_PLAN source. Budget versions use working/baselined classes and Forecast uses working/approved classes; new/self or other source kinds retain their declared qualification boundary | No |
| Reporting | Error | resolve_reporting_scale | Unresolved scale, invalid B/R margin or PC/PFC reporting role, or quantity source incompatible with amount mode | Resolve the scale code. Quantity source is REVENUE for revenue-only, COST or REVENUE for separate mode and COST otherwise; do not coerce meanings/numbers into lookup codes | No |
| Translation | Error | resolve_languages | Language differs from SourceLang, either identity is uninstalled/unresolved, supplied self-source text conflicts with the header, or an added-language/rename relationship is requested | Support one self-source create row. Derive omitted Name/Description from header before capture; do not guess a language or add translation operations | No |
| Conversion | Error | resolve_conversion_type | Wrong field family, User type, absent active fixed date, wrong class code, explicit deferred-role attributes, incomplete applicable setup-level attributes when transaction-currency rows are included, or inconsistent copied values | Spec*AtProjLevel=N defines attributes here and Y defers to project; resolve canonical values and materialize a one-time copy before capture | No |
| Sponsored Budget | Error | resolve_task_choice | Missing sponsored intent, non-Award calendar, mixed A/non-A options, Forecast, selected new profile or changed existing Award profile alias | Supported sponsored Budget profiles use the same runtime validation and core preview/approval route. The standard single-currency assignment mapping remains held, including sponsored requests; never infer an exception from amount-mode support. Preserve native context and existing state; do not reinterpret the request as nonsponsored | No |
| Raw cost total exclusion profile | Error | find_period_profile | excludeRawCostTotal outside new nonsponsored multicurrency Budget COST_ONLY/COST, Project accounting calendar, compatible selected profile, standard header/option defaults and exactly the two required selection actions | Permit only the source-qualified standard initialized COST child with RcTotal N. Retain the existing schema, reference, exact-child and whole-batch guards; other customizations remain held | No |
| Existing edits | Error | find_financial_plan_type | Rekey, class/mode/calendar/multicurrency transition, unlink/clear, new option shape or replacing an unrequested child | Sparse merge with required preprocessing aliases/tuple only; separate unsupported operations | No |
| Qualifying derivation | Error |  | Nondefault NTP derivation whose calendar-setter persistence is not yet target-qualified | Return the named qualification hold; controlled nonproduction evaluation follows the existing core explicit-waiver/approval rules, never an invented pass flag | No |
| Configured flexfield values | Error |  | Any requested configured option value loading remains unqualified, including when independent configured metadata has resolved its column | Keep native value-loading, validation and deployment applicability distinct from configuration diagnosis. Retain complete intended context/segments and use the declared complete manual handoff. No customer-specific mapping, metadata success or pass assertion waives the hold | No |
| Duplicate operation | Error |  | Native Duplicate has no supported execution contract in this create/update route | Preserve its source/target intent and declared reset semantics for complete manual handoff. Do not reinterpret it as an ordinary create, copy a comparison export or relax Budget summary/Excel child guards to imitate a different lifecycle | No |
| Absolute budget controls | Error |  | Exact-name update adds Project and Project–Top Task controls to an enabled nonsponsored Cost Only Budget with no saved controls | Require both COST child identities, Absolute level and a user-selected, qualified default conversion rate type for each. Preserve the existing header and option settings. | No |
| Route gap | Error |  | Enhanced actuals fields, Project Resources Status, RBS, BU/rate schedules, Excel child, default-award replacement, budgetary control settings outside the supported Absolute pair, changing a saved budgetary controls flag, default replacement, rename or deletion requested | Capture all requested values and use the declared shared.common.manual-tasks guidance route for the complete requested setup; do not create a partial automated substitute or fabricate an endpoint/column | No |
| Preservation/readback | Error | find_financial_plan_type | Requested row skipped/ignored or unrelated baseline value changed | Inspect row logs and compare a fresh independent export; no whole-package rollback assumption | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_financial_plan_type | All operations | Exact FINANCIAL_PLAN identity and complete retained state | ora_reference_lookups.md |
| find_period_profile | Periodic profile or relevant date edit | Matching calendar, dates and complete selected grouping | ora_reference_lookups.md |
| resolve_inherited_award_profile | Bounded Award create default | Qualified inherited alias and derivation provenance | ora_reference_lookups.md |
| find_reference_data_set | Assignment supplied | Canonical accessible SetCode | ora_reference_lookups.md |
| resolve_reporting_scale | Option submitted | PJF_DISPLAY_FACTOR code | ora_reference_lookups.md |
| resolve_conversion_type | Conversion supplied | Canonical ConversionTypeId | ora_reference_lookups.md |
| resolve_task_choice | Any lookup-backed field supplied | Qualified target codes/meanings and branch eligibility | ora_reference_lookups.md |
| resolve_currency | Currency supplied | Active code/name and application date | ora_reference_lookups.md |
| resolve_languages | Translation supplied | Installed language/source codes | ora_reference_lookups.md |
| resolve_generation_source | Financial source supplied | Exact source class, availability and version domain | ora_reference_lookups.md |

Runtime binding begins only after local preparation and actual core startup. Use captured nativeSources as the submitted-value authority. Separate evidence is passed in memory; never reopen or repair the load source, fabricate a core event, save a live event for replay or substitute a browser/direct importer. Changed payloads cancel capture and require new validation and approval. Local readiness never grants execution approval.

For create batches, apply every design rule independently to each parent and its children. Newly requested peer records do not establish reference authority for each other. Generation sources must already resolve against the same qualified complete baseline. Keep all existing designation/replacement and unsupported-transition holds. A valid subset cannot override a failed record or authorize a partial package.

Currency display on new options supports both selected and unselected choices. Changing ExlDispCurConMultTra on an existing option remains held pending verification of its interaction with persisted Excel measures; an omitted existing value is preserved. The create option does not expand Excel-child customization.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FPT_DESIGN | step | 50 | design_enforcement | valid->FPT_GATE;blocked->FPT_ERROR | FPT_DEFAULT | stop | Task Hook runtime at awaiting_task_rules after captured-input, reference and default verification |
