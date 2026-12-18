# Enterprise and runtime dependencies

Resolve labor schedule, effective-dated person assignment, payroll costing context, project/task/award and expenditure organization/type. Numbered assignment information and rule-attribute slots require the target mapping; do not equate them to GL or payroll costing segments by number. Preserve the effective date, run and assignment identity when resolving workforce data.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Person Assignment | Assignment Person ID | PersonId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Person Assignment | Assignment Business Unit Id | BusinessUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Person Assignment | Assignment Business Unit | BusinessUnitNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Person Assignment | Assignment Person Type | PersonType | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Id | ProjectId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Name | ProjectNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Number | ProjectNumberId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Sponsored Project Indicator (Y/N) | SponsoredFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Task Id | TaskId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Task Name | TaskNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Project Task Number | TaskNumberId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Contract Id | ContractId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Contract Name | ContractNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Contract Number | ContractNumberId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Award Owning Organization Id | AwardOwningOrgId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Award Owning Organization | AwardOwningOrgNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Expenditure Organization Id | ExpOrganizationId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Expenditure Organization Name | ExpOrganizationNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Expenditure Type Id | ExpenditureTypeId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Rule Expenditure Type | ExpenditureTypeNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Business Unit Id | BusinessUnitId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Business Unit Name | BusinessUnitNameId | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Labor Cost Distribution | Currency Code | CurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
