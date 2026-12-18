# Delegation defaults

UI defaults are not FSM defaults. Do not automatically copy the UI current date, individual delegation type, or N flags into an FSM package. Unknown defaulting stays blocked.

For a controlled create or Comments-only update, serialize values accepted by the input, reference, dependency, and design rules. Preserve intentional blanks. Use the active Run Book and Data Loader approval workflow for submission.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Comments | No automatic default. Optional create comment. The controlled update may change only this field. Keep within the source precision of 960 and use ASCII for the controlled test. | create or update | No | |
| CreatedBy | No automatic default. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update | No | |
| CreationDate | No automatic default. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update | No | |
| DelegationTypeCode | No automatic default. Use ORA_EXM_DEL_INDIVIDUAL. Preserve the type on updates. | create or update | No | |
| EnableAccountsFlag | No automatic default. Supply the approved Y or N explicitly. Preserve the exported value on update. | create or update | No | |
| EnableProjectsFlag | No automatic default. Supply the approved Y or N explicitly. Preserve the exported value on update. | create or update | No | |
| EndDate | No automatic default. Use an ISO calendar date on create or leave intentionally blank for no end date. Preserve on a Comments update. | create or update | No | |
| InactiveEmployeeFlag | No automatic default. The tested create choice is explicit Y, the literal written by the Expenses workflow. Preserve the exported value on update. | create or update | No | |
| LastUpdateDate | No automatic default. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update | No | |
| LastUpdateLogin | No automatic default. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update | No | |
| LastUpdatedBy | No automatic default. Reject caller input and retain a blank CSV cell. The verified pinned ADF reader skips non-updateable view attributes. | create or update | No | |
| StartDate | No automatic default. Require an explicit ISO calendar date. Compare equivalent exported YYYY/MM/DD dates as the same date. Preserve the start date on update. | create or update | No | |
| DelegateName | No automatic default. Supply the reviewed Fusion ListName. The FSM name fallback takes the first case-insensitive prefix match. | create or update | No | |
| AssignmentName | No automatic default. Supply the reviewed Fusion ListName for the individual assignment. | create or update | No | |
| DelegateEmail | No automatic default. Leave blank for the controlled name-only delegate. Never use a known shared email. | create or update | No | |
| AssignmentEmail | No automatic default. Use a reviewed work email when available. The importer prefers email over the list name. | create or update | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEL.DEFAULTS | step | 40 | apply_default | pass->DEL.DESIGN;fail->RETURN_ISSUES | DEL.DEPENDENCIES | stop | create or update requested |

## Evidence

| Source ID | Source | Boundary |
|---|---|---|
| SRC-DEL-VO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/expenseSetupDelegationsService/view/SetupDelegationsVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | All 16 CSV fields traced. Five audit fields IsUpdateable=false. Four names/emails are nonpersistent calculated export values, consumed by custom import resolver before readXML. No UI create defaults on service VO. |
| SRC-DEL-EO | fusionapps/fin/components/payables/exm/setup/shared/model/src/oracle/apps/financials/expenses/setup/shared/model/entity/DelegationEO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | AltKey: DelegatePersonId, DelegationTypeCode, DelegationAssignmentId, DelegationAssignmentValue, StartDate. Comments length960; code30; flags1; assignment value25; date types. Audit HistoryColumn metadata. DelegatePersonId mandatory validator FND_CMN_REQ_ATTRIB_API_SERV3. |
| SRC-DEL-UIVO | fusionapps/fin/components/payables/exm/setup/delegations/model/src/oracle/apps/financials/expenses/setup/delegations/uiModel/view/DelegationsVO.xml (source branch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64) | UI defaults N for accounting/project flags, ORA_EXM_DEL_INDIVIDUAL and adf.currentDate for StartDate. UI uses display names while FSM resolves list names. Flags use EXM_YES_NO; delegation types use EO ORA_EXM_DELEGATION_TYPE lookup. UI defaults are absent from FSM VO. |
