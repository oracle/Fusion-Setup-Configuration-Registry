# Delegation input contract

Local preparation covers one individual delegation and a Comments-only update. Fusion resolves people and the alternate key during import. The observed target export is historical.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Delegate identity | Reviewed DelegateName with blank DelegateEmail | Stop; the import hook otherwise discards an unresolved row | resolve_delegation_people | create or update | resolve_delegation_people |
| Assignment identity | Reviewed AssignmentName and optional AssignmentEmail with individual type context | Stop; do not invent internal person or assignment identifiers | resolve_delegation_people | create or update | resolve_delegation_people |
| Individual record identity | DelegateName, AssignmentName, DelegationTypeCode, StartDate | Stop on a missing key, conflicting aliases, or duplicate records | Use reviewed list names and an exact date. Hold the key fixed on update. | create or update | resolve_delegation_people |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Comments | create: supported; update: supported. Optional create comment. The controlled update may change only this field. Keep within the source precision of 960 and use ASCII for the controlled test. | create or update |  |
| CreatedBy | create: unsupported; update: unsupported. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update |  |
| CreationDate | create: unsupported; update: unsupported. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update |  |
| DelegationTypeCode | create: supported; update: unsupported. Use ORA_EXM_DEL_INDIVIDUAL. Preserve the type on updates. | create or update |  |
| EnableAccountsFlag | create: supported; update: unsupported. Supply the approved Y or N explicitly. Preserve the exported value on update. | create or update |  |
| EnableProjectsFlag | create: supported; update: unsupported. Supply the approved Y or N explicitly. Preserve the exported value on update. | create or update |  |
| EndDate | create: supported; update: unsupported. Use an ISO calendar date on create or leave intentionally blank for no end date. Preserve on a Comments update. | create or update |  |
| InactiveEmployeeFlag | create: supported; update: unsupported. The tested create choice is explicit Y, the literal written by the Expenses workflow. Preserve the exported value on update. | create or update |  |
| LastUpdateDate | create: unsupported; update: unsupported. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update |  |
| LastUpdateLogin | create: unsupported; update: unsupported. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update |  |
| LastUpdatedBy | create: unsupported; update: unsupported. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update |  |
| StartDate | create: supported; update: unsupported. Require an explicit ISO calendar date. Compare equivalent exported YYYY/MM/DD dates as the same date. Preserve the start date on update. | create or update |  |
| DelegateName | create: supported; update: unsupported. Supply the reviewed Fusion ListName. The FSM name fallback takes the first case-insensitive prefix match. | create or update |  |
| AssignmentName | create: supported; update: unsupported. Supply the reviewed Fusion ListName for the individual assignment. | create or update |  |
| DelegateEmail | create: unsupported; update: unsupported. Leave blank in both candidate operations. The adapter clears the derived export address so the importer uses the reviewed name. The update reconciliation still verifies the exported address against the baseline. | create or update |  |
| AssignmentEmail | create: supported; update: unsupported. Use a reviewed work email when available. The importer prefers email over the list name. | create or update |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.INPUT | step | 10 | validate_input | pass->DEL.REFERENCES;fail->RETURN_ISSUES | none | stop | create or update requested |

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-AM | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/applicationModule/ExpenseSetupDelegationsServiceAMImpl.java (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | CSV export excludes surrogate keys. Import matches effective work email then list name, resolves assignment according to delegation type, removes unresolved rows with warnings, updates primary keys using AltKey and invokes readXML then commit. |
| SRC-DEL-VO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/view/SetupDelegationsVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | All 16 CSV fields traced. Five audit fields IsUpdateable=false. Four names/emails are nonpersistent calculated export values, consumed by custom import resolver before readXML. No UI create defaults on service VO. |
| SRC-DEL-EO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/DelegationEO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | AltKey: DelegatePersonId, DelegationTypeCode, DelegationAssignmentId, DelegationAssignmentValue, StartDate. Comments length960; code30; flags1; assignment value25; date types. Audit HistoryColumn metadata. DelegatePersonId mandatory validator FND_CMN_REQ_ATTRIB_API_SERV3. |
