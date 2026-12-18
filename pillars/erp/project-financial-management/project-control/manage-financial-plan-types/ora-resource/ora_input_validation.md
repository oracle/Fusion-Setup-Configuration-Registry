# Financial plan type inputs and invariants

## Supported operation contract

Create one custom FINANCIAL_PLAN, or a nonempty create-only batch with one independently specified parent per request: nonsponsored Budget/Forecast or sponsored Budget, Cost only, Revenue only, cost/revenue together, or separate cost/revenue options. Nonsponsored uses Accounting (G), Project Accounting (P), or None (N), with explicit retained original selections. Sponsored requires intent.projectType=sponsored, Budget and Award (A) on every option; no Forecast or mixed A/non-A option shape. The helper records the forced Award calendar when omitted. Omitted projectType preserves the nonsponsored create default. Add reference-data sets only if requested; an empty assignment collection is valid. Optional supported choices include measures, planning level, workflow/designations for the new record, reporting, financial-source generation settings, conversion attributes, an installed self-source translation and transaction currencies. The budgetary controls header flag accepts Y only on new nonsponsored Cost Only Budgets when the matching retained setting has a user request or confirmation origin. Budgetary Control Settings child rows remain unsupported.

Update an existing exact-name FINANCIAL_PLAN using Description/EndDate and/or existing option values, additional set assignments and currency rows. Preserve class, amount mode, calendar and multicurrency context; changing these is a different operation. Existing alias unlink, scalar clearing, translation edits/rename, deletion, default/default-award replacement, other budgetary control changes, DFF, RBS, BU/rate schedule and Excel-child configuration remain held. Project Resources Status and the two enhanced actuals flags have no field in the selected native route. New conversion attributes may use the single-currency RateSch or multicurrency Pc/Pfc families; direct plan-version exchange-rate inputs are excluded.

