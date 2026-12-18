# Corporate card submission policy input validation

| Field | Validation Rule | If Missing or Invalid |
| --- | --- | --- |
| Workbook | Use the task workbook with All Business Units and Business Unit Policies entry sheets. Read only literal cells and reject populated cells outside the entry columns | Provide a refreshed workbook with the expected layout |
| Business Unit | Each populated specific-unit row names one active destination unit. The global row is separate | Correct the row using the target dropdown |
| Enable Corporate Card Transaction Age Limit | Resolve the effective lookup meaning or code for each populated row | Refresh references and correct the invalid row |
| Days | For Yes, supply an integer between 0 and 2147483647. For No or inherit, leave days empty | Correct the policy row |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_INPUT | step | 1 | validate_input | success->CCSP_DEP | none | stop | Validate the workbook shape and literal cells |
