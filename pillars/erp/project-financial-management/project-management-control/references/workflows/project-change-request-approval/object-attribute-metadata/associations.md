# Project Change Request Approval object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Change Request Header | ChangeRequestHeader | Root | N | changeRequestId |
| Change Request Impact | ChangeRequestImpact | Change Request Header | Y | crResourceImpactId |
| Project | Project | Change Request Header | N | projectId |
| Project Classification | ProjectClassification | Change Request Header | Y | projectClassesId |
| Project Resources | ProjectResources | Change Request Header | Y | projectId |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