For a nonsponsored Cost Only Budget whose baseline has budgetary controls enabled and no saved control rows, add exactly two `ORA_PJO_FIN_PLAN_TYPE_XCC_OPT.csv` children under the existing COST option. Use native `ControlBudgetCode` values `P` for Project, observed in the current XCC export format, and `P_TT` for Project–Top Task, documented in [Oracle's Control Budget business object](https://docs.oracle.com/en/cloud/saas/financials/26c/fabof/bo_oraErpCoreBudgetaryControlSetup_ControlBudget.html). Both rows require `ControlLevelCode=ABSOLUTE` and a user-selected `DefaultRateType` resolved against the target's qualified conversion-type collection. Retain all four selections in intent by option and control budget code. Omit tolerance fields. The native import mask includes the existing option's link and preprocessing aliases without changing its settings.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Native task package and target | Exact-task metadata, eight supported members, metadata-derived headers/types/paths, native keys, HTTPS target | Do not prepare or capture an incomplete package | Acquire missing template/baseline through the declared exporter; reject malformed or incompatible inputs | Every create/update | find_financial_plan_type |
| Parent identity and dates | One exact Name per request; create StartDate per parent; optional Description and EndDate | Ask for missing business inputs | Retain the selected name and confirmed dates; normalize ISO request dates before capture | Every create/update; StartDate required for create |  |
| Retained request | intent.planClass, planningAmounts, projectType when sponsored, per-side calendar choices and settings; unresolved list empty | Keep request unresolved | Retain each original choice and its canonical value before preparation | Create; supplied settings on update |  |
| Create input origins | Matching settings for StartDate, supplied EndDate and header default overrides; origin/reference and confirmed active-project decision evidence where selected | Reject unexplained values | Follow references/input-origins.md; never invent a confirmation or project decision | Create dates and header overrides |  |
| Planning option shape | Exact option rows for the selected amount mode; complete native amount tuple and mandatory option fields | Reject incomplete option shape | Materialize create defaults before capture; retain required native aliases and tuples on sparse edits | Included planning options |  |
| Native resource-assignment create dependency | AsgnResInSingleCurrFlag Y only with multicurrency Y | Block incompatible explicit/captured creates; hold omitted single-currency standard default as not_ready | Qualify a supported default-equivalent native mapping; do not substitute N, null or omission or apply create validation to unchanged historical update values | Create options |  |
| Child setting identity | member, field, option, value, requested and optional native-key identity map | Do not choose an arbitrary child row | Infer parent from the package and option from the setting; use the field value when it is a key, or supply remaining native keys such as SetCode or TxnCurrencyCode | Every recorded child setting; multiple rows may share an option |  |
| Reference selections | Selected profiles, sets, scales, task choices, conversion types, currencies, languages or generation source | Return not_ready for unresolved evidence | Use only the applicable resolvers in Dependency-Aware Validation below | Only when the corresponding field/relationship is included |  |
| Artifact destination | Explicit existing project root, matching project state identity and new ZIP path inside its artifacts directory | Reject before reading setup inputs | Select/create the intended artifact directory; use the task-local preparation path preflight | Preparation, including dry-run |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Exact parent identity or retained state is needed | Unqualified/incomplete evidence cannot establish create absence or update identity | Resolve the exact financial plan type and retained state; handle design eligibility in ora_design_enforcement.md | find_financial_plan_type |
| A periodic profile is selected or relevant periodic EndDate changes | Missing selection/evidence is unresolved; invalid selected relationship blocks | Resolve the compatible complete profile; apply profile eligibility policy in ora_design_enforcement.md | find_period_profile |
| Set assignments are supplied | Each selected native SetCode must resolve; an empty assignment collection needs no set lookup | Resolve every explicitly selected set | find_reference_data_set |
| Reporting scale is supplied, including a create default | Scale remains unresolved until qualified | Resolve its canonical code; do not coerce a display meaning into a code | resolve_reporting_scale |
| A lookup-backed task choice is supplied or candidates are requested | Missing/invalid evidence is unresolved rather than proof of an invalid choice | Resolve the exact target choice under the selected branch | resolve_task_choice |
| Applicable conversion RateType is nonempty | Missing/invalid type evidence blocks readiness | Resolve the conversion type; keep role/class/date policy in design enforcement | resolve_conversion_type |
| Transaction-currency rows are supplied | Currency identity/eligibility and application-date evidence are required | Resolve each included currency | resolve_currency |
| A translation row is supplied | Both language identities must resolve | Resolve Language and SourceLang separately | resolve_languages |
| Name4 generation source is supplied | Source remains unresolved until its retained setup identity is established | Resolve the financial source; apply source/version eligibility in design enforcement | resolve_generation_source |

## Field Validation

During create preparation, after resolving class, amount mode, side and calendar,
reject explicitly all-off or explicitly inapplicable amount selections,
nonblank Budget summary association, an explicitly selected Award profile, and
Budget open commitments before generating option defaults. Share these exact
predicates with final native validation; do not infer selections from omitted
or partial fields. Reference/date/copy checks retain their qualified stages.
An explicit resource-assignment choice retains full native validation. This
early semantic stage neither removes issues from completed native rows nor
bypasses the single-currency default qualification hold or any bulk/update guard.

Requested create identity and profile selections use a separate read-only
qualified-reference phase before native-default eligibility. It shares the
complete final checker's identity/profile predicates and receipt qualification;
it does not select business values, skip native validation or expose a bypass
flag. Unqualified authority returns not_ready with its original dependency or
qualification reason. Only a successful qualified read can establish a
collision, calendar mismatch or coverage rejection. Explicit assignment
requests keep full native validation. All remaining reference, native,
translation, update and whole-package checks still apply.

Fixed-date requiredness has one separately source-qualified setup exception:
new nonsponsored multicurrency COST_ONLY Budget/COST with Project Accounting
may leave the planning-currency cost fixed date blank. See
`references/failed-case-native-contracts.md`; the rate type/date type must still
resolve, supplied dates must parse, and all other fixed-date guards remain.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact Name and text limits | Require each exact nonblank Name up to 240 characters and Description up to 2000; no identity trimming or case-fold substitution | Parent supplied |  |
| Date representation and order | Native dates use YYYY/MM/DD; normalize ISO request dates before capture; finite EndDate must be after StartDate on create or an actual date change. Preserve untouched legacy equal-date ranges on unrelated updates | Dates supplied |  |
| Native schema and types | Reject unknown columns, unsafe/duplicate ZIP members, incompatible metadata, malformed types, duplicate/orphan native keys or wrong task/target | All package and reference inputs |  |
| Known but held option storage | Recognize only exact Attribute1 through Attribute30 and AttributeCategory as configured-flexfield storage, without accepting their value loading; use the design-owned gate and error-owned qualification diagnostic. Unrelated held columns, unknown fields and native schema checks retain their existing behavior | Attempted option cells in preparation or captured validation |  |
| Intent/settings shape | Require string member, field, option and value plus nonempty original requested text. Optional origin is user_request/user_confirmation/project_decision; confirmations/decisions require a reference. Optional identity is a string-valued map of native keys for that member | Retained request supplied |  |
| Action placement and retention | Supported preparation actions belong at each single-record request root, including each requests item in a batch. If intent.actions is present it must be an object, and a nonempty retained action map must exactly match request.actions. Reject malformed maps with INVALID_INTENT_ACTIONS and misplaced/conflicting maps with MISPLACED_OR_CONFLICTING_INTENT_ACTIONS before reference/default processing; never silently discard a recorded business action. Return the validated root action map in retained intent.actions | Single and bulk preparation requests |  |
| Exact retained-setting match | Select by the complete native row identity; reject conflicting parent/option/key values, unknown selector keys, missing rows, ambiguous selection and changed/omitted values. Preserve legacy singleton settings only when the selected row is unique | Every retained setting |  |
| Explicit unselected-source retention | RetOverRatesFrmSrcFlag N differing from the documented create profile requires an exact intent.settings member, field, option and N value with nonempty original requested text. Reject missing or mismatched provenance; retain the otherwise exact deferred source tuple | Explicit retention choice with blank Name4 on create |  |
| Typed raw cost total exclusion | excludeRawCostTotal is exactly the COST list and requires initializeStandardExportOptions exactly COST. Retain both at the request root and in returned intent; reject malformed scopes and update actions. Caller Excel rows/settings remain rejected | Requested bounded export selection |  |
| Amount-mode cardinality | COST_ONLY has COST; REVENUE_ONLY has REVENUE; COST_AND_REV_TOGETHER has one combined option; COST_AND_REV_SEP has COST and REVENUE | Included option shape |  |
| Currency-display input | Accept ExlDispCurConMultTra as a Y/N option field on create, including explicit N. Retain an explicit choice in intent.settings with its original business request. Reject blank or other values; preserve existing values on update | New planning option |  |
| Budget summary native cell | Require MapActSummaryFlag to be present for Project or Project/top-task Budget creates; its empty value is materialized before capture. The create recipe emits the null for all Budget options to keep batch masks consistent; existing all-task create packages may still omit it. Apply summary applicability rules in design enforcement | Budget create |  |
| Native option values | Require the complete ten-field amount tuple, Y/N flags and valid field enums; enforce measure, class, calendar and side applicability in ora_design_enforcement.md | Planning options and flags supplied |  |
| Branch and calendar input | Retain original branch/calendar selections; reject unknown codes and recorded-choice conflicts. Apply sponsored and profile policy in design enforcement | Create or an explicit branch/calendar choice |  |
| Conversion field shape | Require canonical type/date-type fields and a valid Fixed Date when that date type is selected; role applicability and deferred/setup polarity are design rules | Applicable conversion fields supplied |  |
| Reporting/generation field shape | Require canonical scale, quantity source, reporting role, margin and generation codes; class/side/source eligibility is enforced by design rules | Reporting/generation settings supplied |  |
| Translation shape | Accept at most one supported self-source create row with language identities and text fields; no implicit added-language relationship | Translation supplied |  |
| Sparse update mask | Retain mandatory preprocessing aliases/amount tuple for included options, preserve omitted fields and never introduce blank cells by joining heterogeneous masks | Update |  |
| Batch envelope and coverage | `requests` contains only existing create request shapes. Precheck structurally readable parent Names for trim/casefold identity collisions before per-record holds, preserving original values. Captured batch intent has exactly one `records` entry per exact parent Name and no extra entries. Reject empty/nested batches, mixed operations and bulk updates; retain aggregate validation | Bulk create |  |
| Batch identities and relationships | Parse the complete native package first. Reject exact or trimmed/case-folded parent collisions, duplicate native child keys and orphan/cross-parent option links. Repeated option/set/currency keys under different parents retain their own parent identity | Bulk create |  |
| Shared CSV column masks | Apply defaults and validate each record before aggregation. Omitted create Description/EndDate, option GenActAmtsThruCode and nullable all-task Forecast MapActSummaryFlag may be encoded as blank with per-record provenance. Conversion fields may be blank only for a wholly unrequested conversion role or an inapplicable fixed date under an explicit non-fixed date type. Never fill missing required conversion pairs, borrow another record's values or blank update fields. All other differing masks remain BATCH_MIXED_MASK_HELD. Revalidate the actual aggregate package | Bulk preparation |  |
| Whole batch readiness | Every parent partition must pass the existing validators using the same complete baseline and qualified evidence. One blocked or not_ready record blocks the batch. Never turn skipped records into a passing subset | Bulk captured validation |  |
| Safe output path | Refuse another project, reusable source, _template, traversal, existing output or symlink paths; require an existing artifact parent directory | Before input processing, including dry-run |  |

The helpers return blocked for invalid business/native data and malformed requests. Missing or unqualified baseline, period-profile or paginated-collection authority is not_ready; it cannot establish an invalid customer reference. Other lookup adapters retain their own fail-closed contracts. Named setting-specific qualification holds are also not_ready. ready_for_preview means only that deterministic task gates closed; it is not approval, terminal success or business verification.

## Task Nodes

The bounded PcCost FIXED_DATE/no-child create profile is defined in
references/failed-case-native-contracts.md. The public native validator derives
its own parent/option currency count from actual submitted rows. Unknown
presence stays strict; any real currency child retains fixed-date requiredness.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FPT_VALIDATE | step | 10 | validate_input | valid->FPT_LOOKUP;invalid->FPT_ERROR | none | stop | Task Hook runtime at awaiting_task_rules using that session's captured records/nativeSources; not collection or pre-capture preparation |
