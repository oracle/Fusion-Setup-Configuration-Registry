# Manage Beneficiary Organizations Dependency Readiness

| Sequence | Dependency | Applies when | Ready condition |
|---|---|---|---|
| 1 | Active Run Book and selected environment | Mutation | The environment and task context match and the Run Book is active. |
| 2 | Live Organization loader contract | Source preparation or validation | Current metadata exposes the required root and classification association. |
| 3 | Supplied HDL keys | Update or inactivate | Validate supplied HDL keys and effective-date intent against loader metadata; no existing-record lookup. |
| 4 | Location resolution | Create or update when location is supplied or required | A complete explicit code pair exists, or the effective-dated locations LOV returns exactly one exact name/set-name match with `LocationCode` and `SetCode`. |

Classify each dependency as `satisfied`, `lookup`, `needs_input`, `unresolved`,
or `not_applicable`. For the location LOV returning 403, record non-error
`unverified_forbidden` and continue independent dependency checks; do not convert
that status to a blocking `unresolved` result or fail a dependent gate solely for
the 403. Other `needs_input` and `unresolved` outcomes remain blocking. Before
source preparation, require the fixed classification name and complete location
codes: unavailable required derived values are a separate source-readiness gap,
not a field-validation error caused by 403. Supplied HDL key validation and loader metadata
remain mandatory.

Name uniqueness within user input is advisory under design enforcement. The
validation of supplied HDL keys for update/inactivate remains required; do not query application records for create or rename uniqueness.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_ORG.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | ready->BEN_ORG.APPLY_DEFAULTS;forbidden->BEN_ORG.APPLY_DEFAULTS;blocked->BEN_ORG.HANDLE_ISSUE | BEN_ORG.VALIDATE_REQUEST | stop | Check evidence from the existing assisted workflow for each applicable dependency above; location LOV 403 records non-error unverified_forbidden and continues independent checks via forbidden; other unresolved dependencies, missing required source values, and supplied HDL key validation remain mandatory independently of advisory input-name uniqueness |
