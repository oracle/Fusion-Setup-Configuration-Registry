# Manage Actions Design Enforcement

## Purpose

Defines the mandatory Action and association design gates evaluated before
preview or routing. It does not perform lookups, apply defaults, or create
missing setup.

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
| 1 | Confirm object and identity | Require a supported object shape and one exact Action or create-availability result |
| 2 | Resolve supplied references | Resolve Country, Action Type, Action Reason, assignment status, and role values exactly |
| 3 | Validate association | Confirm the correct usage row, parents, role, and registered mapping shape |
| 4 | Confirm mutation control | Require current source, preview, approval, and the declared Data Loader route |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| REGISTERED_OBJECT | Every request | Blocking |  | Actions does not support the requested operation, field, source shape, parent chain, or association row | Use only the registered supported operation and shape | No |
| IDENTITY | Read, copy, edit, delete, association work, or create uniqueness check | Blocking | find_manage_actions | The Action identity, Action Code, association, or create result is missing, ambiguous, or duplicated | Supply one exact target or unique Action Code | Lookup fix |
| CONFIGURED_REFERENCE | A configured Action value is supplied | Blocking | resolve_action_common_lookup | Action Type, Action Reason, assignment status, or another configured value is missing, disabled, ineffective, ambiguous, or incompatible | Resolve one compatible stored value | Lookup fix |
| COUNTRY | Country is supplied or required | Blocking | resolve_action_country | Country is missing or ambiguous | Resolve one canonical country code | Lookup fix |
| ASSOCIATION_DATE | An association date changes | Blocking | find_manage_actions | The change targets a global Action Reason row instead of the matching action-reason usage row | Target the exact current usage row | Lookup fix |
| ROLE_MAPPING | An action-reason role mapping is requested | Blocking | resolve_action_role | The parents, Action Type, active role, or registered mapping shape is missing or inconsistent | Resolve the exact parents and active role, then use the registered mapping shape | Lookup fix |
| SOURCE | A mutation is prepared | Blocking |  | XLSX source, key provenance, validation result, or immutable preview is missing or stale | Rebuild and validate the smallest current XLSX source | Source rebuild |
| PREVIEW_CONTENT | A mutation preview is prepared | Blocking |  | The preview omits the environment alias, operation, exact target, requested delta, preserved rows, resolved reference labels, XLSX source fingerprint, immutable Data Loader preview, or post-load reconciliation plan | Rebuild the complete immutable preview | Re-preview |
| SENSITIVE_OUTPUT | A preview or user-facing result is produced | Blocking |  | Credentials, runtime links, raw payloads, or transient IDs are exposed | Regenerate the output with sensitive and transient values removed | Re-preview |
| APPROVAL | A mutation is ready for submission | Blocking |  | Approval is absent, stale, bound to different target, source, metadata, preview, or reconciliation evidence, or any displayed or source value changed after approval | Obtain approval for the exact immutable preview | Re-preview |
| ROUTE | Create, edit, or delete | Blocking |  | Fusion REST, FSM import, CSV omission, or an unapproved retry is proposed | Use only the declared Core Data Loader route | No |


| ACTION_REUSE_IMPACT | Create or edit | Warning |  | An existing Action is not considered, required Action Reasons are absent, or downstream impact is unreviewed | Reuse a suitable Action, create Reasons first, and review payroll, reporting, and integrations | Input fix |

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
| ACTION_NAMING | OFGLOBALHR-3355 | Create, or edit changes the Action name or code | Use a clear Action name and unique identifying code. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| ACTION_DESCRIPTION | OFGLOBALHR-3355 | Create or edit leaves the description absent or unclear | Add a detailed, accurate description explaining when the Action is used because application agents and users may rely on it. | Value replacement | Apply, Keep as configured, or Skip | Apply uses the exact proposed description shown. |
| ACTION_REUSE | OFGLOBALHR-3355 | Create and an existing Action already meets the business need | Consider using the existing Action instead of creating another configuration. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the requested business event or existing Action changes. |
| ACTION_REASON_SEQUENCE | OFGLOBALHR-3355 | Action Reasons will be associated with the Action | Create or confirm the Action Reasons before associating them with the Action. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when association scope or Action Reasons change. |
| ACTION_EFFECTIVE_CONFIGURATION | OFGLOBALHR-3355 | Create or edit | Review effective dates, Action Type, and applicable country, role, or termination type against the intended business event. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any referenced configuration or effective date changes. |
| ACTION_CHANGE_IMPACT | OFGLOBALHR-3355 | Edit an existing Action | Review potential impact on employment flows, Action Reasons, approvals, payroll, reporting, and integrations. | Impact warning | Revise request, Continue as configured, or Skip | Refresh current Action and association evidence when the target or requested changes change. |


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
| find_manage_actions | Target, association, date-row, copy-source, or create-uniqueness evaluation | Exact Action identity, current usage rows, effective context, and match cardinality | ora_reference_lookups.md |
| resolve_action_common_lookup | A configured Action value is supplied | One enabled effective compatible stored value | ora_reference_lookups.md |
| resolve_action_country | Country is supplied or required | One canonical country code | ora_reference_lookups.md |
| resolve_action_role | An action-reason role mapping is requested | One active exact RoleCode and RoleName | ora_reference_lookups.md |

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
| ACT.ENFORCE | decision | 6 | design_enforcement | passed->ACT.BEST_PRACTICE;not_required->ACT.BEST_PRACTICE;blocked->ACT.ERROR | ACT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| ACT.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->ACT.BEST_PRACTICE_DECISION;not_applicable->ACT.ROUTE | ACT.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| ACT.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->ACT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->ACT.ROUTE;skip->ACT.ROUTE;decision_missing->ACT.BEST_PRACTICE_DECISION_REQUIRED;invalid->ACT.ERROR | ACT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
