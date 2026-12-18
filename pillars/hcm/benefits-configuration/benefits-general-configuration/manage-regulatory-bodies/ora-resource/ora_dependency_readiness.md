# Manage Regulatory Bodies Dependency Readiness

| Sequence | Dependency | Applies when | Ready condition |
|---|---|---|---|
| 1 | Active Run Book and selected environment | Mutation | The environment and task context match and the Run Book is active. |
| 2 | Live Organization loader contract | Source preparation or validation | Current metadata exposes the required root and classification association. |
| 3 | Supplied HDL keys | Update or inactivate | Validate supplied HDL keys and effective-date intent against loader metadata; no existing-record lookup. |
| 4 | Location resolution | Create or update when location is supplied or required | A complete explicit code pair exists, or the effective-dated locations LOV returns exactly one exact name/set-name match with `LocationCode` and `SetCode`. |

Classify each dependency as `satisfied`, `lookup`, `needs_input`, `unresolved`,
or `not_applicable`. For the location LOV returning 403, record non-error
`unverified_forbidden` and continue independent dependency checks. Do not convert
that status to a blocking unresolved dependency or fail a dependent gate solely
for the 403. Other `needs_input` and `unresolved` outcomes remain blocking.
Missing required source values or location codes are a separate
source-readiness gap before DAT preparation or preview; never invent values.
Mandatory metadata and supplied HDL key validation requirements remain in force.


Input-only name uniqueness is advisory under design enforcement and is not a dependency blocker. Do not query application records for create or rename uniqueness; supplied HDL key validation remains mandatory.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_REGBOD.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | ready->BEN_REGBOD.APPLY_DEFAULTS;forbidden->BEN_REGBOD.APPLY_DEFAULTS;blocked->BEN_REGBOD.HANDLE_ISSUE | BEN_REGBOD.VALIDATE_REQUEST | stop | Check evidence from the existing assisted workflow for each applicable dependency above; location LOV 403 records non-error unverified_forbidden and continues independent checks via forbidden; other unresolved dependencies, missing required source values, and supplied HDL key validation remain mandatory independently of advisory input-name uniqueness |
