# Position Budgets Design Enforcement

## Purpose

Defines the mandatory Position Budget allocation-design gate evaluated after
the profile and Enterprise allocation dependencies. It does not perform
lookups, apply defaults, or change Enterprise configuration.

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
| 1 | Confirm current budget | Read one exact current budget when an existing record is targeted |
| 2 | Confirm Enterprise configuration | Retain one supported Allocate By value for create or edit |
| 3 | Validate allocation attributes | Match the proposed complete allocation attributes to Allocate By |
| 4 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| ALLOCATION_CONFIG | Create or edit | Blocking | resolve_enterprise_allocate_by | Allocate By is blank, unsupported, ambiguous, or unavailable | Resolve one supported Enterprise Allocate By value | Lookup fix |
| CURRENT_BUDGET | Edit or delete | Blocking | read_position_budget | The current Position Budget is missing or ambiguous | Resolve one exact current Position Budget | Lookup fix |
| ALLOCATION_MATCH | Create or edit | Blocking | resolve_enterprise_allocate_by | The complete budget allocation attributes do not match the resolved Allocate By value | Correct the budget attributes to the configured allocation criteria | Input fix |
| DELETE_CONFIRMATION | Delete | Blocking | read_position_budget | The refreshed budget details were not shown and explicitly confirmed | Confirm the selected budget | Input fix |


| BUDGET_PLANNING | Create or edit | Warning |  | Planning horizon, complete allocation values, or alert behavior is not confirmed | Confirm the period and values, then test budget alerts before relying on them | Input fix |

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
| POSITION_BUDGET_PERIOD | OFGLOBALHR-4100 | Create or edit changes a budget period | Define clear budget periods and confirm the intended planning horizon. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when period dates or planning horizon changes. |
| POSITION_BUDGET_ALLOCATION_CRITERIA | OFGLOBALHR-4100 | Create or edit changes Allocate By or allocation scope | Choose Department, Location, or Department-Location criteria that match the organization's budgeting and accountability model. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when Allocate By or scope changes. |
| POSITION_BUDGET_VALUES | OFGLOBALHR-4100 | Create or edit changes allocated FTE, headcount, or amount | Maintain complete and accurate FTE, headcount, and budget amount values for each applicable allocation criterion. | Review confirmation | Confirm reviewed, Revise request, or Skip | Apply exact displayed values only and rerun allocation validation. |
| POSITION_BUDGET_ALERTS | OFGLOBALHR-4100 | Create or edit changes allocation values or controls | Review cumulative impact across matching Positions and test alerts during Position creation and updates before relying on them in production. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when allocations, matching Positions, or alert settings change. |
| POSITION_BUDGET_PREREQUISITES | OFGLOBALHR-2955, OFGLOBALHR-4100 | Create or edit a Position Budget | Review the budgeting profile option and the relevant Position status, Hiring Status, and Budgeted Position flag. Recommend an active Position, an Approved Hiring Status, and an enabled Budgeted Position flag for budget eligibility. If the user retains different values, explain the potential eligibility impact and allow the request to continue. | Review confirmation | Confirm reviewed, Revise request, or Skip | Refresh prerequisite evidence when profile, Position, status, Hiring Status, Budgeted Position flag, or effective-date context changes. |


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
| resolve_enterprise_allocate_by | Create or edit | One supported Allocate By value: Department, Location, or Department and Location | ora_reference_lookups.md |
| read_position_budget | Edit or delete | Exact current budget identity and allocation values | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every applicable blocking rule is satisfied | Evaluate applicable best-practice recommendations, then continue to the declared completion node |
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
| PB.ENFORCE_ALLOCATION | decision | 40 | design_enforcement | passed->PB.BEST_PRACTICE;not_required->PB.BEST_PRACTICE;blocked->PB.ERROR | PB.DEFAULTS | stop | After applicable current-budget, profile, Allocate By, and preservation rules |
| PB.BEST_PRACTICE | decision | 41 | design_enforcement | decision_required->PB.BEST_PRACTICE_DECISION;not_applicable->PB.ROUTE | PB.ENFORCE_ALLOCATION | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| PB.BEST_PRACTICE_DECISION | decision | 42 | design_enforcement | change_selected->PB.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->PB.ROUTE;skip->PB.ROUTE;decision_missing->PB.BEST_PRACTICE_DECISION_REQUIRED;invalid->PB.ERROR | PB.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
