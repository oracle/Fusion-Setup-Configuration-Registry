# Manage Grade Rates Design Enforcement

## Purpose

Defines the blocking Grade Rate gates evaluated before routing.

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
| 1 | Confirm identity | Resolve one exact target or confirm create availability |
| 2 | Validate dependencies | Resolve the LDG, Grade, lookup, and currency references |
| 3 | Validate source scope | Require the base row and only requested or changed value rows |
| 4 | Decide readiness | Continue only when no blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| TARGET_IDENTITY | Read, edit, or delete requires one target | Blocking | find_manage_grade_rates | The rate identity is absent or ambiguous | Supply one exact identity | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_grade_rates | An exact rate already exists or availability is ambiguous | Supply a unique identity | Input fix |
| PARENT_KEY | Every mutation | Blocking | resolve_grade_rate_ldg | The parent key is incomplete or mixes LDG name and ID | Use one complete Core-selected parent key | Source fix |
| VALUE_ROWS | GradeRateValue is included | Blocking | resolve_grade_rate_grade | A child key differs from the parent or its amount shape is invalid | Correct the child key or amounts | Input fix |
| RATE_OBJECT_ID | GradeRateValue is included | Blocking | resolve_grade_rate_grade | The workflow requests or accepts RateObjectId as end-user input, or neither the resolved GradeCode and SetCode user key nor a freshly resolved internal GradeId is available | Use GradeCode with SetCode by default; if Core Data Loader selects the internal-ID alternative, derive RateObjectId only from the resolved GradeId | Lookup or source fix |
| SOURCE_SCOPE | Every mutation | Blocking |  | The base row is absent or an unchanged GradeRateValue row is included | Keep the base row and only requested or changed value rows | Source fix |
| DATE_EFFECTIVE_SPLIT_DELETE | delete-effective-split is requested | Blocking | resolve_grade_rate_split_deletion_range | Source uses HDL DELETE, omits `SET PURGE_FUTURE_CHANGES Y`, would remove the logical first split, does not exactly bound future splits to remove, or includes GradeRateValue rows | Use a `Grade Rate` MERGE row with the confirmed retained EffectiveStartDate and inclusive EffectiveEndDate; omit non-key attributes and all GradeRateValue rows | Source fix |


| RATE_ASSOCIATION | Create or edit | Warning |  | Grade rate name is unclear or its grade or ladder association is not confirmed | Use a meaningful name and confirm the intended association | Input fix |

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
| GRADE_RATE_NAMING | OFGLOBALHR-3058 | Create, or edit changes the Grade Rate name | Use a meaningful rate name that identifies its business purpose. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown and reruns identity checks. |
| GRADE_RATE_ASSOCIATION | OFGLOBALHR-3058 | Create or edit changes the associated Grade or Grade Ladder | Associate the rate with the appropriate Grade or Grade Ladder. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the association or effective date changes. |
| GRADE_RATE_CONFIGURATION | PM-GHR-BEST-PRACTICES | Create or edit | Review currency, frequency, legislative scope, effective dates, and rate values together. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any reviewed rate configuration changes. |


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
| find_manage_grade_rates | Every request | Exact identity, availability, and current values | ora_reference_lookups.md |
| resolve_grade_rate_ldg | create or LDG validation | LDG name, ID, legislation, and default currency | ora_reference_lookups.md |
| resolve_grade_rate_grade | A value row is supplied | One active effective Grade, GradeCode, SetCode, and internal GradeId | ora_reference_lookups.md |
| resolve_grade_rate_split_deletion_range | A future effective split deletion is requested | Confirmed retained start, inclusive deletion end, predecessor values, and future GradeRateValue rows | ora_reference_lookups.md |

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
| GRAT.ENFORCE | decision | 5 | design_enforcement | passed->GRAT.BEST_PRACTICE;not_required->GRAT.BEST_PRACTICE;blocked->GRAT.ERROR | GRAT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting |
| GRAT.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->GRAT.BEST_PRACTICE_DECISION;not_applicable->GRAT.ROUTE | GRAT.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| GRAT.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->GRAT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->GRAT.ROUTE;skip->GRAT.ROUTE;decision_missing->GRAT.BEST_PRACTICE_DECISION_REQUIRED;invalid->GRAT.ERROR | GRAT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
