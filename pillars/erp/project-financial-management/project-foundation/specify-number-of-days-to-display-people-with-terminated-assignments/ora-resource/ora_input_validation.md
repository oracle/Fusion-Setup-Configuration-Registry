# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target | Fusion environment context | Block | Supply an exact target environment | Every request | resolve_terminated_assignment_days_profile |
| Operation | View, or set a Site value | View/no-op | Omit the desired days to view only | Every request |  |
| Change route | REST update by default; FSM import only when explicitly requested by the user and retained in the Data Loader handoff | Default REST update for set | Reject unknown/conflicting routes or an FSM session without an explicit FSM request; never silently switch | Set request |  |
| FSM desired days | ProfileOptionValue from the final prepared FND_APP_PROFILE_VALUE.csv matching the fixed profile/application and SITE keys in the manifest | Block FSM validation | Inspect final prepared CSV text even when no records array exists; reject a conflict with the requested days | FSM task-rule hook |  |
| Desired days | Canonical decimal integer `0` through `2147483647` | Block set | Supply one valid value | Set request |  |
| Approval | Exact preview approval through the selected Core workflow | Block mutation only; not read-only task-rule validation | REST uses provider approval; FSM uses Data Loader's final exact-archive approval after validation | Before a changed-value write |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Profile option is fixed as `PJF_TERMINATED_EMPLOYEE_DAYS` | Accept only this task profile | Every request |  |
| Scope is fixed as `SITE` | Reject Product or User scope | Every request |  |
| Desired days matches canonical decimal digits | Accept; otherwise reject signs, whitespace, decimal points, blank, and null | Set request |  |
| Desired days is in `0` through `2147483647` | Accept; otherwise reject | Set request |  |
| Desired days omitted | View current state; no write | View request |  |
| FSM package input | Require one matching prepared native value row with valid canonical days; never infer view mode from a missing records array when that row supplies days | FSM task-rule hook |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTERM.VALIDATE_INPUT | step | 1 | validate_input | valid->PJFTERM.READ_SCHEMA;invalid->PJFTERM.HANDLE_ERROR | none | stop | Every request |
