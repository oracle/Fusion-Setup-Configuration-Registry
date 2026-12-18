# Manage Divisions Design Enforcement

## Purpose

Defines the blocking design gates for Manage Divisions.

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
| 1 | Confirm identity | Resolve one target or confirm create availability |
| 2 | Validate EFF value | Resolve each supplied value through its declared segment contract |
| 3 | Validate mutation structure | Require Organization, classification, and applicable EFF shape |
| 4 | Decide readiness | Continue only when no blocker remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| CLASSIFICATION_NAME | Every mutation, before preview and submission | Blocking |  | Any emitted Organization, OrgUnitClassification, or OrgInformation row omits ClassificationName or its value is not `Division` | Rebuild the source with `ClassificationName=Division` in every included row; block if live metadata does not support it | Source rebuild |
| IDENTITY | Every request | Blocking | find_manage_divisions | Identity is absent, ambiguous, or duplicated | Supply one exact unique identity | Input fix |
| CLASSIFICATION | Create, edit, or inactivate | Blocking |  | ClassificationCode is not `HCM_DIVISION` | Correct the classification row | Input fix |
| MODIFIED_OBJECTS_ONLY | Create, edit, or inactivate | Blocking |  | XLSX or DAT contains OrgInformation when the user did not explicitly request an Organization Information/EFF change | Remove the OrgInformation worksheet and its Data Loader Map row; retain only Organization and OrgUnitClassification | Source rebuild |
| EFF_SHAPE | An OrgInformation row is supplied | Blocking | resolve_division_eff_context | Its category, context discriminator, context value, or multirow unique key is incomplete | Correct the EFF row | Input fix |
| EFF_VALUE | A supplied EFF segment declares a value set | Blocking | resolve_division_eff_segment_value | Its stored value is missing, ambiguous, type-incompatible, or mapped to the wrong target attribute | Resolve one compatible stored value | Lookup fix |
| DATE_EFFECTIVE_SPLIT_DELETE | delete-effective-split is requested | Blocking | resolve_division_delete_history | Source uses HDL DELETE, omits `SET PURGE_FUTURE_CHANGES Y` or an operation-required classification association, would remove the logical first split, or does not exactly bound future splits to remove | Use an Organization MERGE row with the confirmed retained EffectiveStartDate and inclusive EffectiveEndDate, plus at least one operation-required `OrgUnitClassification` association; omit OrgInformation and non-key attributes | Source rebuild |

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
| DIVISION_NAMING | OFGLOBALHR-2954 | Create, or edit changes the Division name | Use a meaningful Division name that clearly identifies its business purpose. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown and reruns identity checks. |
| DIVISION_TREE_USAGE | OFGLOBALHR-2954 | Inactivate a Division and resolve_division_tree_usage confirms an effective Active Organization Tree node referencing its OrganizationId | Review the active organization-tree impact before proceeding. | Impact warning | Revise request, Continue as configured, or Skip | Refresh tree-usage evidence when the target Division or effective date changes. |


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
| find_manage_divisions | Every request | Exact identity, availability, and current values | ora_reference_lookups.md |
| resolve_division_tree_usage | Inactivate before lifecycle recommendation evaluation | Exact Division resolved through classification-filtered organizationsLOV, plus confirmed effective Active Organization Tree membership or an explicit no_visible_usage/unverified result | ora_reference_lookups.md |
| resolve_division_delete_history | delete-effective-split | Confirmed retained start, inclusive deletion end, and preserved predecessor values | ora_reference_lookups.md |
| resolve_division_eff_context | A Division EFF context or segment is requested or supplied | Context, segment, target attribute, type, cardinality, and value-set contract | ora_reference_lookups.md |
| resolve_division_eff_segment_value | A supplied EFF segment declares a value set | One typed stored value for the declared target attribute | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every blocker is satisfied | Evaluate applicable best-practice recommendations, then continue to routing |
| not_required | No rule applies | Evaluate applicable best-practice recommendations, then continue unchanged |
| blocked | A blocker remains | Stop and correct it |
| decision_required | One or more best-practice recommendations apply | Render the evidence cards and collect one decision for each applicable Recommendation ID. |
| recommendation_preserved | Every applicable decision maps to preserve_selected or skip | Continue to the task's normal routing node without changing the request. |
| recommendation_change_selected | At least one applicable decision maps to change_selected | Return BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun the task from its start node. |
| decision_missing | One or more applicable Recommendation IDs has no decision | Return BEST_PRACTICE_DECISION_REQUIRED and preserve safe resume context. |
| invalid_decision | A decision is unsupported, contradictory, or not bound to the displayed recommendation and evidence | Route to the task error handler without authorizing a mutation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DIV.DESIGN | decision | 8 | design_enforcement | passed->DIV.BEST_PRACTICE;not_required->DIV.BEST_PRACTICE;blocked->DIV.ERROR | DIV.DEFAULTS | stop | After validation, dependencies, and defaulting |
| DIV.BEST_PRACTICE | decision | 9 | design_enforcement | decision_required->DIV.BEST_PRACTICE_DECISION;not_applicable->DIV.ROUTE;unverified->DIV.ERROR | DIV.DESIGN | stop | For inactivation, run resolve_division_tree_usage; disclose access-scoped no_visible_usage and stop on unverified evidence. Then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| DIV.BEST_PRACTICE_DECISION | decision | 10 | design_enforcement | change_selected->DIV.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->DIV.ROUTE;skip->DIV.ROUTE;decision_missing->DIV.BEST_PRACTICE_DECISION_REQUIRED;invalid->DIV.ERROR | DIV.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
