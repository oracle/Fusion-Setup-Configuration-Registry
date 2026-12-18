# Manage Person Types Design Enforcement

## Purpose

Defines the mandatory paired-key, System Person Type, source, route, and
preview design gates evaluated before routing. It does not perform lookups,
apply defaults, or redefine fixed System Person Types.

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
| 1 | Confirm paired identity | Resolve one enabled System/User Person Type pair |
| 2 | Protect fixed setup | Restrict mutations to supported User Person Type changes |
| 3 | Validate source | Keep the current scoped PersonType source; use one ordered DAT source for a document-specified mutation batch |
| 4 | Confirm mutation control | Require the declared Data Loader route and approved immutable preview |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Create, edit, delete, or exact read | Blocking | find_manage_person_types | The paired System/User business key is incomplete or ambiguous | Correct the complete pair and evaluate all required pages | Lookup fix |
| SYSTEM | Every change | Blocking | find_manage_person_types | A fixed System Person Type is redefined or deleted | Prepare only a supported User Person Type change | No |
| REFERENCE | A System Person Type is supplied | Blocking | resolve_system_person_type | The System Person Type is missing, disabled, or ambiguous | Resolve one enabled current System Person Type | Lookup fix |
| ACTIVE | Active is supplied | Blocking | resolve_person_type_active | Active does not resolve to one enabled current stored code | Resolve one exact enabled Active value | Lookup fix |
| SOURCE | Create, edit, delete, or document-specified mutation batch | Blocking |  | Source is stale, incomplete, unsafe, cannot represent every row, or contains unrelated changes | Rebuild the scoped source and revalidate it | Source rebuild |
| MUTATION_ROUTE | Create, edit, or delete | Blocking |  | REST, FSM, CSV, or another mutation route is proposed | Use only Core Data Loader with business object PersonType | No |
| APPROVAL | Create, edit, or delete | Blocking |  | Preview or approval is absent, stale, or bound to changed source bytes | Regenerate and approve the exact immutable preview | Re-preview |
| VERIFY | After load | Blocking | find_manage_person_types | Reconciliation does not prove the requested state | Report failed or unknown; do not replay automatically | No |

For a `PersonType` delete, the scoped loader source is an explicit DAT record
with the first field `DELETE`, not `MERGE`, and the second field `PersonType`.
Use the exact resolved `SystemPersonType` and `UserPersonType` business key;
do not substitute a `RestAction` column.

For a document-specified mutation batch, the scoped loader source is exactly one
ordered DAT file with one `METADATA|PersonType|...` header. The source may
contain supported `MERGE|PersonType|...` and `DELETE|PersonType|...` rows in
document order only when every row's current identity is resolved before the
file is built. Reject a row that needs an ID or state created earlier in the
same batch unless a current loader contract supplies a stable pre-resolved key;
do not use a stale ID or split the batch into separate uploads.


| PERSON_TYPE_DEFAULT | Create, edit, or inactivate | Warning |  | System type, default User Person Type, or replacement default is not confirmed | Maintain User Person Types within the correct System Person Type and preserve a valid default | Input fix |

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
| PERSON_TYPE_DELIVERED_REUSE | OFGLOBALHR-3931 | Create or edit a User Person Type | Use delivered System Person Types and maintain User Person Types only within the appropriate System Person Type. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the System Person Type or requirement changes. |
| PERSON_TYPE_NAMING_SCOPE | OFGLOBALHR-3931 | Create, or edit changes the User Person Type name or scope | Use a clear enterprise reporting or workforce-grouping category and avoid duplicate or overlapping categories. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed values shown and reruns identity checks. |
| PERSON_TYPE_DEFAULT | OFGLOBALHR-3931 | Create or edit changes default behavior | Select the default User Person Type deliberately because it affects reporting, display, and assignment defaults. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the default or System Person Type changes. |
| PERSON_TYPE_INACTIVATION | OFGLOBALHR-3931 | Inactivate a User Person Type that is the current default | Select a replacement default before inactivation when required. | Impact warning | Revise request, Continue as configured, or Skip | Refresh default evidence when the target or effective date changes. |
| PERSON_TYPE_PRESERVATION | OFGLOBALHR-3931 | Edit or inactivate | Preserve unrelated Person Type setup and review the proposed scoped change before approval. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when mutation scope changes. |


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
| resolve_system_person_type | A System Person Type is supplied | One enabled current code and meaning | ora_reference_lookups.md |
| find_manage_person_types | Identity, System Person Type, fixed-setup, or reconciliation evaluation | Exact paired business key, enabled state, current values, and current-run identity | ora_reference_lookups.md |
| resolve_person_type_active | Active is supplied | One enabled current stored code | ora_reference_lookups.md |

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
| PT.ENFORCE | decision | 5 | design_enforcement | passed->PT.BEST_PRACTICE;not_required->PT.BEST_PRACTICE;blocked->PT.ERROR | PT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| PT.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->PT.BEST_PRACTICE_DECISION;not_applicable->PT.ROUTE | PT.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| PT.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->PT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->PT.ROUTE;skip->PT.ROUTE;decision_missing->PT.BEST_PRACTICE_DECISION_REQUIRED;invalid->PT.ERROR | PT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
