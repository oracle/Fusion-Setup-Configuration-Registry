# Native UI create defaults

Source-qualified on 27 November 2026 through the user-authorized Oracle Code Search browser. Source series `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`; the page reported an index update of 27-Nov-2026 04:11:42 UTC. Target runtime qualification still requires the ordinary fresh template, complete baseline, reference receipts, guarded import and independent readback. Source review is not acceptance evidence.

Native source component: `fusionapps/prj/components/projectsFinancials/control/financialPlanOptions/`, series `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`. This is a provenance locator, not an FSCR file or runtime URL.

## Why explicit defaults and children are necessary

`protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanTypeEOImpl.java`, create 408–655, excludes `ProjectPlanTypeServiceAM` and `FinancialPlanTypeServiceAM` from UI initialization. The UI branch creates a COST option and its ExcelOptionsResultEO, initializes flags, and calls `defaultFpOptions("CREATE_PLAN_TYPE",null,null)` at 643. FSM does not run that UI create branch.

`PlanTypeService/applicationModule/FinancialPlanTypeServiceAMImpl.java` under the same protectedModel source tree resolves option and Excel identities at 650–700, then reads the XML and resolves generation sources at 806–816. `updatePoGenSrcPlanTypeId` 903–918 resolves Name4 only if nonempty. Exact standard deferred source defaults and an explicitly selected source are different native states. A named source must still be independently resolved and eligible.

## Source-derived options

Explicit retain-override N with the otherwise exact unselected financial-source
tuple is supported in version 0.8.13 only with matching original setting
provenance. This does not replace the initializer Y or convert an observed
posted-selection value into a universal default. Historical baseline-proven
N/Y remains preserved. See [native capability contracts](native-capability-contracts.md).

### Inherited Award profile alias

Version 0.8.12 qualifies the bounded inherited alias through
resolve_inherited_award_profile. See [the initializer, seed and display
trace](award-alias-and-date-display.md). An absent customer selection is separate
from the generated native alias; no alias name or target numeric ID is fixed.

Create and explicitly edited finite header date ranges require EndDate strictly
after StartDate, matching the observed task UI equal-date rejection. An omitted
EndDate remains open-ended. Sparse updates that do not edit dates preserve an
existing equal-date range; they do not redefault historical rows. Both local
archive validation and reference validation enforce an explicitly edited range.

### Customer-directed N values (0.8.2)

The customer explicitly selected N for the nine reported differing positions on
27-Nov-2026. This decision supersedes the pending SME choice of these prepared
values; it does not prove a universal native default or lift an execution hold.
Those historical scenario-specific choices do not become defaults for later
requests. The source initializer remains RetOverRatesFrmSrcFlag Y when retention
is omitted, including multicurrency Budget/None COST_ONLY COST, combined, and
both separate options. Explicit supported N settings retain their original
member/field/side/value/requested-text proof. The exact typed Budget separate
customer-selected operation below derives N on both sides only after its complete
profile qualifies, and records explicit action provenance. Do not infer either
choice from mode/calendar/currency alone.

With initializeStandardExportOptions on those same multicurrency/None branches,
Forecast COST_ONLY COST uses RcTotal/BcTotal/TotQty N, and Budget separate
REVENUE uses RevEffctRate/RevTotal N. Without the action, the initial Excel EO
recipe remains unchanged. The action profile is versioned v2; all 202 fields
remain exact and caller Excel customization remains rejected. Earlier statements
about unchanged lifecycle candidate flags describe versions through 0.8.1.

This is explicit customer-decision provenance, informed by manual UI observations,
not an export-derived claim of independent native-source qualification. Historical
Y/N retention is recognized only after the update owner establishes the actual
baseline identity and unchanged source-dependent fields. No historical value is
redefaulted. Forecast/separate-revenue lifecycle holds and the whole-bulk,
authentication, reference, schema, update and submission guards remain in force.

### Explicit customer-choice execution (0.8.3)

The customer's nine N choices are valid business choices, distinct from an
assertion that every native UI lifecycle defaults to those values. The native
selected-value writeback supports Y/N Excel flags, including N for unselected
items; retention is an ordinary Y/N setter. Retained complete manual/native
comparison matches 1,010/1,010 child flags and 161/161 option values. That is
capability evidence for the fixed customer-choice profile, not fresh skill
execution or imported/UI parity.

