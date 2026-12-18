# R10-c and R23-b native contracts

Read through the user-authorized CodeSearch browser on 30-Nov-2026, series
`FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`, index27-Nov-2026 04:11:42UTC.
Source review qualifies the implementation contract, not live acceptance Pass.

Native source component (a provenance locator, not an FSCR file or runtime URL):
`fusionapps/prj/components/projectsFinancials/control/financialPlanOptions/`.

## R10-c: keep the actual native guard

`protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanningOptionEOImpl.java`
1129–1133 resets summary association N when the level is not A.
Its `doDML` service branch at6193–6195 explicitly throws
`PJO_FPT_MAPACTSUMR_RESTRICTED` for FinancialPlanTypeServiceAM when level is
not A and summary association is Y.6197–6198 independently restricts Budget
summary values to null. These are native service restrictions, not invented
skill policy. Multicurrency does not remove them.

`publicUi/public_html/oracle/apps/projects/control/financialPlanOptions/publicUi/page/PlanningOption.jsff`
690–698 renders the Forecast checkbox, disables it when the level-list index
is not0 and sets autoSubmit=false. A pending checked value may therefore differ
from the native service contract after changing the level. An actual UI save
does not authorize bypassing the import service's separate guard. Retain the
capability gap if freshly observed; do not claim unsupported T/Y creation Pass.

## R23-b: qualify planning-currency date requiredness separately

The same `PlanningOptionEOImpl.java`3742–3779 implements nullable planning-cost
date setters; a non-Fixed date type clears the date. In contrast,6247–6382 and
6386 onward explicitly validate project/ledger conversion dates when applicable
currency children require those definitions. Those validations remain distinct.

`protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanningOptionEO.xml`
1820–1854 declares RateSchCostRateDate as a DATE with no IsNotNull, mandatory
expression or attribute validator.2245–2257 separately requires NtpRateDate
when nonperiodic derivation uses Fixed date; this requirement stays enabled.

`PlanningOption.jsff`1346–1384 binds the planning-currency cost role to
TransRateSchCostRateType/RateSchCostRateDateType/RateSchCostRateDate. Fixed-date
requiredness follows the nullable field's hints; selecting Fixed date enables
the input without adding another required expression.

The newly qualified operation is deliberately limited to create, nonsponsored,
Budget, COST_ONLY/COST, multicurrencyY, calendarP, and exact
PLAN_TYPE/PROJECT/FINANCIAL_PLAN context. A blank planning-cost fixed date is
preserved as blank, never replaced by a guessed date. No new override flag or
caller qualification claim exists. Existing lookups, role applicability,
copy/defer checks, valid-date parsing, User exclusion, schema/child checks,
whole-bulk gating and core approval remain mandatory. Other branches and
updates retain their previous fixed-date requiredness pending their own scope.

## Project-currency cost date without currency children (0.8.17)

Source reread on 2 December 2026 establishes the distinct no-child branch.
PlanningOptionEOImpl.java validatePCConvAttr at 6266-6293 initializes
canValidate false and enables it for PLAN_TYPE only when a PlanningCurrencyEO
child has a nonnull TxnCurrencyCode. The Fixed-date requiredness at 6309-6311
is nested within that predicate. setPcCostRateDate at 1255-1260 stores its value
directly. PlanningOptionEO.xml 642-651 declares the date nullable, with no
attribute validator or unconditional required expression.

Qualify only nonsponsored BUDGET/COST_ONLY/COST, multicurrency Y, calendar P,
create in exact PLAN_TYPE/PROJECT/FINANCIAL_PLAN context with zero own planning
currency children. A selected non-User PcCost rate type and FIXED_DATE may keep
its date blank. Count actual submitted children by parent and option; an unknown
count is not zero. This is native validation applicability, not an override.
One real child restores the required-date rule. Child shape/reference checks,
defer controls, valid supplied dates, other conversion roles/contexts and sparse
updates retain their existing checks. Do not infer this branch from a manual
record's exported date or introduce a caller-supplied qualification switch.

## R23-b: hidden periodic create layout default (0.8.5)

Fresh CodeSearch read on 30-Nov-2026 confirms `PlanningOptionEOImpl.java`
6579–6582 dispatches CREATE_PLAN_TYPE to `defaultCrPlTypePlOptions`.
The method selects Project Accounting at6638–6641 and subsequently calls
`setExlPeriodicLayout("NON_PERIODIC")` at6701. Therefore this layout value does
not mean calendar None. The ordinary scalar setter at3686–3687 stores the value;
the native create initializer is a distinct lifecycle from FSM import.

The canonical applicability is owned by the Standard Defaults table in
`../ora-resource/ora_defaulting_rules.md`. Version 0.8.10 extends the bounded
Budget periodic create mapping from cost-only to cost and revenue in the same
plan version. Both use the initial option's native create layout; the combined
mode changes its amount side rather than selecting another layout. The retained
initializer evidence above is the source authority, not an exported record.
Fresh import/export qualification of the combined extension remains outstanding.
Materialize the default independently in the exact fixed option context.
Blank or PERIODIC is rejected for that create profile; no arbitrary layout
choice, Excel measure change, update-defaulting, calendar transition, native
setter ordering workaround or guard waiver is introduced. Other branch holds
remain unchanged. Earlier R23S remains retained evidence and is not reimported.
