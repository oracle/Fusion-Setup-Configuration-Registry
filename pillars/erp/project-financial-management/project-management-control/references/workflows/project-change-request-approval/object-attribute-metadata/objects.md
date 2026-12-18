# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Change Request Header | Change Request Header | ChangeRequestHeader | A change request associated with a project. | [Change Request Header](attributes/src-change-request-header.md) |
| Project | Project | Project | Project associated with the change request. | [Project](../dependent-objects/src-project.md) |
| Project Resources | Project Resources | ProjectResources | Resources assigned to the project and their project roles. | [Project Resources](../dependent-objects/src-project-resources.md) |
| Project Classification | Project Classification | ProjectClassification | Classification category and class code assigned to the project. | [Project Classification](../dependent-objects/src-project-classification.md) |
| Change Request Impact | Change Request Impact | ChangeRequestImpact | Resource impact associated with the change request. | Change Request Impact |

## Workflows

- [Project Change Request Approval](../policy-interpretation.md) — `PrjPjeChangeRequestApproval`
