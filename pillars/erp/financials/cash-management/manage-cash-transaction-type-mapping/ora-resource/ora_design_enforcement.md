# Cash transaction type mapping design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_CASH_TRANSACTION_TYPE::TrxType, CE_CASH_TRANSACTION_TYPE::MappingType, CE_CASH_TRANSACTION_TYPE::PaymentTypeName, CE_CASH_TRANSACTION_TYPE::LegislationCode, CE_CASH_TRANSACTION_TYPE::PmtRctMthdKey, CE_CASH_TRANSACTION_TYPE::ActiveFlag -->
<!-- fscr-update-fields: CE_CASH_TRANSACTION_TYPE::TrxType -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Exact task/template, reference and target resolution |
| 2 | Preservation | Only intended business changes |
| 3 | Preview handoff | Run Book and Data Loader own immutable preview and approvals |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or update | Error |  | Ambiguous migration identity or resolved-method/flag collision across categories | Compare fresh baseline; migration AltKey excludes category | No silent repair |
| Update | Error |  | Method, ActiveFlag, category, payroll context or seed ownership changes | Only TrxType is source-qualified for ordinary unchanged-identity update | No |
| Business field exceeds ADF precision | Error |  | Overlength input | Report field, actual length, maximum and characters; request corrected text | Only with implementor-confirmed revised value |
| Audit fields supplied as business edits | Error |  | Attempted history mutation | Application owns five who/history fields; preserve package compatibility separately | No |
| Payroll or unqualified lifecycle request | Error |  | Unresolved payroll, CSV delete/end-date or status transition | Explain affected evidence gap and stop that operation | No |
| Any import | Error |  | Missing current immutable preview or active approval | Route through Run Book and core.data-loader; changed inputs invalidate approval | No |
| Multi-record request | Error |  | Any invalid, duplicate or unresolved row | Validate whole request atomically before candidate construction | No silent omission |

Preserve exact metadata, ordered header, seed ownership, unchanged fields and all unrelated baseline rows. Receipt and disbursement resolution are owned exclusively by ora_reference_lookups.md. Source CODE-01/02/03/07/10/18/21/22/23; repository Run Book/Data Loader governance.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.DESIGN | step | 50 | design_enforcement | pass->CTTM.HANDOFF;blocked->CTTM.STOP | CTTM.REFERENCE | stop | Applicable task request |
