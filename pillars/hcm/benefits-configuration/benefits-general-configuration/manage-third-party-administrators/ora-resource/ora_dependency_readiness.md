# Manage Third-Party Administrators Dependency Readiness

| Sequence | Dependency | Ready condition |
|---|---|---|
| 1 | Active Run Book and selected environment | Task context and environment match. |
| 2 | Live Organization loader contract | Required root and classification association are available. |
| 3 | Supplied HDL keys | Validate supplied HDL keys and effective-date intent against loader metadata; no existing-record lookup. |
| 4 | Location resolution | Complete explicit code pair exists, or the effective-dated names lookup returns one exact match with codes. |

Classify each dependency as `satisfied`, `lookup`, `needs_input`, `unresolved`,
or `not_applicable`. Continue independent checks when the location LOV records non-error
`unverified_forbidden`; do not convert that 403 status into a blocking unresolved
dependency or fail a gate solely for the denial. Other applicable dependencies
must be satisfied. Missing required source values or location codes remain
a separate source-readiness gap before DAT preparation or preview. Never invent
values; mandatory metadata and supplied HDL key validation requirements remain in force.


Input-only name uniqueness is advisory under design enforcement and is not a dependency blocker. Do not query application records for create or rename uniqueness; supplied HDL key validation remains mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_TPA.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | ready->BEN_TPA.APPLY_DEFAULTS;forbidden->BEN_TPA.APPLY_DEFAULTS;blocked->BEN_TPA.HANDLE_ISSUE | BEN_TPA.VALIDATE_REQUEST | stop | Check evidence from the existing assisted workflow for each applicable dependency above; location LOV 403 records non-error unverified_forbidden and continues independent checks via forbidden; other unresolved dependencies, missing required source values, and supplied HDL key validation remain mandatory independently of advisory input-name uniqueness |
