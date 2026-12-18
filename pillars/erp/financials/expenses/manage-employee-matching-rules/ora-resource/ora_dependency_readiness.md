# Employee matching dependencies

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| employee_matching_level | Target lookup configuration level | Yes | All workbook requests | Verify | Selected Fusion environment | read_employee_matching_type | Configuration controls allowable operations | Resolve the exact target profile before proceeding | Configuration level |
| employee_matching_lookup | Existing target standard lookup and complete code inventory | Yes | All workbook requests | Verify | Selected Fusion environment | read_employee_matching_codes | The FSM data export can omit seeded values | Correct target access before proceeding | Code identity and dropdown options |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_DEPENDENCY | step | 2 | resolve_dependency | success->EMP_MATCH_LOOKUP | EMP_MATCH_INPUT | stop | Always |
