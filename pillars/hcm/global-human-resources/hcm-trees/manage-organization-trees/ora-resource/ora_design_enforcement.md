# Manage Organization Trees Design Enforcement

## Purpose

Enforces the fixed Organization Tree structure, current member identity resolution, and internal creation parameters before common Trees execution.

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
| 1 | Select route | Use core.fusion-api.apps-common.trees for every operation |
| 2 | Confirm structure | Retain PER_ORG_TREE_STRUCTURE for the entire request |
| 3 | Resolve hierarchy members | Convert every supplied organization name to one current OrganizationId and preserve the requested parent graph |
| 4 | Bind creation parameters | Bind both seeded organization-tree parameter tuples internally for a create |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Blocking |  | The request bypasses core.fusion-api.apps-common.trees | Route the complete operation to the common Trees skill | Yes |
| Every request | Blocking |  | TreeStructureCode is not PER_ORG_TREE_STRUCTURE | Correct the structure code before planning | Yes |
| A hierarchy is supplied by organization name | Blocking | resolve_organization_members_by_name | Any organization name has zero or multiple exact matches, or a resolved ID is substituted with another value | Stop for a unique current organization identity; form the common Trees request from the resolved IDs and requested parent graph | Yes |
| Create tree | Blocking |  | The task does not bind the complete seeded data-source parameter collection | Bind the complete seeded parameter collection unchanged; never request it from the user | Yes |
| Update a version | Blocking | resolve_organization_tree_version_by_identity | A creation-only EffectiveEndDate default would overwrite an existing version value | Rebuild the update from the freshly resolved current version and only explicit changes | Yes |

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
| ORGANIZATION_TREE_NAMING | OFGLOBALHR-2953 | Create, or edit changes tree, code, or version name | Use meaningful names and codes that identify the hierarchy's business purpose. | Value replacement | Apply, Keep as configured, or Skip | Apply uses exact proposed values shown and reruns identity checks. |
| ORGANIZATION_TREE_RELEVANT_TYPES | OFGLOBALHR-3061 | Create or edit changes nodes | Include only organization types required for the intended business process. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when process scope or nodes change. |
| ORGANIZATION_TREE_VERSIONING | OFGLOBALHR-2953, OFGLOBALHR-3061 | Structural change is requested for an existing active tree | Create a new version for planned structural changes and retain prior versions for historical reference where required. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when target version or effective dates change. |
| ORGANIZATION_TREE_NODE_EFFECTIVITY | OFGLOBALHR-2953 | Create or edit adds or changes nodes | Confirm each organization node exists and is effective on the version start date. | Review confirmation | Confirm reviewed, Revise request, or Skip | Refresh node evidence when nodes or version start date changes. |
| ORGANIZATION_TREE_ACTIVATION | OFGLOBALHR-2953, OFGLOBALHR-3061 | Activate or change an active version | Audit and flatten before activation and maintain only one active version for a date. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when version dates, audit result, or active version changes. |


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
| resolve_organization_members_by_name | A hierarchy supplies organization names | One OrganizationId for every supplied name and the preserved parent graph | ora_reference_lookups.md |
| resolve_organization_tree_version_by_identity | An existing version is read or updated | Exact Draft version identity and current values to preserve | ora_reference_lookups.md |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| pass | Every applicable blocking design rule is satisfied | Evaluate applicable best-practice recommendations. |
| blocked | A blocking design rule remains or required blocking evidence is unavailable | Stop and require the declared correction. |
| decision_required | One or more best-practice recommendations apply | Render the evidence cards and collect one decision for each applicable Recommendation ID. |
| recommendation_preserved | Every applicable decision maps to preserve_selected or skip | Continue to the task's normal routing node without changing the request. |
| recommendation_change_selected | At least one applicable decision maps to change_selected | Return BEST_PRACTICE_RESTART_REQUIRED with the exact changed business values and rerun the task from its start node. |
| decision_missing | One or more applicable Recommendation IDs has no decision | Return BEST_PRACTICE_DECISION_REQUIRED and preserve safe resume context. |
| invalid_decision | A decision is unsupported, contradictory, or not bound to the displayed recommendation and evidence | Route to the task error handler without authorizing a mutation. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ORGTREE.DESIGN | decision | 5 | design_enforcement | pass->ORGTREE.BEST_PRACTICE;blocked->ORGTREE.ERROR | ORGTREE.DEFAULTS | stop | Every request |
| ORGTREE.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->ORGTREE.BEST_PRACTICE_DECISION;not_applicable->ORGTREE.CORE_HANDOFF | ORGTREE.DESIGN | stop | Evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| ORGTREE.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->ORGTREE.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->ORGTREE.CORE_HANDOFF;skip->ORGTREE.CORE_HANDOFF;decision_missing->ORGTREE.BEST_PRACTICE_DECISION_REQUIRED;invalid->ORGTREE.ERROR | ORGTREE.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
