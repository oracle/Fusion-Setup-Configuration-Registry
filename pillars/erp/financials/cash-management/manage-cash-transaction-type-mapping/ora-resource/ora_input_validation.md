# Cash transaction type mapping input validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_CASH_TRANSACTION_TYPE::TrxType, CE_CASH_TRANSACTION_TYPE::MappingType, CE_CASH_TRANSACTION_TYPE::PaymentTypeName, CE_CASH_TRANSACTION_TYPE::LegislationCode, CE_CASH_TRANSACTION_TYPE::PmtRctMthdKey, CE_CASH_TRANSACTION_TYPE::ActiveFlag -->
<!-- fscr-update-fields: CE_CASH_TRANSACTION_TYPE::TrxType -->

Source-backed create and unchanged-identity TrxType update are modeled. Payroll execution remains unresolved.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | create or update | Clarify business operation | Collect intended business effect | Always |  |
| Mapping identity | PmtRctMthdKey and explicit baseline ActiveFlag for update | Stop for exact identity | Use fresh exact-task baseline and reference readiness | AP/AR request |  |
| Business mapping | MappingType and TrxType | Ask for missing business values | Preserve intent and apply source-backed defaults only | Create |  |
| Update | Unchanged method, ActiveFlag and category; intended TrxType | Stop on identity change | Reconcile exact existing target | Update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver | Source IDs |
|---|---|---|---|---|
| TrxType | Required by primary service VO and EO. No transaction-type default proven. Maximum 30 characters from ADF string precision; reject overlength without truncation. Create: supported. Update: supported. | Request includes TrxType |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| MappingType | Needed to distinguish RECEIPT and DISBURSEMENT paths; payroll serialization requires separate closure. Do not invent a PAYROLL code or default category. Maximum 20 characters from ADF string precision; reject overlength without truncation. Create: supported. Update: unresolved. | Request includes MappingType |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| LastUpdateDate | Service/EO history ownership; not a required business input merely because EO marks it non-null. Owned by the application history mechanism. Create: unsupported. Update: unsupported. | Request includes LastUpdateDate |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| LastUpdatedBy | Service/EO history ownership; not a required business input merely because EO marks it non-null. Owned by the application history mechanism. Create: unsupported. Update: unsupported. | Request includes LastUpdatedBy |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| CreationDate | Service/EO history ownership; not a required business input merely because EO marks it non-null. Owned by the application history mechanism. Create: unsupported. Update: unsupported. | Request includes CreationDate |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| CreatedBy | Service/EO history ownership; not a required business input merely because EO marks it non-null. Owned by the application history mechanism. Create: unsupported. Update: unsupported. | Request includes CreatedBy |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| LastUpdateLogin | Service/EO history ownership; not a required business input merely because EO marks it non-null. Owned by the application history mechanism. Create: unsupported. Update: unsupported. | Request includes LastUpdateLogin |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| PaymentTypeName | Source/schema-known payroll reference field, paired with LegislationCode; not required for AP/AR solely because exported. Payroll create/update remains unresolved and blocked until exact serialization and reference resolution are qualified. No import default proven. Maximum 255 characters from ADF string precision; reject overlength without truncation. | Request includes PaymentTypeName |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| LegislationCode | Source/schema-known field paired with PaymentTypeName for payroll reference resolution. Payroll create/update remains unresolved and blocked until exact serialization and reference resolution are qualified. No import default proven. Maximum 255 characters from ADF string precision; reject overlength without truncation. | Request includes LegislationCode |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| PmtRctMthdKey | Receipt/disbursement method identity; representation depends on MappingType. No business-method default. Maximum 255 characters from ADF string precision; reject overlength without truncation. Create: supported. Update: unresolved. | Request includes PmtRctMthdKey |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| ActiveFlag | Explicit target flag for updates; import fills missing/blank with Y. Status-transition behavior is unresolved. Y on missing/blank in import hook and EO default; export normalizes null to Y. Maximum 1 characters from ADF string precision; reject overlength without truncation. Create: supported. Update: unresolved. | Request includes ActiveFlag |  | CODE-01; CODE-03; CODE-10; CODE-07 |
| SeededFlag | Not an ordinary customer-editable switch; preserve existing values until ownership contract is qualified. No create default proven. Maximum 1 characters from ADF string precision; reject overlength without truncation. Create: unresolved. Update: unresolved. | Request includes SeededFlag |  | CODE-01; CODE-03; CODE-10; CODE-07 |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Receipt reference required | Require one exact current reference | Resolve under routed read-only workflow | find_receipt_method_by_exact_name |
| Disbursement reference required | Require exact current method code | Resolve under routed read-only workflow | find_disbursement_method_by_exact_code |
| Any row invalid or unresolved | Stop complete request before candidate construction | Report all affected rows; do not silently filter |  |

Source: CODE-01/02/03/10/21. Actual template CSV header owns serialization order, including trailing blanks. Reject missing/extra fields, wrong task, wrong entity, unsafe or duplicate ZIP members. No unsupported business maximum is invented.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CTTM.INPUT | step | 10 | validate_input | pass->CTTM.DEFAULT;blocked->CTTM.STOP | none | stop | Applicable task request |
