# Delegation reference resolution

The local adapter consumes reviewed identity evidence and fixed test choices. The FSM service resolves effective people during import. This plan performs no live lookup.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_delegation_people | create or update | DelegateEmail, DelegateName, AssignmentEmail, AssignmentName | Local review of supplied identity evidence; FSM import resolves people | ListName, work email and reviewed identity outcome | Verify the full list name in prior evidence. Keep the known shared delegate email blank. Document any conflicting or unsupported identities. | DelegateName, AssignmentName and optional reviewed AssignmentEmail | Reject a known ambiguous identity. Reconcile rejected or skipped rows and compare the result with the intended identity. |
| verify_delegation_choices | create or update | DelegationTypeCode, EnableAccountsFlag, EnableProjectsFlag | Local controlled value sets | DelegationTypeCode, EnableAccountsFlag, EnableProjectsFlag | Exact individual code and explicit Y or N choices | Approved package codes | Reject unsupported codes before building. |
| verify_inactive_employee_flag | InactiveEmployeeFlag supplied or required by import | InactiveEmployeeFlag | Local explicit value check | InactiveEmployeeFlag | Allow the source-observed Y for the controlled create. | Explicit Y | Reject unsupported values on create. Preserve the baseline on update. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.REFERENCES | step | 20 | evaluate_result | pass->DEL.DEPENDENCIES;fail->RETURN_ISSUES | DEL.INPUT | stop | create or update requested |

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-AM | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/applicationModule/ExpenseSetupDelegationsServiceAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | CSV export excludes surrogate keys. Import matches effective work email then list name, resolves assignment according to delegation type, removes unresolved rows with warnings, updates primary keys using AltKey and invokes readXML then commit. |
| SRC-DEL-EMAIL | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/view/EmailVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | Exact email_address equals bindEmail, work email_type W%, effective on bindDate. Ordered person_id descending, MaxFetchSize1; duplicate email is not rejected by server. Skill must flag ambiguity independently. |
| SRC-DEL-PERSON | fusionapps/hcm/components/hcmCore/people/core/publicView/src/oracle/apps/hcm/people/core/publicView/PersonPVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | Name fallback uses ListName STARTSWITH with UpperColumns1, effective current-date person/name and assignment joins. Import selects first row; no uniqueness guarantee. |
| SRC-DEL-REF | fusionapps/fin/fun/db/data/FinFunShared/SetupBOReferenceAttributeSD.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | ORA_EXM_DELEGATIONS has MigrationModeFlag Y and no SetupBORefAttr1 children in its record. Custom AM resolver is the actual field-resolution mechanism. |
| SRC-DEL-SEED | fusionapps/fin/exm/db/data/StandardLookupTypeSD.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | EXM_YES_NO is system-level S and seeds N/No,Y/Yes enabled. ORA_EXM_DELEGATION_TYPE is S; INDIVIDUAL enabled, BUSINESS_UNIT,COST_CENTER,INDIVIDUAL_DIR_RPT disabled. Seed state is not current environment contents. |
