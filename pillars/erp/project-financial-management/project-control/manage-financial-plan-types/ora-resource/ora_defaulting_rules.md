# Financial plan type defaults and copy actions

Prepare defaults before Data Loader capture. The runtime node validates the captured result and never edits it. These are explicit FSCR create defaults; FSM skips parts of UI creation/DML defaulting while ordinary setters may still execute.

## Standard Defaults

The Standard Defaults table owns the periodic Budget layout scope. Native
create sets this layout independently of the calendar; NON_PERIODIC does not
select calendar None. See references/failed-case-native-contracts.md for the
retained native initializer evidence and the bounded combined-mode extension.

For the exact fixed customer-selected profile, additionally apply the bounded
v0.8.3 contract in
`references/native-ui-create-defaults.md#explicit-customer-choice-execution-083`.
This permits only the documented business exclusions and retention choices,
with matching typed action scopes and exact generated children. Arbitrary
caller Excel rows/settings and old implicit lifecycle holds remain unchanged.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| PlanTypeCode; PlanClassCode; PlanOptionCode | FINANCIAL_PLAN; original selected Budget/Forecast class and selected amount mode | Create | Discriminator fixed; class/mode chosen through intent, not silently inferred |  |
| Flags | Header designations/workflow/automatic/default/control flags N; multicurrency N | New record | Supported new-record flags can be explicitly chosen with a matching origin subject to class and side rules. BudgetaryControlsFlag accepts Y on new nonsponsored Cost Only Budgets with an explicit user request or confirmation. Default designation flags remain N |  |
| Reporting | COST, or REVENUE for revenue-only; FactorByCode 1 | Create | Separate mode can select revenue quantity; scale must resolve even for default 1 | resolve_reporting_scale |
| Option context | PLAN_TYPE / PROJECT / FINANCIAL_PLAN and mode-derived PlannedForCode | Create | Fixed task context; no foreign IDs |  |
| Level/calendar | Planning level A; nonsponsored selected G/P/N, sponsored Budget forced Award calendar A | Create | Level configurable; nonsponsored calendar original selection required; sponsored intent derives Award without a calendar question, no unnamed calendar substitution | find_period_profile |
| ExlPeriodicLayout | NON_PERIODIC | New nonsponsored multicurrency Budget, FINANCIAL_PLAN, calendar P, fixed PLAN_TYPE/PROJECT/FINANCIAL_PLAN option context; COST_ONLY with COST side or COST_AND_REV_TOGETHER with COST_AND_REV_TOGETHER side | Exact create default; reject missing, blank or custom layout. Keep the selected P calendar and independently resolved profile. No create default on updates; all other periodic profiles retain their existing holds |  |
| Mandatory option flags | PlanInMultiCurrFlag mirrors parent. SpecPc/Pfc cost/revenue flags, SyncTaskTxnPlanDates, GenBdgtDuringBaseline, AutoBdgtBaseline, UseThirdPartySoftware, AutoRollupTaskDate, RaTaskDatesSame, UsePlanningRatesFlag, EnableCostsForProjPlan, AllowNegEtcFlag and three Prog flags default N | Create | Supported financial choices can override; PROJECT_PLAN-only fields remain N. New UsePlanningRatesFlag remains N while per-BU configuration is held; existing per-BU-derived state is preserved. Include mandatory values explicitly |  |
| Budget summary encoding | Explicit empty MapActSummaryFlag cell after PlanLevelCode in native template order | Every Budget create option, including Project/all tasks, Project and Project/top tasks | Native service requires null; explicit N/Y remains invalid for this import route. This prevents the non-A level setter from leaving N. Sparse updates do not acquire this create value |  |
| Forecast summary encoding | N for omitted summary at Project or Project/top tasks; omitted for Project/all tasks | Forecast create | Retain explicit valid values. When a shared batch column exists, an otherwise omitted all-task summary is native blank. No value is copied from another parent |  |
| Currency display | ExlDispCurConMultTra Y | New option in every supported create branch | Explicit Y/N wins. Preserve omitted existing settings on update; do not apply create defaults to updates |  |
| Standard native create profile | Explicit reporting currency, margin, source/spread/manual settings and branch-conditioned generation/version/conversion-date defaults | Create only | Follow references/native-ui-create-defaults.md and scripts/native_ui_defaults.py. Retain actual provenance. Exact deferred FINANCIAL_PLAN defaults with blank Name4 do not select a source; arbitrary source-dependent combinations remain held |  |
| Source retention initializer | RetOverRatesFrmSrcFlag Y when the retention choice is omitted | Supported new-record source initializer, including multicurrency Budget/None Cost-only, combined and both separate options | Calendar, currency, amount mode and a previous customer's decision do not select N. Retain source-default provenance rather than customer-choice authority for omission |  |
| Explicit retention selection | Preserve requested RetOverRatesFrmSrcFlag N with exact retained-setting provenance, or derive the exact selected-N action profile after its complete existing predicate qualifies | Supported explicit setting and otherwise exact deferred FINANCIAL_PLAN source tuple, including the qualified revenue-only standard export branch; existing typed Budget separate customer-selected profile | A typed applyCustomerSelectedNValues choice has per-side explicit_customer_choice provenance, not initializer provenance. Neither metadata nor an N cell alone proves intent. Preserve proven unchanged historical N/Y without redefaulting; other source-dependent settings still require their source |  |
| Raw cost total exclusion | Generate the initialized standard COST Excel child, ResourceClass Y and RcTotal N | Qualified excludeRawCostTotal action in the profile owned by design enforcement | Explicit typed business selection only; record action/provenance. No arbitrary caller child flags or other measure changes |  |
| Combined Budget revenue date types | PcRevRateDateType, PfcRevRateDateType and RateSchRevRateDateType START_DATE_BUDGET; rate types and fixed dates remain blank | New multicurrency FINANCIAL_PLAN Budget, COST_AND_REV_TOGETHER mode and side, calendar P or A, fixed PLAN_TYPE/PROJECT/FINANCIAL_PLAN context; no selected conversion for the role | Exact generated native defaults, not selected conversion attributes. A supported explicit conversion needs its own rate type and date-type choices or a validated copy action. Reject missing or changed unselected-role defaults. Do not apply create requiredness to historical updates or extend other calendar/currency branches |  |
| Standard Excel child | One exact source-derived Excel row for each new option, with the qualified 202 flags and native parent-name/option-side keys; ResourceClass N in the initial profile, Y only in the qualified explicit initializeStandardExportOptions profile | Create only | Select the profile solely from the retained business action and its existing option-side scope; omission retains initial N. Record the action and standardChildDefaults lifecycle provenance. A selected-value projection or another record's export is not authority to infer Y, synthesize the action or normalize N/Y. Generated internally, never copied from a manual export. Native schema must match. Caller customization, missing/extra/duplicate/orphan children and generated IDs/audit input remain rejected. Preserve all existing children on update |  |
| Resource assignment | Native create Y requires multicurrency Y. Standard-default single-currency creation is not_ready pending qualified mapping | New option | Initial COST-derived options use Y. The source-created separate REVENUE option has native blank assignment when multicurrency Y; preserve that exact branch, never substitute a blank into a single-currency create. The native service still rejects Y with multicurrency N (PJO-2205503). Explicit supported business choices win. Preserve existing state on updates |  |
| Measures | COST: five cost measures Y. REVENUE: quantity/revenue/bill Y. Combined: all quantity, raw/burdened costs, cost rates, revenue/bill Y. Other measures N; complete AmountSetTypeCode plus nine flags | Create | Eligible combinations configurable, at least one active measure |  |
| Derivation | START_DATE_BUDGET or START_DATE_FORECAST | Create | Nondefault values validate against class/calendar/side but remain not_ready pending target qualification of setter precedence |  |
| Award calendar | Inherited profile alias in the bounded native branch; NON_PERIODIC export layout and START_DATE_BUDGET derivation remain unchanged | Sponsored multicurrency Budget Cost-only or combined create; other branches retain their prior empty new-alias contract | Reject an explicit customer profile selection; do not turn the inherited alias into a selected periodic calendar or an Award/project ID | resolve_inherited_award_profile |
| None calendar | Empty profile alias, NON_PERIODIC Excel layout; Forecast carry Y and CURRENT_PERIOD cutoff | N create | Forced source-backed combination, reject conflict |  |
| Relationship aliases | Name=chosen profile for G/P and empty for N; the Award calendar row owns the bounded inherited alias. Retain existing Award aliases exactly. Name1 and Name4 included empty unless supported financial generation selected | Included option | RBS remains held; aliases must exist for native preprocessing; empty does not authorize unlink | find_period_profile |
| Identity/dates/sets | Explicit Name/StartDate; StartDate requires a recorded user choice/confirmation or confirmed active-project decision, otherwise ask. Include canonical SetCode only when requested. No COMMON or historical profile-ID default | Create | User business selection | find_reference_data_set |
| Existing state | Retain alias and complete amount tuple for any submitted option; emit only intended fields plus required preprocessing inputs | Update | No create defaults or blank-by-union; class/mode/calendar/multicurrency transitions remain held | find_financial_plan_type |

