# Performance obligation templates: design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identify | Verify task, baseline and environment |
| 2 | Validate | Resolve references and reject any invalid row before preview |
| 3 | Compare | Verify unchanged headers, translations and assignments |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Header change | Error |  | In-use change other than end date | Duplicate and date a replacement only through a qualified workflow | No |
| Child change | Error |  | Unverified reference or removal by omission | Clarify exact target and preserve other members | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POT.DESIGN | step | 50 | design_enforcement | success->POT.EXECUTION_GATE;failure->POT.RETURN_ISSUES | POT.DEFAULTS | stop | always |
