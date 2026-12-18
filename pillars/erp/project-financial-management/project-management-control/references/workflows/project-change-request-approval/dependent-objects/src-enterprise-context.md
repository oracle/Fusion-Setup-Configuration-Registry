# Enterprise and runtime dependencies

Resolve project number/name/ID, project unit, business unit, project organization, classifications, primary manager and resource roles. Project currency and project-ledger currency must be resolved independently. Project class category/code are enterprise classifications.

The attribute dictionaries in this folder describe registered dependent objects. Setup domains mentioned here may instead be referenced through fields on the transaction object; do not fabricate separate SRC objects for them.

| Consuming object | Referenced field | SRC attribute code | Resolution |
| --- | --- | --- | --- |
| Change Request Header | Raw Cost Change in Project Currency | tpcRawCost | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Burdened Cost Change in Project Currency | tpcBurdenCost | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Revenue Change in Project Currency | tpcRevenue | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Raw Cost Change in Project Ledger Currency | tpfcRawCost | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Burdened Cost Change in Project Ledger Currency | tpfcBurdenCost | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Revenue Change in Project Ledger Currency | tpfcRevenue | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Change Request Header | Project Currency | projectCurrencyCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Project Name | projectName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Primary Project Manager | primaryProjectManager | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Project Type Name | projectTypeName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Sponsored Project | sponsoredFlag | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Project Number | projectNumber | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Legal Entity Name | legalEntityName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Project Organization Name | projectOrganizationName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Project Unit Name | projectUnitName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project | Business Unit Name | businessUnitName | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project Resources | Project Role | projectRole | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project Classification | Project Class Category | projectClassCategory | Target setup or master data; resolve the name/code/ID in this field’s own scope. |
| Project Classification | Project Class Code | projectClassCode | Target setup or master data; resolve the name/code/ID in this field’s own scope. |

The workflow submitter runtime identity is distinct from transaction creator, preparer and last updater. When routing uses Task.creator, resolve the actual workflow submission identity. Do not assume that a Task fact is a selectable policy condition in a workbook that does not expose it.
