# Manage Grades Design Enforcement

## Purpose

Defines blocking Grade design gates and non-blocking best-practice recommendations evaluated before routing.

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
| 1 | Validate dependencies | Resolve the Set and any supplied Action Reason before Grade lookups |
| 2 | Confirm identity | Resolve one target or confirm create availability using the resolved Set context |
| 3 | Validate mutation scope | Require the Grade row and only applicable child rows |
| 4 | Decide readiness | Continue only when no blocking rule remains |
| 5 | Present best practices | Present applicable recommendations and resolve one user decision before the Core Data Loader handoff |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Every request | Blocking | find_manage_grades | The Grade identity is absent or ambiguous, or the GradeCode and SetCode key collides; an exact name match alone is not a blocker | Supply GradeId or the complete GradeCode and SetCode key | Input fix |
| GRADE_SET | create | Blocking | resolve_grade_set | The explicit Set, or the declared COMMON default when both Set fields are omitted, is unresolved or inconsistent | Resolve one effective Set to a verified SetId and SetCode | Lookup fix |
| EFF_SHAPE | A GradeLegislative EFF row is supplied | Blocking |  | Its context discriminator, child key, or configured multirow unique key is incomplete | Correct the EFF row | Input fix |
| DELETE_MODE | Delete targets the Grade parent | Blocking |  | Zap versus effective-split intent is absent or ambiguous | Require the user to choose the destructive scope; never infer zap | Input fix |
| ZAP_DELETE | Zap delete | Blocking | find_manage_grades | The exact logical Grade is unresolved, the artifact uses `MERGE`, contains child rows, or mixes `DELETE` and `MERGE` for that Grade | Author one Grade `DELETE` row using GradeId or GradeCode and SetCode and disclose complete logical-object purge | Input or payload fix |
| DATE_EFFECTIVE_SPLIT_DELETE | Effective-split delete | Blocking | resolve_grade_split_deletion_range | The selected row is the first split, has no predecessor, is unresolved or ambiguous, or the final artifact does not use `SET PURGE_FUTURE_CHANGES Y` plus one Grade `MERGE` whose start is the predecessor start and whose end is the selected row end | Rebuild the bounded `MERGE` from complete fresh Grade history; never use `DELETE` for a split | Lookup or payload fix |


| GRADE_CONFIGURATION | Create or edit | Warning |  | Grade code or name is unclear, or legislative, type, or progression settings are not confirmed | Use a simple identifying code and confirm configuration before activation | Input fix |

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
| GRADE_NAMING | OFGLOBALHR-2956 | Create, or edit explicitly changes the Grade name or code | Use clear grade names and simple codes. Codes should only identify the grade, not include business details. Check for duplicate grade names before creating a new grade. When duplicates are found, warn and recommend a distinct name; allow the user to retain the duplicate after an explicit decision. | Value replacement | Apply, Keep as configured, or Skip | Apply returns the exact changed name or code through BEST_PRACTICE_RESTART_REQUIRED and reruns the task from its start node. Keep as configured and Skip preserve the submitted values and acknowledge any duplicate-name warning. Re-evaluate the warning when the final name, set, or effective date changes. |
| GRADE_CONFIGURATION | OFGLOBALHR-2956 | Create or edit before activation | Review the Legislative Data Group, Grade Type, effective dates, and relevant progression settings before activation. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any reviewed Grade configuration or effective date changes. |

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
| find_manage_grades | Every request | Exact identity, availability, and current values | ora_reference_lookups.md |
| resolve_grade_name_duplicates | Create or a restarted request with a changed final Grade name | Exact name matches and warning evidence within the resolved set and effective-date scope | ora_reference_lookups.md |
| resolve_grade_set | create | One verified SetId and SetCode from the explicit Set or the declared COMMON default | ora_reference_lookups.md |
| resolve_grade_action_reason | An Action Reason is supplied | One ActionReasonCode | ora_reference_lookups.md |
| resolve_grade_split_deletion_range | Effective-split delete | Complete ordered history, non-first eligibility, predecessor start, selected-row end, and verification evidence | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every blocking rule is satisfied | Evaluate applicable best-practice recommendations, then continue to routing |
| not_required | No design rule applies | Evaluate applicable best-practice recommendations, then continue unchanged |
| blocked | A blocker remains | Stop and correct it |
| decision_required | One or more best-practice recommendations apply | Render the evidence cards and collect one decision for each applicable Recommendation ID. |
| recommendation_preserved | Every applicable decision maps to preserve_selected or skip | Continue to the task's normal routing node without changing the request. |
| recommendation_change_selected | At least one applicable decision maps to change_selected | Return BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun the task from its start node. |
| decision_missing | One or more applicable Recommendation IDs has no decision | Return BEST_PRACTICE_DECISION_REQUIRED and preserve safe resume context. |
| invalid_decision | A decision is unsupported, contradictory, or not bound to the displayed recommendation and evidence | Route to the task error handler without authorizing a mutation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| GRD.DESIGN | decision | 6 | design_enforcement | passed->GRD.BEST_PRACTICE;not_required->GRD.BEST_PRACTICE;blocked->GRD.ERROR | GRD.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting |
| GRD.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->GRD.BEST_PRACTICE_DECISION;not_applicable->GRD.ROUTE | GRD.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| GRD.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->GRD.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->GRD.ROUTE;skip->GRD.ROUTE;decision_missing->GRD.BEST_PRACTICE_DECISION_REQUIRED;invalid->GRD.ERROR | GRD.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