Select this supported business operation with both actions:

```json
{"initializeStandardExportOptions":["COST"],"applyCustomerSelectedNValues":["COST"]}
```

Use both COST and REVENUE in both lists for the separate Budget case. Each list
must be nonempty and unique, and both must cover exactly the same complete
option-side set. No `approved`, `qualified` or general override flag exists.
The typed action retains the explicit customer choice; the owning workflow must
retain the actual request/decision and disclose its provenance before core
preview. The validator never reopens a decision artifact or comparison export.
For the Budget separate profile, preparation applies N as an explicit action
result on both options; omission still prepares Y. Runtime reconstructs the exact
action profile independently and does not borrow a neighboring record's choice.

The hold-closing predicate is exactly create, nonsponsored, multicurrency Y and
None on every option, with FORECAST/COST_ONLY and one COST option or
BUDGET/COST_AND_REV_SEP and exactly COST plus REVENUE. Header flags and quantity
source must match the standard profile. Every option must match the internal
calendar-aware source defaults followed by the exact explicit action values, including its complete amount
tuple. The separate REVENUE assignment value remains native blank. Only the
already supported named-source alias/version relationship is optional:
Forecast stays CURRENT_APPROVED; a named Budget source may select a version
only through the existing reference contract. Source code remains FINANCIAL_PLAN.

Allowed retained settings are ordinary Name/Description/StartDate/EndDate/
multicurrency inputs and per-side Name4/GenSrcCode/GenSrcPlanVerCode/retention
choices matching that exact resulting profile. Other settings or copy/lifecycle
actions remain outside this operation. Independently resolved existing sources
still require exact baseline identity, complete shape, actual source-class
version eligibility and availability. The typed action supplies no reference
authority and cannot turn a failed lookup into a valid source.

Preparation and archive validation share the predicate. Every one of the 202
child values must still equal the exact v2 recipe, including customer N choices
and source-proven null handling; caller rows/settings, missing/extra children
and flag tampering remain rejected. Passing this local predicate cannot skip
input, reference, schema, partial-conversion, date, update, single-currency,
whole-batch or core preview/approval checks. No 0.8.2 recipe value changes here.

Without the additional action, Forecast and separate-REVENUE implicit lifecycle
paths retain their named holds. Other modes/calendars/currencies, sponsored
plans, updates and custom choices do not gain this execution qualifier. One
blocked or not_ready member still prevents a loadable bulk package. Budget
cost/combined and Revenue-only retain their existing separate qualification
paths and do not use this additional action.

This is an amendment from 0.8.2's value-only decision to a new bounded explicit
business operation, not removal or waiver of old unsupported-operation guards.
Fresh independent references, current baseline, actual skill preparation,
immutable bulk validation, official Task Hook/approval and fresh saved-state/UI
readback remain necessary. No new acceptance Pass follows from this contract.

`protectedModel/entity/PlanningOptionEOImpl.java` under the same package:

- 6595–6748: Budget/COST base create; generation source FINANCIAL_PLAN, blank source version/ETC/revenue classification, margin B, reporting currency PFC, retention/spread/manual flags and assignment defaults.
- 6757–7346: amount/class branch defaults. Combined revenue classification RATE_BASED (6913); newly applicable revenue conversion date types follow the current Budget/Forecast class (7004–7013). Separate revenue class-conditioned start-date types (7222–7230), version CURRENT_BASELINED / CURRENT_APPROVED (7247–7253), ETC REMAINING_PLAN (7260), overridden retention Y and revenue classification RATE_BASED (7263–7264), blank revenue margin (7274).
- 7306–7337: Forecast gets REMAINING_PLAN, CURRENT_APPROVED and six START_DATE_FORECAST conversion date types. A date-type-only native default is not a requested conversion setup and must not authorize any other partial triplet.
- 979–1083: calendar/derivation setter, including None Forecast carry and cutoff behavior.
- 6167–6218: native single-currency, summary and currency-child dependencies remain enforced. This work does not qualify single-currency standard assignment defaults.

Version 0.8.11 materializes the combined Budget revenue date-type branch only
within the bounded applicability owned by the Combined Budget revenue date
types row in ora_defaulting_rules.md. Its authority is the retained native
initializer trace at 7004–7013, independently corroborated by saved-state
comparison. A generated date-type-only triplet selects no conversion type or
fixed date. Explicit conversion choices and validated copies retain their
ordinary guards; no exported value is used as a preparation input.

