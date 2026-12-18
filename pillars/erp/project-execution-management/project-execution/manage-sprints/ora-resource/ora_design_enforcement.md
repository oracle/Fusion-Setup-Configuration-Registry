# Sprint Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | REST prior state | Require a verified saved record for update or update planning. Create and create planning require scoped absence or an independently verified existing record for comparison. |
| 2 | Date order | Compare the effective pair. Require strict order on create and date changes. Apply the saved equal-date exception only for an explicit Description-only update. |
| 3 | Native import identity | For create or update that proceeds past REST and date checks, reconcile names and any saved baseline using the verified populated export supplied by the skill's FSM export workflow. |
| 4 | Comparison | Determine whether the supplied values match the saved sprint. Preserve omissions and surface conflicts. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| create, plan_create, or update or plan_update with either date supplied | Mandatory | | The proposed Start Date is on or after the proposed End Date | Report Start Date must be before End Date. On an update use the verified saved counterpart for an omitted date, including a Finish Date-only change. If the counterpart cannot be verified the date check is not assessed. | No inferred date correction |
| update or plan_update supplies only Description | Mandatory | read_sprint_by_id | The saved Start Date is after the saved End Date, or the proposed row would alter the saved ID, name or either date | Preserve the verified dates, including when both are already equal, and apply only the requested Description. A reversed saved date pair still requires a date correction. | No inferred date or identity change |
| Create supplied as a sprints list | Mandatory | find_sprints_in_scope | Two requested names match after case folding and trimming surrounding whitespace, or a row has an ambiguous or unverified native identity | Block the entire list before archive preparation and report the affected rows. For each unambiguous row, use the absence or exact saved match rules. Keep every row in request order, including any row whose supplied values already match. | No row skipping or inferred rename |
| A verified existing sprint is in scope for single-record evaluation | Mandatory | read_sprint_by_id | The exact native identity or comparison cannot be verified where required | Return ALREADY_MATCHES when every supplied business value matches the verified sprint and any required native identity check passes. An explicit empty Description matches saved null or empty text. If a create differs, qualify the same name for an FSM update and preview the changes. For plan_create, show the proposed update without import. | Preserve the supplied name |
| plan_create with complete REST-scoped absence | Mandatory | find_sprints_in_scope | The observed absence is used to certify global uniqueness or import readiness | Report the visible REST scope and return the proposed values. Leave SprintId unassigned. | No inferred identity |
| create after complete REST-scoped absence | Mandatory | find_sprints_in_scope | The required populated export is missing or unverified, or the requested name equals an exported parent SprintName or a translation SprintName after case folding and trimming surrounding whitespace | Block before archive preparation. Treat an export-only match as a possible conflict and require identity reconciliation. With no match in either source, continue to archive validation. Keep the supplied name literal and leave SprintId unassigned. | No inferred identity |
| update, or create with an exact REST match | Mandatory | read_sprint_by_id | The required populated export is missing or unverified, or the independently read REST item cannot be bound to one exact native parent key | Require the REST SprintName to equal one exported parent SprintName literally. Block if the name, case variants, or translation aliases that match that name point to any other parent. Compare both saved dates as calendar dates and compare the saved Description literally to the parent SprintDesc, treating REST null and the empty CSV cell as equivalent. Block on any disagreement and never substitute a translation alias as the import key. | Preserve the saved import key and verified baseline |
| plan_update or update with verified identity and changed values | Mandatory | read_sprint_by_id | An omitted field would be overwritten | Show the exact proposed changes and preserved values. Show an explicit empty Description as a clear. Treat a saved null or empty Description as already matching that clear. An update candidate carries the full effective record and saved SprintId into preflight after the native identity check. A plan reports the REST baseline and its scope. | Preserve omitted values |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_sprints_in_scope | create, plan_create or update | Complete REST-scoped name result in the selected target | ora_reference_lookups.md |
| read_sprint_by_id | Existing record comparison | Verified saved ID, name, both dates and nullable Description | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|
| PJT.SPRINT.DESIGN | decision | 60 | design_enforcement | create_plan->PJT.SPRINT.RETURN_CREATE_PLAN;update_plan->PJT.SPRINT.RETURN_UPDATE_PLAN;already_matches->PJT.SPRINT.ALREADY_MATCHES;create_candidate->PJT.SPRINT.VALIDATE_CREATE_ARCHIVE;update_candidate->PJT.SPRINT.VALIDATE_UPDATE_ARCHIVE;invalid_dates->PJT.SPRINT.RETURN_ISSUES;conflict->PJT.SPRINT.RETURN_ISSUES;blocked->PJT.SPRINT.RETURN_ISSUES | PJT.SPRINT.DEFAULTS | stop | Evaluate Design Rules. Report a scoped plan from verified REST evidence. For create or update, require populated export evidence and pass the applicable native identity check before returning a candidate or already_matches. A qualified exact saved match with different values can use create_candidate so FSM updates the row by name. Require all bulk rows to pass. Return conflict for duplicate request rows or unresolved name variants, and blocked for missing or inconclusive evidence. |
