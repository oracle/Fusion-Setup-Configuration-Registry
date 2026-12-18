# Enterprise and runtime dependencies

Resolve project/contract types and statuses, project unit, project/contract/cost organizations, cost category/type/classification/source, work type, billing event type, person/job, nonlabor resource, unit of measure and currency. This workflow uses many display names backed by target IDs; resolve each pair in the target environment. Do not use generic chart-of-accounts segments as bill-transaction conditions.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Bill Transaction | Amount to Bill in Transaction Currency | AmountToBillInTransactionCurrency | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Business Unit | BusinessUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Contract Organization | ContractOrganizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Contract Status | ContractStatusCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Contract Type | ContractTypeId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Cost Business Unit | ExpenditureBusinessUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Cost Organization | ExpenditureOrganizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Nonlabor Resource Organization | NonLaborResourceOrgId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | System Person Type | PersonType | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Business Unit | ProjectBusinessUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Organization | ProjectOrganizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Role | ProjectRoleId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Status | ProjectStatusCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Type | ProjectTypeId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Project Unit | ProjectUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Bill Transaction Currency | BillTransactionCurrency | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Bill Transaction | Work Type | WorkTypeId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
