# Source Evidence

Source implementation branch: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Repository target: 26.10.main. Refresh the exact-task template and baseline for the selected deployment. Source IDs refer to the authoring evidence register retained in the development project; implementation-source URLs and environment records are not deployment dependencies.

## Field and lifecycle basis

SRC-AMIMPL resolves enterprise-scoped BuName and invokes the insert/update migrator. SRC-BO marks BuName and ExpenseTypeCategoryCode as alternate keys. SRC-VO and SRC-EO restrict policy fields and audits. SRC-EO proves finite numeric semantics through decimal fields, nonnegative limits/tolerances, required limit when tolerance is set, and strict field-level tolerance comparisons. SRC-EOJAVA adds no business defaults. SRC-BU and SRC-LOOKUP establish reference checks. SRC-UIEDIT establishes primary-ledger currency and Boolean display mapping; SRC-UI is evidence of the displayed categories, not the complete FSM import category domain.

## Source register

| ID | Source | Basis |
| --- | --- | --- |
| SRC-AMIMPL | `ExpenseSubmissionLimitServiceAMImpl.java` (implementation source reviewed) | FSM import resolves BuName with current enterprise via BuAltKeyByName; reads EXM_SUBMISSION_LIMIT.xml into SubmissionLimit; exports exclude OrgId, BusinessUnitId and ObjectVersionNumber. |
| SRC-AM | `ExpenseSubmissionLimitServiceAM.xml` (implementation source reviewed) | Binds primary VO and BU resolver; create, update and merge service operations declared. |
| SRC-VO | `SubmissionLimitVO.xml` (implementation source reviewed) | Primary FSM field/entity binding; identity insert-only; four policy fields editable; five audit columns read-only. |
| SRC-EO | `SubmissionLimitEO.xml` (implementation source reviewed) | Required composite identity; nonnegative decimal validators; warning strictly below error when both present; tolerances require a cash limit; optional Y/N display flag; audits managed by framework. |
| SRC-EOJAVA | `SubmissionLimitEOImpl.java` (implementation source reviewed) | Generated setters delegate to entity attributes; no business-default override in the reviewed class. |
| SRC-BO | `SetupBusinessObjectSD.xml` (implementation source reviewed) | Maps business object to service and XML row path; BuName and ExpenseTypeCategoryCode are alternate keys and not updateable. |
| SRC-REFSEED | `SetupBOReferenceAttributeSD.xml` (implementation source reviewed) | BuName refers to FUN_BUSINESS_UNIT.BUSINESS_UNIT_NAME; category has no referenced setup BO in this seed. |
| SRC-BU | `BusinessUnitPVO.xml` (implementation source reviewed) | Business unit PVO exposes name, enterprise and ID; EO accessor selects active status A. |
| SRC-LOOKUP | `ExmLookupPVO.xml` (implementation source reviewed) | Category existence uses EXM_LOOKUP_VALUES with type EXM_EXPENSE_TYPE_CATEGORY and enabled Y via EO accessor. No exhaustive closed category enum inferred. |
| SRC-UIEDIT | `SubmissionLimitEditVO.xml` (implementation source reviewed) | Edit UI exposes four policy fields and a derived Boolean display control; currency comes from BU primary ledger; MILEAGE excluded from UI. UI values are not additional FSM columns. |
| SRC-UI | `UI SubmissionLimitVO.xml` (implementation source reviewed) | UI lists six categories for active business units with primary ledgers; this is UI scope, not an exhaustive import validator. |
| SRC-RELEASE | [Oracle Financials 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/index.html) | Latest available public release checked; 27A search did not locate published exact task documentation. |
| SRC-HELP-POLICY | [Options for Configuring Expense Policies](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/options-for-configuring-expense-policies.html) | Cash ceilings by category; warning/error thresholds add percentages to limit; blank cash limit permits unrestricted cash expenses. |
| SRC-EDM-LIMIT | [EXM_SUBMISSION_LIMITS](https://docs.oracle.com/en/cloud/saas/financials/26a/oedmf/exmsubmissionlimits-14368.html) | Persistence corroboration only: ORG_ID plus EXPENSE_TYPE_CATEGORY_CODE primary key; numeric policy fields and one-character display flag. |


Oracle 26D help was verified. The 26A EDM table documentation is a recorded fallback because newer EDM TOCs could not be retrieved; current CodeSearch and the exact-task package provide the implementation cross-check.

## Read-only business-unit preflight

SRC-BU-REST: [Get all business units](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-finbusinessunitslov-get.html) documents `finBusinessUnitsLOV`, exact-name query, pagination, ActiveFlag, BusinessUnitId and PrimaryLedgerId. The live resource was verified during import diagnosis. 26D and 27A endpoint documentation could not be retrieved, so 26C is the explicit documentation fallback; this resource does not expose or validate the importer enterprise context.

Source importer behavior: a failed name lookup or unavailable enterprise ID leaves OrgId unresolved before readXML. Therefore null-key ambiguity is not evidence of duplicate policy CSV rows. Require the preflight in ora_reference_lookups.md rather than deferring an unverified BU to a live import.
