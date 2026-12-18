# Delegation dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Referenced people and assignments | Resolve through resolve_delegation_people |
| 2 | Choice values | Verify through verify_delegation_choices |
| 3 | Inactive employee handling | Resolve verify_inactive_employee_flag when applicable |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DEL-PEOPLE | People and assignment records | Yes | create or update | Local evidence required | Reviewed identity evidence and FSM effective-dated resolver | resolve_delegation_people | FSM selects the first match | Use the reviewed full list name and reject shared emails | DelegateName, AssignmentName, approved AssignmentEmail |
| DEL-CHOICES | Enabled target lookup values | Yes | create or update | Local value set | Source lookup seeds | verify_delegation_choices | Only controlled individual scope is qualified locally | Use the individual code and explicit flags | DelegationTypeCode and access flags |
| DEL-INACTIVE | Inactive employee semantics | Conditional | InactiveEmployeeFlag supplied or required | Local explicit choice | Expenses workflow literal Y | verify_inactive_employee_flag | No FSM default established | Enter reviewed Y on create and preserve on update | InactiveEmployeeFlag |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.DEPENDENCIES | step | 30 | resolve_dependency | pass->DEL.DEFAULTS;fail->RETURN_ISSUES | DEL.REFERENCES | stop | create or update requested |

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-AM | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/applicationModule/ExpenseSetupDelegationsServiceAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | CSV export excludes surrogate keys. Import matches effective work email then list name, resolves assignment according to delegation type, removes unresolved rows with warnings, updates primary keys using AltKey and invokes readXML then commit. |
| SRC-DEL-EO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/DelegationEO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | AltKey: DelegatePersonId, DelegationTypeCode, DelegationAssignmentId, DelegationAssignmentValue, StartDate. Comments length960; code30; flags1; assignment value25; date types. Audit HistoryColumn metadata. DelegatePersonId mandatory validator FND_CMN_REQ_ATTRIB_API_SERV3. |
| SRC-DEL-UIVO | fusionapps/fin/components/payables/exm/setup/delegations/model/src/oracle/apps/financials/expenses/setup/delegations/uiModel/view/DelegationsVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | UI defaults N for accounting/project flags, ORA_EXM_DEL_INDIVIDUAL and adf.currentDate for StartDate. UI uses display names while FSM resolves list names. Flags use EXM_YES_NO; delegation types use EO ORA_EXM_DELEGATION_TYPE lookup. UI defaults are absent from FSM VO. |
