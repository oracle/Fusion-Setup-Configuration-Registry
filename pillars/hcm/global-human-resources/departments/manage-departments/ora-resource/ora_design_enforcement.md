# Manage Departments Design Enforcement

## Purpose

Defines the mandatory Department design gates evaluated before preview or
routing. It does not perform lookups, apply defaults, or create missing setup.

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
| 1 | Confirm identity | Resolve one exact business record for read, edit, inactivation, or delete-effective-split; confirm zero exact duplicates for create |
| 2 | Validate context | Confirm effective context and recognized fields |
| 3 | Validate dependencies | Resolve each supplied Department Set, Location, and Action Reason through its declared resolver |
| 4 | Validate mutation scope | Require the base Organization row and only applicable child rows |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| CLASSIFICATION_NAME | Every mutation, before preview and submission | Blocking |  | Any emitted Organization, OrgUnitClassification, or OrgInformation row omits ClassificationName or its value is not `Department` | Rebuild the source with `ClassificationName=Department` in every included row; block if live metadata does not support it | Source rebuild |
| IDENTITY | Read, edit, inactivate, or delete-effective-split | Blocking | find_manage_departments | Identity is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_departments | One or more exact matches already exist, or the uniqueness check is ambiguous | Supply a unique exact department identity | Input fix |
| EFF_SHAPE | An OrgInformation row is supplied | Blocking | read_department_eff_context | A complete supported loader key (including SequenceNumber when using the context user key), category, context discriminator, context value, or configured multirow unique key is missing or inconsistent | Correct the EFF row through input validation before preview; optional attribute flags do not waive key completeness | Input fix |
| CONTEXT | A date-effective or contextual value is requested | Blocking | find_manage_departments | Required effective context is absent or invalid | Supply one supported effective context | Input fix |
| DEPARTMENT_SET | Create supplies or defaults a Department Set | Blocking | resolve_department_set | Set identity is unresolved, ambiguous, or inconsistent | Resolve one exact set tuple | Lookup fix |
| LOCATION | A Location is supplied | Blocking | resolve_department_location | Location is unresolved, inactive, ineffective, or ambiguous | Resolve one exact effective Location | Lookup fix |
| ACTION_REASON | An Action Reason is supplied | Blocking | resolve_department_action_reason | Action Reason is unresolved or ambiguous | Resolve one exact current Action Reason | Lookup fix |
| DATE_EFFECTIVE_SPLIT_DELETE | delete-effective-split is requested | Blocking | resolve_department_delete_history | Source uses HDL DELETE, omits or misplaces `SET PURGE_FUTURE_CHANGES Y`, omits the resolved OrganizationId unique reference or an operation-required OrgUnitClassification association, would remove the logical first split, or does not exactly bound future splits to remove | Use the full generated Organization XLSX with one Data Loader Directives row, an Organization MERGE row with the resolved OrganizationId, confirmed retained EffectiveStartDate, and inclusive EffectiveEndDate, plus at least one operation-required OrgUnitClassification association; omit OrgInformation and non-key attributes | Source rebuild |
| DESIGN | A related organization value is used | Blocking |  | The value is inferred, copied, or not backed by one exact resolved reference | Supply or resolve one approved business value | Input fix |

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
| DEPARTMENT_NAMING | OFGLOBALHR-2950 | Create, or edit changes the Department name, title, or code | Use clear, meaningful department names and titles and a simple code that identifies the department without embedding location or hierarchy details. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity validation. |
| DEPARTMENT_EFFECTIVE_DATE | PM-GHR-BEST-PRACTICES | Create, edit, inactivate, or end-date | Review the effective date against the intended organizational change. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the operation or effective date changes. |
| DEPARTMENT_SET_SCOPE | PM-GHR-BEST-PRACTICES | Create or edit assigns a reference-data set | Retain a department in COMMON when it is shared across Business Units or may be reused later; use a Business-Unit-specific set only after confirming no future cross-Business-Unit use is expected. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the set, Business Unit usage, or reuse expectation changes. |
| DEPARTMENT_LIFECYCLE | OFGLOBALHR-2950 | Inactivate or end-date and resolve_department_position_impact confirms an active Position association | Review the associated active Position impact before proceeding; disclose that worker impact is unverified. | Impact warning | Revise request, Continue as configured, or Skip | Refresh Position association evidence if the effective date or target Department changes. |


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
| find_manage_departments | Read, edit, inactivate, delete-effective-split, create uniqueness check, or effective-context validation | Exact identity, uniqueness result, effective range, and current values | ora_reference_lookups.md |
| resolve_department_position_impact | Inactivate or end-date before lifecycle recommendation evaluation | Position association evidence scoped to the requested date and caller access; worker impact remains unverified | ora_reference_lookups.md |
| resolve_department_set | Create supplies or defaults a Department Set | One internally consistent SetId, SetCode, and SetName tuple | ora_reference_lookups.md |
| resolve_department_location | A Location is supplied | One exact active and effective Location | ora_reference_lookups.md |
| resolve_department_action_reason | An Action Reason is supplied | One exact current Action Reason | ora_reference_lookups.md |
| resolve_department_delete_history | delete-effective-split | Confirmed retained start, inclusive deletion end, and preserved predecessor values | ora_reference_lookups.md |
| read_department_eff_context | An OrgInformation row is supplied | Resolved context row identity and SequenceNumber, or confirmed availability for a new row | ora_reference_lookups.md |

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
| DEPT.DESIGN | decision | 6 | design_enforcement | passed->DEPT.BEST_PRACTICE;not_required->DEPT.BEST_PRACTICE;blocked->DEPT.ERROR | DEPT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| DEPT.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->DEPT.BEST_PRACTICE_DECISION;not_applicable->DEPT.ROUTE | DEPT.DESIGN | stop | For inactivate or end-date, run resolve_department_position_impact and disclose unverified Position or worker impact; then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| DEPT.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->DEPT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->DEPT.ROUTE;skip->DEPT.ROUTE;decision_missing->DEPT.BEST_PRACTICE_DECISION_REQUIRED;invalid->DEPT.ERROR | DEPT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
