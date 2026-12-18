# Maintain Project Enterprise Labor Resources Inputs

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.INPUT | step | 10 | validate_input | valid->MLR.DEFAULTS;invalid->MLR.ISSUES | none | stop | Every preparation, submit, status or resume request |
| MLR.ACTIONS | decision | 30 | evaluate_result | selected->MLR.LOOKUPS;none->MLR.NO_ACTION | MLR.DEFAULTS | stop | Four choices normalized and materialized |

## Parameter Intent Resolution

The four business choices are STRING Y/N values, not JSON Boolean payload values.
Resolve the user's intent to one choice before normalizing its value. Examples
are illustrative, not a closed vocabulary. Accept equivalent unambiguous business
wording; clarify whether an unspecified "update" means personal, additional, or
both. A generic update request must not silently enable both branches.

| Scheduler Parameter | User Intent |
|---|---|
| submit.argument1 | Create project labor resources for eligible employees/contingent workers selected by enabled maintenance conditions. |
| submit.argument2 | Remove managed staffing availability from applicable HCM-linked resources without an active primary assignment; this does not mean deleting a resource or person. |
| submit.argument3 | Refresh existing resource personal information from HCM, such as name, image and email. Keep separate from condition-derived assignments. |
| submit.argument4 | Refresh existing resource additional information from the selected maintenance conditions, such as pool, primary project role, calendar and rates. |

## Native Parameter Contract

| Position | Business Choice | Scheduler Parameter | Type | Values | Native Initial Default |
|---|---|---|---|---|---|
| 1 | Create resources | submit.argument1 | STRING | Y or N | Y |
| 2 | Remove resource availability | submit.argument2 | STRING | Y or N | Y |
| 3 | Update resource personal information | submit.argument3 | STRING | Y or N | N |
| 4 | Update resource additional information | submit.argument4 | STRING | Y or N | N |

Keep the requestParameters array in this order. Do not move removal after the
update choices merely because a functional sentence lists Create/Update/Remove.
There are no customer file columns or person, condition-name, business-unit,
resource-pool, project or date filters in this parameter contract.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and task | Selected environment and exact task identity | MLR.MISSING_INPUT | Resolve from the active project/Run Book or request the missing target choice | Every runtime request | |
| Business choices | Four named business choices or their ordered scheduler arguments | Apply only the documented initial defaults, then preview every resulting choice | Clarify ambiguous update wording; preserve explicit N | New submission preparation | |
| Action | At least one normalized Y | Return NO_ACTION with no submission when all four are N | Show that no work was selected; do not silently re-enable a choice | Prepared choices | |
| Request identity | Existing accepted request ID and matching task/job/target context | MLR.MISSING_INPUT for a genuine status/resume request | Retrieve actual authoritative receipt through the owning workflow; a missing local receipt is not proof of no prior submission | Status, resume or uncertain prior outcome | resolve_maintenance_request |
| Scope disclosure | Native enabled-condition scope and any already supplied business context | State that the process applies enabled conditions across matching people | Do not invent a person/condition filter or require a separate population export | Every selected action | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Flag shape | Normalize unambiguous Yes/No, true/false, ON/OFF or Y/N business input to uppercase Y/N strings. Reject another populated value or contradictory choices as MLR.INVALID_CHOICE | Each business choice | |
| Explicit blank or null | Do not treat an explicit blank/null as Yes, as omission, or as the prior request's value; request the specific missing choice | Choice explicitly blank/null | |
| Omitted choice | Materialize the documented native initial default only for a new preparation; show all four choices in preview | Choice omitted on new request | |
| Payload fields | Use the fixed job, application and product contract; exactly four requestParameters with unique names, STRING type and normalized Y/N values | Submission payload preparation | |
| Unsupported selectors | Do not invent condition, person, project, BU, pool or date arguments to narrow this process. Clarify a requested narrow scope against actual condition configuration | Narrow-scope request | |
| Scope | Disclose that enabled conditions and selected process branches can affect all matching people/resources; one example person is not a process filter. Supplied condition context is descriptive and not a separate submission prerequisite | Every selected action | |
| Request ID | Retain an actual positive scheduler identifier and matching task/job/target receipt; never invent one | Monitoring or recovery | resolve_maintenance_request |
| Requested identity-read outcomes | Keep actual read failure, scoped no-match and ambiguity distinct; do not label an acquisition error invalid customer input or infer that no business effects occurred | Supported status/result identity read actually requested | |
| Concurrent request | The process is self-incompatible; track actual accepted/queued state rather than resubmitting because execution has not started | Accepted request being tracked | resolve_maintenance_request |

## Business Scope and Outcomes

| Situation | What Happens |
|---|---|
| Enabled conditions | Process configured enabled conditions; disabled conditions do not authorize inclusion. |
| Overlapping conditions | Create at most one resource for a person; use verified configured ordering and inspect the applicable condition result. Equal-order tie parity requires separate verification. |
| Personal update only | Does not silently authorize the additional-information update choice. Actual affected personal fields and results come from process output and independent evidence. |
| Additional update only | Does not silently authorize the personal-information update choice. Condition-derived pool/role/calendar/rate effects must be disclosed. |
| Availability removal | Applies to relevant HCM employees/contingent workers without active primary assignment; resources outside those HCM person types are not inferred inactive. A failed HCM read is not inactivity evidence. |
| All choices N | Return NO_ACTION before submitting; no business effect or index refresh is claimed. |
| Reported no work | Preserve the native report/status evidence; do not manufacture a resource creation/update. |
| Mixed resource outcomes | Keep successful and failed resource outcomes separate; do not promise whole-run rollback. |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| New submission | Assessed | Prepare the four choices and broad-impact preview without condition-population, HCM eligibility or assigned-reference preflight reads | |
| Accepted request exists | Resume | Monitor/reconcile the same request through the owner; do not submit another request | resolve_maintenance_request |