`protectedUiModel/src/oracle/apps/projects/control/financialPlanOptions/protectedUiModel/applicationModule/PlanTypePlanOptionAMImpl.java`, executeVOIterators 1026–1033 and 1439–1445, sets BudgetCreationMethod DEFINE_SOURCE for a new COST_AND_REV_SEP setup. This is not a selected source-plan reference.

Preparation follows the standard new UI lifecycle: initial Budget/COST, then original chosen class and amount mode, then chosen calendar and explicit settings. Explicit supported user choices override defaults. Existing records receive no new defaults. The exact deferred tuple is bounded to its create branch; named references, nondefault source requirements and active conversion checks retain their existing guards.

The deferred generation-source tuple concerns source selection, version and
retention. It does not include an independent supported Forecast ETC choice or
a nonblank resource-assignment edit. Those fields retain their own existing
class, side, lookup, single-currency and clear-value validation. Coupling them
to source retention would introduce an unrelated missing-source rejection on
previously supported inputs. Updates still derive retained source state from
the unique actual baseline; callers cannot assert retained/default status.

## Standard Excel child

`PlanTypeEOImpl.java` create 431–639 initializes 201 distinct attributes. `protectedModel/entity/ExcelOptionsResultEO.xml` declares 198 N defaults; combining them with create setters yields exactly 202 standard flags (including the four nondeclarative PcConCr/PcConRr/PlcConCr/PlcConRr flags and declarative MarPerActAmt).

The 14 initial COST Y flags are BcEffctRate, BcEffectMult, BcTotal, FromDate, PlanningCurrency, PlanningResource, RcEffctRate, RcTotal, SpreadCurve, TaskName, TaskNumber, TillDate, TotQty and UnitOfMeasure. All other qualified flags are N.

A newly created separate REVENUE child differs from the reused initial COST child: PcConCr, PcConRr, PlcConCr and PlcConRr have no XML DefaultValue or IsNotNull requirement and the complete new-revenue setter branch (3832–4085) never assigns them. They remain native blank. Only the initial COST create sets these four N. Blank is preserved explicitly for that new-revenue branch rather than normalized to N.

The parent amount-mode handler provides the remaining branches: COST_ONLY→combined 1978–2070; COST_ONLY→revenue 1693–1764; COST_ONLY→separate creates the revenue child at 3832–3848 and initializes it at 3851–3905. Budget combined adds RevEffctRate/RevTotal/MarginBudget. Budget revenue replaces cost measures with RevEffctRate/RevTotal. Forecast combined/revenue use the exact actual/ETC/EAC flag assignments in those branches. PLAN_CLASS 5063–5127 does not replace the existing COST child, so selecting Forecast cost-only retains the initial COST Excel flags.

`FlaggedForDeletion` is an Excel column-inclusion flag in this entity, not a Fusion row-deletion instruction. No delete operation is added. Generated IDs and audit attributes must never be supplied. Standard children are generated internally; caller customization, extra/orphan/duplicate children, missing required children, unknown schema columns and any changed flag remain rejected. Updates must not synthesize or customize Excel children.

The standard field set is explicit in `scripts/native_ui_defaults.py`. Native schema drift fails closed. Manual record exports remain comparison evidence only; they do not define this recipe.

## Explicit standard Export Options view/save lifecycle

The initial entity recipe above remains unchanged. A separate create action,
`actions.initializeStandardExportOptions`, records the business choice to use
and save the standard displayed Export Options for the selected option sides.
Only a nonempty unique list of sides actually present in the new plan is valid.
It never accepts a caller-defined flag map, Excel child or translated export
answer. Updates reject the action, and arbitrary child changes remain held.

Qualified native source in the same source series:

- `publicUi/.../bean/PlanningOptionBean.java`,
  `getSelectedValuesFromItr` 6810–6818 unconditionally includes Resource Class
  and Spread Curve. The initial recipe already has SpreadCurve Y.
- Its standard cost setter 3509–3515, revenue setter 3967–3971 and combined
  setter 4520–4524 invoke their corresponding selected-value update bindings.
