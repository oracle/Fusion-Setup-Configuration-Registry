# Project Task attributes

Project and task context referred to by an invoice distribution, including project and task managers.

SRC object code: `ProjectTask`. Owner: Project Management. Synonyms apply only after selecting this object; an unqualified Amount, Manager or Name is not a unique attribute.

SRC workflow fact alias: `Project Task`. The qualified SRC label is `<fact alias>.<SRC attribute display name>`. Use the exact SRC label for SRC matching; policy display names and synonyms are interpretation vocabulary. Labels are in English. Use the target environment's language-specific metadata for localized runs.

SRC codes are case-sensitive. A missing or ambiguous SRC code remains unresolved; do not substitute a Java property or database column.

| Policy display name | Unambiguous synonyms in this object | SRC attribute display name (exact) | SRC attribute code | Description |
| --- | --- | --- | --- | --- |
| Business Unit Name | — | Business Unit Name | `businessUnitName` | Business Unit Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Legal Entity Name | — | Legal Entity Name | `legalEntityName` | Legal Entity Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Currency Code | — | Project Currency Code | `projectCurrencyCode` | Project Currency Code identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Project ID | — | Project ID | `projectId` | Project ID identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Project Ledger Currency Code | — | Project ledger Currency Code | `projectLedgerCurrencyCode` | Project Ledger Currency Code identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Project Manager | — | Project Manager | `projectManager` | Project Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Project Name | — | Project Name | `projectName` | Project Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Number | — | Project Number | `projectNumber` | Project Number identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Project Organization Name | — | Project Organization Name | `projectOrganizationName` | Project Organization Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Type ID | — | Project Type ID | `projectTypeId` | Project Type ID identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Project Type Name | — | Project Type Name | `projectTypeName` | Project Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Project Unit Name | — | Project Unit Name | `projectUnitName` | Project Unit Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Sponsored Indicator | — | Sponsored Indicator | `sponsoredFlag` | Sponsored Indicator in the Project Task context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Task Manager | — | Task Manager | `taskManager` | Task Manager in the referenced project/task context. Resolve the effective assignment and user identity before using it as an approver. |
| Task Name | — | Task Name | `taskName` | Task Name in this object context. Resolve the corresponding identity when names are duplicated. |
| Task Number | — | Task Number | `taskNumber` | Task Number identifying or classifying the referenced project/task context; keep identifiers distinct from display names. |
| Task Organization | — | Task Organization | `taskOrganization` | Task Organization in the Project Task context. Confirm the policy-specific value meaning when it is not defined by the source label. |
| Work Type Name | — | Work Type Name | `workTypeName` | Work Type Name in this object context. Resolve the corresponding identity when names are duplicated. |
