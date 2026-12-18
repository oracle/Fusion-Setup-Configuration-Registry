# Change Request Header

SRC object code: `ChangeRequestHeader`. Registered display name: `Change Request Header`.

Use this object only in the workflow scopes listed per field.

Synonyms are scoped to this object. An unqualified term that matches multiple objects or fields requires clarification.

| Policy display name | Unambiguous synonyms | SRC spreadsheet display name (exact) | Registered SRC attribute display name | SRC attribute code | Type | Description and value handling | Workflows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Change Request Header: Burdened Cost Change in Project Currency | Burdened Cost Change in Project Currency for Change Request Header; Change Request Header: fully burdened cost change in project currency | Burdened Cost Change in Project Currency | Cost Change in Project Currency | tpcBurdenCost | BigDecimal | Total change to burdened cost for the change request in project currency. | Project Change Request Approval |
| Change Request Header: Burdened Cost Change in Project Ledger Currency | Burdened Cost Change in Project Ledger Currency for Change Request Header | Burdened Cost Change in Project Ledger Currency | Cost Change in Project Ledger Currency | tpfcBurdenCost | BigDecimal | Total change to burdened cost for the change request in project ledger currency. | Project Change Request Approval |
| Change Request Header: Change Request Name | Change Request Name for Change Request Header | Change Request Name | Change Request Name | changeRequestName | String | Name of the change request. | Project Change Request Approval |
| Change Request Header: Change Request Number | Change Request Number for Change Request Header | Change Request Number | Change Request Number | changeRequestNumber | String | User-defined number that identifies the change request. | Project Change Request Approval |
| Change Request Header: Priority | Priority for Change Request Header | Priority | Priority | priority | String | Priority code of the change request, using lookup type PJE_CHANGE_PRIORITY. | Project Change Request Approval |
| Change Request Header: Project Currency | Project Currency for Change Request Header | Project Currency | Project Currency | projectCurrencyCode | String | Currency code of the project associated with the change request. | Project Change Request Approval |
| Change Request Header: Raw Cost Change in Project Currency | Raw Cost Change in Project Currency for Change Request Header | Raw Cost Change in Project Currency | Raw Cost Change in Project Currency | tpcRawCost | BigDecimal | Total change to raw cost for the change request in project currency. | Project Change Request Approval |
| Change Request Header: Raw Cost Change in Project Ledger Currency | Raw Cost Change in Project Ledger Currency for Change Request Header | Raw Cost Change in Project Ledger Currency | Raw Cost Change in Project Ledger Currency | tpfcRawCost | BigDecimal | Total change to raw cost for the change request in project ledger currency. | Project Change Request Approval |
| Change Request Header: Reason | Reason for Change Request Header | Reason | Reason | reason | String | Reason code for the change request, using lookup type ORA_PJE_CR_REASON. | Project Change Request Approval |
| Change Request Header: Revenue Change in Project Currency | Revenue Change in Project Currency for Change Request Header | Revenue Change in Project Currency | Revenue Change in Project Currency | tpcRevenue | BigDecimal | Total change to revenue for the change request in project currency. | Project Change Request Approval |
| Change Request Header: Revenue Change in Project Ledger Currency | Revenue Change in Project Ledger Currency for Change Request Header | Revenue Change in Project Ledger Currency | Revenue Change in Project Ledger Currency | tpfcRevenue | BigDecimal | Total change to revenue for the change request in project ledger currency. | Project Change Request Approval |
| Change Request Header: Submitter | Submitter for Change Request Header | Submitter | Submitter | submitter | String | User who last updated the change request. | Project Change Request Approval |
