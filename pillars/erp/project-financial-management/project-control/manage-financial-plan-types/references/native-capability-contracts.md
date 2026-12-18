# Native capability contracts

Inspected in Oracle Code Search, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64,
index dated 1 December 2026. Source paths below are component-relative to
fusionapps/prj/components/projectsFinancials/control/financialPlanOptions/.
Source qualification and target execution results are separate.

## Explicit retention choice

The entity initializer sets RetOverRatesFrmSrcFlag Y at
protectedModel/src/oracle/apps/projects/control/financialPlanOptions/protectedModel/entity/PlanningOptionEOImpl.java
6626; its Revenue-only branch also sets Y at 6894, and its separate REVENUE
branch sets Y at 7263. The combined branch does not establish an omitted N
choice. Retain initializer Y independently of None calendar/multicurrency/mode;
the earlier scenario-specific customer N decision is not a source default.

publicUi/src/oracle/apps/projects/control/financialPlanOptions/publicUi/bean/PlanningOptionBean.java
1110-1142 derives the revenue generation selection from the current option.
Its handleRevGenOptIncChange at 1226-1257 sets retention N and restores Y only
when RETOVERRATES is selected. PlanningOption.jsff 3854-3864 and 7881-7888 bind
this selection and handler. A posted unselected value therefore has different
provenance from an omitted initializer value; it is not a universal default N.

An explicit business request to omit retention uses the existing option
RetOverRatesFrmSrcFlag N plus an exact intent.settings member/field/side/value
and nonempty original requested text. No new action or source identity is
inferred. The already supported exact Budget separate applyCustomerSelectedNValues
profile independently represents N on both sides; its generated override retains
explicit action provenance instead of being mislabeled a default. The otherwise exact unselected FINANCIAL_PLAN source tuple may retain
this choice without a named source. Manual-line, spread, billing-event and
version dependencies remain unchanged. Historical N or Y is preserved only
after the update owner establishes baseline identity and unchanged values.

## Raw cost total exclusion

PlanningOptionBean.java 3509-3515 invokes updateSelectedValues when an export
selection is posted; 6810-6827 always includes RESOURCE_CLASS in the standard
selection and includes RC_TOTAL when RcTotal is Y.
protectedUiModel/src/oracle/apps/projects/control/financialPlanOptions/protectedUiModel/applicationModule/PlanTypePlanOptionAMImpl.java
6269-6320 resolves the option and Excel child. Lines 6466-6469 write ResourceClass
Y for its selected token; 6482-6485 write RcTotal N when RC_TOTAL is absent.

The typed create action excludeRawCostTotal has exactly the COST scope and
requires initializeStandardExportOptions with the same scope. It generates the
standard initialized child internally, then applies RcTotal N. The bounded
profile is nonsponsored multicurrency Budget, COST_ONLY/COST, Project accounting
calendar, independently selected compatible profile and otherwise standard
header/option values. No additional copy/action, caller Excel row or arbitrary
measure flag is accepted. Other class, calendar, mode, update or custom option
profiles remain held. The action is retained independently for each bulk record;
removing it from captured intent cannot validate the excluded child.

## Native route restrictions

PlanningOptionEOImpl.java 1129-1133 sets summary N for non-A planning levels.
The FinancialPlanTypeServiceAM branch at 6197-6198 rejects every non-null Budget
summary value. Preserve the explicit null import encoding and report exact
native inequality separately from any proven business equivalence. Do not
silently normalize N and blank or force a rejected value into the package.

The same entity at 6741-6743 initializes assignment Y. Its service guard at
6167-6177 rejects that value with multicurrency disabled. PlanTypeEOImpl.java
5132-5173 changes multicurrency and clears currency values without clearing the
assignment. A standard single-currency mapping equivalent to that initialized
state remains unsupported; neither sponsorship nor an exported stored value
waives the guard.

Calendar assignment resets NtpRateDateType in PlanningOptionEOImpl.java
979-1082. Profile assignment at 1148-1149 and the NTP setters at 2516-2533 are
direct stores. FinancialPlanTypeServiceAMImpl.java 805-816 calls the framework
XML reader twice before commit. This trace does not establish that reader's
attribute-order guarantee. Preserve the nondefault derivation qualification hold;
do not change only one serializer or assume moving a column proves persistence.

The separately inspected FSCORE_MAIN_GENERIC component
fscore/components/setupHub/remoteApp/publicModel/src/oracle/apps/setupHub/remoteApp/publicModel/migrator/MigratorHelper.java
581-683 delegates to vo.readXML(element, depthCount). The wrapper does not provide
an ordered setter-assignment contract. This additional source fact does not
qualify a CSV/header reorder or remove the calendar-derivation hold.

## Configurable fields and duplication

PlanningOption.jsff 4308-4343 and 8167-8192 uses descriptiveFlexfield iterators
with global and contextSensitive modes. A target-configured business label has
no fixed native attribute mapping in this fragment. The selected task template
contains option Attribute1 through Attribute30 and AttributeCategory storage.
The independent configured-metadata acquisition contract is owned by
inspect_planning_options_dff_metadata in ora_reference_lookups.md. A successful
inspection can establish an exact existing segment/context/column and available
constraints; it does not establish the native value-materialization/validation
contract, deployment scope, hidden-definition completeness or successful value
loading. Keep those facts separate and retain the complete manual handoff.
Attempted exact Attribute cells receive the configured-value loading
qualification diagnostic, not a claim that configured metadata is unavailable
or the customer's business value invalid. Never persist customer configuration
or infer a column from another record's export.

PlanTypeEOImpl.java duplicate 271-377 deliberately sets default-plan N, clears
EndDate and sets StartDate to 1 January 1957 (311-314), then duplicates option
state. It is not an exact-configuration-copy contract. Duplication remains held;
do not synthesize a new create by copying a comparison export or represent its
reset dates as the source record's requested dates. Existing identity-preserving
updates and metadata-based inherited Award alias resolution are unaffected.

PlanningOptionEOImpl.java duplicatePlOptions at 7352 onward copies option state,
including Attribute1 through Attribute30 and category at 7425-7455. It assigns
the calendar at 7487, then explicitly restores NtpRateDateType at 7505 and its
date at 7506; a null source type receives a class-derived default at 7490-7503.
The Excel-copy branch at 7508-7546 explicitly copies source flags including
ResourceClass 7530, RcTotal 7539, BcTotal 7542 and RevTotal 7546. This is a
Duplicate-specific Java lifecycle, not evidence of native CSV create ordering.
The existing create route requires null Budget summary and its exact internally
generated Excel profile. Copied native values can differ from those create
guards, so a readable source or verified reset date does not supply a native
Duplicate execution contract. The precise unsupported-operation diagnostic does
not change that boundary or turn duplicate-name rejection into Duplicate support.
