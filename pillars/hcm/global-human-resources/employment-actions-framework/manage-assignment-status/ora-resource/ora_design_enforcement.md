# Manage Assignment Status Design Enforcement

## Purpose

Defines the mandatory Assignment Status design gates evaluated before preview
or routing. It does not perform lookups, apply defaults, or create missing
setup.

## Contents

- [Enforcement Order](#enforcement-order)
- [Design Rules](#design-rules)
- [Best-practice Recommendations](#best-practice-recommendations)
- [Recommendation Presentation Contract](#recommendation-presentation-contract)
- [Recommendation Decision Contract](#recommendation-decision-contract)
- [Design Lookup Requirements](#design-lookup-requirements)
- [Enforcement Outcomes](#enforcement-outcomes)
- [Task Nodes](#task-nodes)

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm identity | Resolve one exact business record |
| 2 | Validate create or edit fields | Confirm required create fields, editable fields, and valid date range |
| 3 | Validate dependencies | Resolve payroll, HR, and default-flag lookup values |
| 4 | Validate FSM source | Obtain and validate the fresh same-task FSM archive and scoped object CSV |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Every request | Blocking | find_manage_assignment_status | Identity is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| CREATE_PAYROLL | Create | Blocking | resolve_payroll_system_status | Payroll status is absent, unsupported, or unresolved | Supply one exact supported payroll status | Lookup fix |
| CREATE_HR | Create | Blocking | resolve_hr_system_status | HR status is absent, unsupported, or unresolved | Supply one exact supported HR status | Lookup fix |
| EDIT | Edit | Blocking | find_manage_assignment_status | AssignmentStatusCode, PaySystemStatus, or PerSystemStatus changes | Preserve immutable edit fields and submit a supported change | Input fix |
| DEFAULT | A default flag is supplied | Blocking | resolve_default_flag | Default flag is unresolved or ambiguous | Resolve one exact compatible stored value | Lookup fix |
| FSM_PACKAGE | Create or edit | Blocking | validate_assignment_status_fsm_package | A fresh same-task export cannot be obtained or its marker, CSV, keys, or scope is invalid | Obtain and validate a fresh same-task export automatically | Source rebuild |
| ROUTE | Create, edit, or delete is requested | Blocking |  | The request bypasses the reviewed FSM ZIP and Core Data Loader, or requests delete | Use the approved Core Data Loader FSM create or edit route; delete is unsupported | No |


| STATUS_CONFIGURATION | Create or edit | Warning |  | Existing status, HR or payroll status, defaulting, or downstream impact is not reviewed | Reuse a suitable status and confirm configuration and impact | Input fix |

## Best-practice Recommendations

Evaluate recommendations only after all applicable blocking rules pass. Every
row is advisory and nonblocking. Process applicable rows in table order and
render one business-facing evidence card per Recommendation ID. The Decision
Mode determines the user-facing choices and internal outcome. Never silently
apply a recommendation. Keep Source ID as internal authoring traceability; do
not expose internal Jira or Confluence references in the customer response.
A recommendation decision never authorizes a live mutation.

| Recommendation ID | Source ID | Applies When | Recommendation | Decision Mode | User Decision | Resume Behavior |
|---|---|---|---|---|---|---|
| ASSIGNMENT_STATUS_NAMING | OFGLOBALHR-3357 | Create, or edit changes the Assignment Status name | Use a clear business-facing Assignment Status name. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown and reruns identity checks. |
| ASSIGNMENT_STATUS_REUSE | OFGLOBALHR-3357 | Create and a predefined or existing status meets the business need | Use the existing status and create a custom status only for a distinct business need. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the requirement or matched status changes. |
| ASSIGNMENT_STATUS_SYSTEM_MAPPING | OFGLOBALHR-3357 | Create or edit | Review HR Status, Payroll Status, User Status, country, and action-defaulting values together. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any mapped status or applicability value changes. |
| ASSIGNMENT_STATUS_DEFAULT | OFGLOBALHR-3357 | Create or edit changes default behavior | Confirm deliberately whether the status should be the default. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when defaulting or country scope changes. |
| ASSIGNMENT_STATUS_CHANGE_IMPACT | OFGLOBALHR-3357 | Edit an existing status | Review potential impact on payroll, worker data loads, integrations, reporting, and Actions that default the status. | Impact warning | Revise request, Continue as configured, or Skip | Refresh current status evidence when the target or requested changes change. |


## Recommendation Presentation Contract

For every applicable recommendation, display a business-facing evidence card.
Show only resolved business values; never expose internal identifiers, raw
payloads, paths, endpoints, action metadata, Source ID, or internal evidence
fingerprints.

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Show the selected task object, operation, effective date when relevant, and the business values affected by the recommendation. |
| Submitted or current state | Show the relevant requested values and, for an existing record, freshly resolved current values. |
| Why this is shown | Explain the exact Applies When condition and evidence that made the recommendation applicable. Do not invent a violation or undocumented naming convention. |
| Resolved context | Show verified duplicate, dependency, association, scope, lifecycle, or product context using business-facing names and meanings only. Unavailable evidence is unverified, never evidence that no issue exists. |
| Recommended effect | Show the exact proposed business-value change for Value replacement, the existing record for Existing-record reuse, the impact and revision option for Impact warning, or the review subject for Review confirmation. |
| Safety statement | Show No change has been made. before the choices. |
| Decision choices | Show only the choices declared by the row's Decision Mode. |
| Mutation boundary | State that the recommendation decision does not approve a live mutation; the normal immutable preview and approval remain required. |

## Recommendation Decision Contract

Evaluate all applicable rows in table order and require one decision for each
Recommendation ID. Map user-facing choices to the internal outcomes below.
A decision set is complete only when every applicable ID has one valid decision.

| Decision Mode | User-facing Choice | Internal Outcome |
|---|---|---|
| Value replacement | Apply | change_selected |
| Value replacement | Keep as configured | preserve_selected |
| Existing-record reuse | Reuse existing | change_selected |
| Existing-record reuse | Continue with requested configuration | preserve_selected |
| Impact warning | Revise request | change_selected |
| Impact warning | Continue as configured | preserve_selected |
| Review confirmation | Confirm reviewed | preserve_selected |
| Review confirmation | Revise request | change_selected |
| Any mode | Skip | skip |
| Any mode | Missing decision | decision_missing |
| Any mode | Unsupported or contradictory decision | invalid |

Persist the following record for every applicable recommendation. Do not persist
credentials, payloads, internal identifiers, or protected runtime material.

| Persisted Field | Requirement |
|---|---|
| recommendation_id | Exact Recommendation ID from the applicable row. |
| source_id | Internal source traceability from the row; never display it to the customer. |
| request_fingerprint | Fingerprint of task identity, operation, target business identity, effective context, and submitted values. |
| evidence_fingerprint | Fingerprint of the resolved business evidence used to make the recommendation applicable. |
| displayed_recommendation | Recommendation and exact proposed business-value change, existing-record choice, impact, or review subject shown to the user. |
| decision_mode | Exact Decision Mode from the row. |
| selected_decision | Exact user-facing choice and its mapped internal outcome. |
| optional_rationale | User-provided rationale when supplied; never require one to continue. |
| decision_timestamp | Timestamp of the recorded decision. |

A changed request or changed evidence fingerprint invalidates the prior decision.
When any decision maps to change_selected, return
BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun
the same task from its start node. This full restart is the revalidation path:
all normal validation, dependency, lookup, defaulting, and design nodes must run
again before preview. Preserve_selected and skip continue without changing the
request. Decision_missing pauses safely at BEST_PRACTICE_DECISION_REQUIRED and
resumes at the decision node.


## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_manage_assignment_status | Exact read or edit target | Current assignment-status identity and values | ora_reference_lookups.md |
| resolve_payroll_system_status | Create supplies payroll status | Stored payroll status code | ora_reference_lookups.md |
| resolve_hr_system_status | Create supplies HR status | Stored HR status code | ora_reference_lookups.md |
| resolve_default_flag | Default flag is supplied | Stored Yes/No code | ora_reference_lookups.md |
| validate_assignment_status_fsm_package | Create or edit | Fresh export, exact marker, scoped object CSV, keys, source scope, and reviewed ZIP identity | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every applicable blocking rule is satisfied | Evaluate applicable best-practice recommendations, then continue to the declared routing node |
| not_required | No design rule applies to the requested operation | Evaluate applicable best-practice recommendations, then continue without changing the request |
| blocked | An applicable blocker remains or required evidence is unavailable | Stop and require the declared correction |
| decision_required | One or more best-practice recommendations apply | Render the evidence cards and collect one decision for each applicable Recommendation ID. |
| recommendation_preserved | Every applicable decision maps to preserve_selected or skip | Continue to the task's normal routing node without changing the request. |
| recommendation_change_selected | At least one applicable decision maps to change_selected | Return BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun the task from its start node. |
| decision_missing | One or more applicable Recommendation IDs has no decision | Return BEST_PRACTICE_DECISION_REQUIRED and preserve safe resume context. |
| invalid_decision | A decision is unsupported, contradictory, or not bound to the displayed recommendation and evidence | Route to the task error handler without authorizing a mutation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AS.ENFORCE | decision | 5 | design_enforcement | passed->AS.BEST_PRACTICE;not_required->AS.BEST_PRACTICE;blocked->AS.ERROR | AS.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| AS.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->AS.BEST_PRACTICE_DECISION;not_applicable->AS.ROUTE | AS.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| AS.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->AS.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->AS.ROUTE;skip->AS.ROUTE;decision_missing->AS.BEST_PRACTICE_DECISION_REQUIRED;invalid->AS.ERROR | AS.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
