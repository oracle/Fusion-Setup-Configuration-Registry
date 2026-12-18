# Manage Action Reasons Design Enforcement

## Purpose

Defines the mandatory Action Reason and usage-association design gates evaluated
before preview or routing. It does not perform lookups, apply defaults, or
create missing setup.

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
| 1 | Confirm object and identity | Require a supported object shape and one exact Action Reason or create-availability result |
| 2 | Resolve supplied references | Resolve each configured value, Country, role, and parent Action exactly |
| 3 | Validate association | Require both the Action and Action Reason before authoring an association |
| 4 | Confirm mutation control | Require current source, preview, approval, and the declared Data Loader route |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| REGISTERED_OBJECT | Every request | Blocking |  | ActionReasons does not support the requested operation, field, source shape, or association row | Use only the registered supported operation and shape | No |
| IDENTITY | Read, edit, delete, association work, or create uniqueness check | Blocking | find_manage_action_reasons | The Action Reason identity or Reason Code result is missing, ambiguous, or duplicated for create | Supply one exact target or unique Reason Code | Lookup fix |
| CONFIGURED_REFERENCE | A configured lookup value is supplied | Blocking | resolve_action_reason_common_lookup | The value is missing, disabled, ineffective, ambiguous, or incompatible | Resolve one compatible stored value | Lookup fix |
| COUNTRY | Country is supplied or required | Blocking | resolve_action_reason_country | Country is missing or ambiguous | Resolve one canonical country code | Lookup fix |
| ROLE | A role condition is supplied | Blocking | resolve_action_reason_role | The role is missing, inactive, or ambiguous | Resolve one active exact role | Lookup fix |
| ASSOCIATION | An Action Reason association is requested | Blocking | resolve_action_reason_action | The parent Action or Action Reason is unavailable or ambiguous | Resolve both exact parents before authoring the association | Lookup fix |
| SOURCE | A mutation is prepared | Blocking |  | XLSX source, key provenance, validation result, or immutable preview is missing or stale | Rebuild and validate the smallest current XLSX source | Source rebuild |
| PREVIEW_CONTENT | A mutation preview is prepared | Blocking |  | The preview omits the environment alias, operation, exact target, requested delta, preserved rows, resolved reference labels, XLSX source fingerprint, immutable Data Loader preview, or post-load reconciliation plan | Rebuild the complete immutable preview | Re-preview |
| SENSITIVE_OUTPUT | A preview or user-facing result is produced | Blocking |  | Credentials, runtime links, raw payloads, or transient IDs are exposed | Regenerate the output with sensitive and transient values removed | Re-preview |
| APPROVAL | A mutation is ready for submission | Blocking |  | Approval is absent, stale, bound to different target, source, metadata, preview, or reconciliation evidence, or any displayed or source value changed after approval | Obtain approval for the exact immutable preview | Re-preview |
| ROUTE | Create, edit, or delete | Blocking |  | Fusion REST, FSM import, CSV omission, or an unapproved retry is proposed | Use only the declared Core Data Loader route | No |


| REASON_REUSE_ASSOCIATION | Create or edit | Warning |  | An existing reason is not considered or its Action association is not confirmed | Reuse a suitable reason and associate it with the correct Action | Input fix |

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
| ACTION_REASON_NAMING | OFGLOBALHR-3356 | Create, or edit changes the Action Reason name or code | Use a clear business-friendly name and a unique identifying code. Avoid another reason for the same business event. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| ACTION_REASON_DESCRIPTION | OFGLOBALHR-3356 | Create or edit leaves the description absent or unclear | Add a detailed, accurate description explaining when the reason is used. | Value replacement | Apply, Keep as configured, or Skip | Apply uses the exact proposed description shown. |
| ACTION_REASON_REUSE | OFGLOBALHR-3356 | Create and an existing Action Reason already meets the business need | Consider using the existing reason instead of creating another configuration. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the business event or existing reason changes. |
| ACTION_REASON_ASSOCIATION | OFGLOBALHR-3356 | Create or edit associates a reason to an Action | Confirm the correct Action and association dates; use Manage Actions when changing Action Reason association dates. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the Action or association dates change. |
| ACTION_REASON_EFFECTIVE_DATE | OFGLOBALHR-3356 | Create, edit, or change an association | Review the transaction and association effective dates. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the operation or date changes. |
| ACTION_REASON_CHANGE_IMPACT | OFGLOBALHR-3356 | Edit an existing reason or association | Review potential impact on employment flows, reporting, analytics, integrations, approvals, and worker transactions. | Impact warning | Revise request, Continue as configured, or Skip | Refresh current association evidence when the target or requested changes change. |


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
| find_manage_action_reasons | Target, association, or create-uniqueness evaluation | Exact Action Reason identity, effective context, current values, and cardinality | ora_reference_lookups.md |
| resolve_action_reason_common_lookup | A configured lookup value is supplied | One enabled effective compatible stored value | ora_reference_lookups.md |
| resolve_action_reason_country | Country is supplied or required | One canonical country code | ora_reference_lookups.md |
| resolve_action_reason_role | A role condition is supplied | One active exact RoleCode and RoleName | ora_reference_lookups.md |
| resolve_action_reason_action | An association is requested | One current compatible Action identity | ora_reference_lookups.md |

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
| AR.ENFORCE | decision | 6 | design_enforcement | passed->AR.BEST_PRACTICE;not_required->AR.BEST_PRACTICE;blocked->AR.ERROR | AR.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| AR.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->AR.BEST_PRACTICE_DECISION;not_applicable->AR.ROUTE | AR.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| AR.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->AR.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->AR.ROUTE;skip->AR.ROUTE;decision_missing->AR.BEST_PRACTICE_DECISION_REQUIRED;invalid->AR.ERROR | AR.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