- `protectedUiModel/.../applicationModule/PlanTypePlanOptionAMImpl.java`,
  `updateSelectedValues` 6466–6469 persists ResourceClass Y when RESOURCE_CLASS
  is selected. Lines 6331–6349 explicitly write Y/N for PcConRr, PlcConRr,
  PcConCr and PlcConCr. The getter includes those conversion items only when
  their existing value is Y (6676–6694).

The candidate lifecycle transform starts from the exact standard
202-flag recipe, sets ResourceClass Y, and writes N for those four previously
null separate-REVENUE display flags. Other flags must remain exact. This is an
explicit native UI writeback transformation, not a generic blank-to-N rule.
Without the action, ResourceClass remains N and separate-REVENUE nulls remain
null. Preparation records profile
`pjo-ui-standard-export-options-save-20261127-v1` and the selected action per
child. Budget COST/combined sides and the bounded REVENUE_ONLY branch below are qualified for load. One
invalid or unqualified action blocks a whole batch.

Other REVENUE-side panel-save returns
`TARGET_QUALIFICATION:STANDARD_EXPORT_OPTIONS_REVENUE_LIFECYCLE`. Fresh manual
comparison found that its displayed/postback list excludes two initially Y
revenue measures. That export is comparison evidence, not mapping authority;
complete native selection-model/writeback qualification is required before
changing or permitting that profile. Keep the initial native recipe unchanged.

### Bounded Budget Revenue-only profile (0.8.1)

The native `PlanTypeEOImpl` COST_ONLY-to-REVENUE_ONLY branch at 1693–1764
reuses the initial COST entity and derives the standard revenue flags. Its
selected getter includes REV_TOTAL and REV_EFFCT_RATE when those flags are Y;
the Budget revenue lookup domain contains both. All twelve source-selected
tokens are valid domain members, so qualification does not assume that ADF
repairs invalid selected values through intersection.

The loadable action branch is exactly: create, nonsponsored, BUDGET,
REVENUE_ONLY with one REVENUE option, parent/option multicurrency Y, None
calendar, blank source/profile/RBS aliases, unchanged source-default header and
option values including the standard amount tuple, and only
`initializeStandardExportOptions: ["REVENUE"]`. The validator derives and
compares defaults internally. Additional copy actions, named sources, changed
default values, other calendars, sponsorship, class or mode remain outside
this qualification and keep the named hold or their existing validation
rejection. Arbitrary Excel input/customization and update actions remain held.

Fresh manual diagnostic D1 compared 202/202 flags and 32/32 planning-option
defaults exactly against this source recipe; the actual export was comparison
evidence only. This qualifies the bounded source profile, not live skill
import/parity. No 202-flag recipe value changed in 0.8.1. New preparation,
qualified lookup evidence, guarded execution and fresh native/UI verification
remain required. Forecast and separate-REVENUE lifecycle holds remain enabled.

Forecast panel-save currently returns
`TARGET_QUALIFICATION:STANDARD_EXPORT_OPTIONS_FORECAST_LIFECYCLE`. Its initial
COST child has Y totals that are not all offered by the rendered Forecast
selection list. The inspected getter reads existing Y values, but preservation
through the complete ADF component post/writeback lifecycle is not yet
qualified. Do not silently discard those values or assume they survive. This
hold does not affect ordinary Forecast creation without the new action.

## Deferred Forecast source-version display diagnostic

`PlanningOptionEOImpl.java`, `getGenSrcPlanVerCodePjoLookup` 5571–5611, chooses
the actual selected source class when its ID exists; otherwise it uses the first
eligible `getGenSrcPlanType().first()` row's PlanClassCode. Budget filters to
CURRENT_WORKING/CURRENT_BASELINED/ORIGINAL_BASELINED (5595–5597); Forecast
filters to CURRENT_WORKING/CURRENT_APPROVED/ORIGINAL_APPROVED (5599–5601);
no class filters LookupType IS NULL (5603–5604).

Consequently a new Forecast with FINANCIAL_PLAN and blank Name4 may store the
source-derived CURRENT_APPROVED default while the UI filters it out using a
fallback Budget row and displays blank. The actual first row must not be
inferred from baseline export order. Diagnose the displayed list separately from
the saved native value; this is not authority to clear the default. Keep exact
deferred tuple validation and qualified PJO_PLAN_VERSION_CODE membership.
Named-source requests still require independent eligible-source resolution and
source-class filtering. A new named-source acceptance case can verify the
visible Forecast version, but cannot substitute for or erase the original
deferred-source display finding.
