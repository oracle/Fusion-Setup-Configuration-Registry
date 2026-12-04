# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Profile option | `PJF_TERMINATED_EMPLOYEE_DAYS` | Every request | Yes |  |
| Level | `SITE` | Every request | Yes |  |
| Change route omitted | REST update | Set request | No |  |
| Explicit FSM request | FSM import; retain the user request in the Data Loader handoff | Set request | No |  |
| Core Data Loader FSM task session | Preserve explicitly requested FSM import; desired days come from the final prepared native CSV as defined in input validation | FSM task-rule hook; explicit FSM request required | No |  |
| Desired days omitted | View/no-op; preserve current value | View request | Yes | resolve_terminated_assignment_site_value |
| Desired days equal current value | No-op; report current value without a write or mutation approval | Set request | Yes | resolve_terminated_assignment_site_value |
| Desired days `0` | Store `0`; terminated-person option is hidden | Set request | No |  |
| Positive desired days | Store exact canonical input digits | Set request | No |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.APPLY_DEFAULTS | step | 8 | apply_default | applied->PJFTERM.ENFORCE_DESIGN;failure->PJFTERM.HANDLE_ERROR | PJFTERM.CHECK_READINESS | stop | Baseline is resolved |