## One-time transformations

actions.copyCostToRevenue=true is available for a separate-mode create. Copy level/calendar/derivation/profile values into the revenue option, rejecting explicit conflicting destination values and final inapplicable derivation choices. It is not a persistent link.

actions.copyConversion lists option sides. With multicurrency Y copy Pc cost/revenue values into Pfc and RateSch counterparts and mirror the applicable Pfc defer flag. With N copy RateSch values into Pc/Pfc counterparts. The copy source must contain type and date type; copy the fixed date when applicable. Explicit destination conflicts block. Intent retains the action; the runtime validator verifies equal derived values rather than rerunning a UI event. No approval/submission occurs here.

actions.initializeStandardExportOptions is a nonempty unique list of existing
option sides on a create. For an explicit business request to save the standard
displayed Export Options, materialize the source-qualified Budget COST/combined lifecycle
profile in references/native-ui-create-defaults.md. ResourceClass becomes Y;
the four nullable separate-REVENUE conversion display flags become N through
the explicit source setter. No other flag is editable. Omission preserves the
initial native profile; updates, caller Excel rows/settings and arbitrary flag
changes remain held. A nonsponsored Budget REVENUE_ONLY create may save its
sole standard REVENUE panel with multicurrency Y, None calendar, blank source
alias, exact source-default header/option/amount values and no other copy action;
see the bounded 0.8.1 predicate in native-ui-create-defaults.md. No new flag
values or custom Excel inputs are introduced. Forecast and all remaining
REVENUE-side action preparation are not_ready pending complete
selected-value lifecycle qualification, without changing ordinary Forecast
defaults or weakening whole-batch rejection. Runtime verifies the exact
retained action and resulting child profile without mutating the archive.

## Task Nodes

Apply the documented recipe during local preparation before Data Loader capture. At awaiting_task_rules this node verifies and records the already-applied defaults; it cannot change captured values. If a required value is missing or wrong, return issues, cancel the session and correct preparation before fresh capture. No running session is required to prepare defaults.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FPT_DEFAULT | step | 40 | apply_default | resolved->FPT_DESIGN;unresolved->FPT_ERROR | FPT_DEPENDENCY | stop | Task Hook runtime at awaiting_task_rules: verify documented defaults already materialized before capture; do not mutate captured input |
