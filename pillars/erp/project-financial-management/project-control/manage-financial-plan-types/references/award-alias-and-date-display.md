# Award alias and combined revenue date source trace

Inspected through the user-authorized Oracle Code Search browser on 1 December
2026. Series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64 reported an index update of
1 December 2026. Source qualification is distinct from target import acceptance.

## Inherited Award profile alias

The financial-plan initializer in PlanningOptionEOImpl.java,
defaultCrPlTypePlOptions 6638–6641, initializes calendar P and profile identity 2.
PlanTypeEOImpl.java create invokes the initializer at 643.
PlanTypeListBean.java processCreateAwardFPT 257–268 sets the Award task-flow
context. PlanTypePlanOptionAMImpl.java executeVOIterators sets the current cost
option calendar to A at 974–976, and combined option calendar to A at 1689–1691,
without clearing its profile. PlanningOptionEOImpl.setTimePhasedCode 979–1083
does not clear PeriodProfileId. This explains the retained hidden alias.

The seed source fusionapps/prj/pjo/db/data/PjoSetup/PeriodProfileSD.xml 41–52
identifies profile 2 as PreDefinedFlag Y and TimePhaseCode P. The runtime resolver
uses those semantic metadata fields to obtain the actual Name from the target's
qualified export; neither the seed name nor the numeric identity is emitted as
a constant mapping. Exactly one match is required. The export contains Name and
semantic metadata rather than PeriodProfileId, so this is the explicitly bounded
source-qualified natural-identity bridge, not a numeric-ID lookup claim.

The FSM preprocessor is compatible with that alias: FinancialPlanTypeServiceAMImpl.java
667–668 passes Name to setPeriodProfileFKId. PlanTypeBusinessObjectAMImpl.java
284–296 resolves it using NameAltKey (defined at 46), then fills PeriodProfileId.
Its PlanTypeService/view/PeriodProfileVVO.xml selects identity and Name from
PJO_PERIOD_PROFILES_VL and has no calendar-A filter. The generated alias therefore
uses the existing native foreign-key contract; it does not require an Award
profile lookup, a different importer or numeric target IDs in customer input.

The new rule covers multicurrency Budget Cost-only and combined creates only.
Other amount modes, manual calendar-change/reset actions and single-currency
qualification are not newly enabled. resetPlanTypeTimePhased 8382–8395 is a
separate calendar-change handler which can clear cost/revenue profile identities;
it is not the Award create initializer and is not treated as its default.
Sparse updates preserve existing blank or nonblank aliases exactly.

The option alias Name is distinct from the parent financial-plan Name. A customer
cannot select a profile in the Award flow. A blank original profile choice means
no selection, not a request to erase the independently derived stored alias.
An explicitly supplied nonblank choice remains rejected, even if equal to the
derived target value. Runtime reference validation recomputes the expected alias.

## Combined revenue date display projection

PlanningOptionEOImpl.java 7004–7016 initializes three revenue date types to
START_DATE_BUDGET for the Budget combined branch while leaving rate types and
fixed dates blank. These native values remain required by v0.8.11 and later.

PlanningOption.jsff has revenue controls whose value expressions
reference the cost-side binding objects:

| Revenue control | Value binding | Source lines |
|---|---|---|
| Project currency date type | PcCostRateDateType1.inputValue | 1863–1871 and Fuse 6775–6783 |
| Ledger currency date type | PfcCostRateDateType1.inputValue | 1910–1917 and Fuse 6823–6830 |
| Planning currency date type | RateSchCostRateDateType1.inputValue | 1956–1965 and Fuse 6873–6882 |

The project/ledger controls are unconditionally disabled in these fragments.
The legacy planning-currency control is disabled for the read-only context;
the Fuse copy at 6879 is unconditionally disabled. The acceptance-observed
enabled planning-currency control is consistent with the legacy expression.
PlanningOptionPageDef.xml binds the cost/revenue list objects to their own
AllPlanningOption1 iterator LOVs. The fragment combines the cost input value with
revenue items; therefore the displayed revenue control is not a direct readback
of its stored revenue date type. Both legacy and Fuse fragments use this pattern.
Blank cost values account for the observed blank revenue display on both paths.
The target's exact deployed source SHA was not provided; no claim about an
unobserved renderer or a deployment-specific disabled state follows from this trace.

Native values must not be blanked to imitate this display. Acceptance reporting
must compare the display with its actual cost-side source, and separately compare
the persistent revenue fields. This source trace adds no browser inspection or
Fusion UI operation to the skill execution workflow. Editing the enabled
planning-currency revenue-looking control is outside the qualified create scope;
its downstream setter behavior is not inferred from the read-only observations.

## Source locations

All component-relative paths below are under fusionapps/prj/components/projectsFinancials/control/financialPlanOptions/.

- protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanningOptionEOImpl.java
- protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanTypeEOImpl.java
- protectedModel/src/oracle/apps/projects/control/financialPlanOptions/PlanTypeService/applicationModule/FinancialPlanTypeServiceAMImpl.java
- protectedModel/src/oracle/apps/projects/control/financialPlanOptions/PlanTypeService/applicationModule/PlanTypeBusinessObjectAMImpl.java
- protectedModel/src/oracle/apps/projects/control/financialPlanOptions/PlanTypeService/view/PeriodProfileVVO.xml
- protectedUiModel/src/oracle/apps/projects/control/financialPlanOptions/protectedUiModel/applicationModule/PlanTypePlanOptionAMImpl.java
- publicUi/src/oracle/apps/projects/control/financialPlanOptions/publicUi/bean/PlanTypeListBean.java
- publicUi/public_html/oracle/apps/projects/control/financialPlanOptions/publicUi/page/PlanningOption.jsff
- publicUi/adfmsrc/oracle/apps/projects/control/financialPlanOptions/publicUi/page/PlanningOptionPageDef.xml

The exact source URLs and observations are retained in the project authoring
evidence; they are not runtime reference data or a new execution route.
