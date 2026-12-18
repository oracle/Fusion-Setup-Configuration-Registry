# Cash transaction type mapping dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing method master | Resolve current eligible reference before candidate |
| 2 | Current target identity | Compare complete fresh baseline and requested operation |
| 3 | Lookup values | Use source-backed code contract and authoritative Fusion membership validation |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CTTM-RECEIPT | Receipt method | Conditional | MappingType is RECEIPT | Lookup | Authorized current reference | find_receipt_method_by_exact_name | Names and internal IDs differ | Provide exact method name | PmtRctMthdKey |
| CTTM-DISBURSEMENT | Disbursement method | Conditional | MappingType is DISBURSEMENT | Lookup | Authorized current reference | find_disbursement_method_by_exact_code | Display label is not code | Provide exact method code | PmtRctMthdKey |
| CTTM-PAYROLL | Payroll payment type | Conditional | PaymentTypeName or LegislationCode requested | Blocked | Unqualified payroll serialization |  | Source first-row selection does not prove unique intent | Keep unresolved until source/runtime evidence closes the contract | None |
| CTTM-BASELINE | Exact target and collision check | Yes | Create or update | Verify | Fresh exact-task current export |  | Migration key excludes MappingType | Stop on ambiguity; verify internal resolved method plus flag across categories | Exact target identity |

Source: CODE-01/02/04/05/07/10/23. Do not create missing method master data or infer BU, ledger or set prerequisites. A current-data export and configured method do not replace required privileges or release compatibility.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.DEPENDENCY | step | 30 | resolve_dependency | pass->CTTM.REFERENCE;blocked->CTTM.STOP | CTTM.DEFAULT | stop | Applicable task request |
