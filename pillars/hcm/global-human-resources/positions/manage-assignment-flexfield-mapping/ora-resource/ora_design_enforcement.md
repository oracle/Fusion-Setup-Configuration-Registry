# Manage Assignment Flexfield Mapping Design Enforcement

## Purpose

Defines the mandatory mapping compatibility, row-scope, template, parent-child
grouping, and approval gates evaluated before routing.

## Contents

- [Enforcement Order](#enforcement-order)
- [Design Rules](#design-rules)
- [Best-practice Recommendations](#best-practice-recommendations)
- [Recommendation Presentation Contract](#recommendation-presentation-contract)
- [Recommendation Decision Contract](#recommendation-decision-contract)
- [Design Lookup Requirements](#design-lookup-requirements)
- [Existing Validation Guidance](#existing-validation-guidance)
- [Enforcement Outcomes](#enforcement-outcomes)
- [Task Nodes](#task-nodes)

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Read-state check | Fully page the current mapping collection |
| 2 | Compatibility preflight | Confirm the requested source and destination segments are currently exposed, reject a context-specific source mapped to a global destination, and require destination uniqueness. Defer datatype, precision, and value-set compatibility to Fusion Data Loader when the action does not expose it |
| 3 | Row-scope check | Require zero duplicate mappings for create and one exact mapping for edit or delete |
| 4 | CUD-template check | For every CUD operation, preserve the raw live template except SourceRef fields and use the selected action's current contract |
| 5 | Parent-child grouping check | Require each independent request to have its own non-mutating root grouping row and unique FlexSegmentMappingGroupKey; only that request's child CUD rows may carry its key. Child updates and deletes also carry their actual FlexSegmentMappingId separately |
| 6 | Execution boundary | Preview the exact business effect, revalidate current state, obtain approval, and invoke only core.data-loader for CUD |
| 7 | Disclosure check | Omit internal synchronization configuration, routes, and transient identifiers from normal results |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| create or edit | Error | resolve_assignment_flex_context_segment | A requested segment is unavailable or the source is context-specific while the destination is global | Correct the source, destination, or scope pairing before preview | Yes |
| create or edit | Error | read_assignment_flex_mappings | Another current mapping uses the requested destination | Select an available destination before preview | Yes |
| every request | Error |  | The request supplies a legal-employer name, identifier, addition, removal, or association delta | Remove the legal-employer input. This task supports only Position Segment to Assignment Segment mappings and does not fetch or manage Legal Employer data | Yes |
| every request | Error | read_assignment_flex_mappings | Runtime contract or fully paged current state is unavailable | Rediscover and reread current resources | Yes |
| create, edit, or delete | Error | read_assignment_flex_mappings | Duplicate create key, ambiguous selector, or a requested delta outside one exact mapping | Correct the selector or requested values | Yes |
| child create, update, or delete | Error |  | The source omits an independent request's root AssignmentFlexfieldsMapping grouping row, sets a root RestAction, has a blank or mismatched FlexSegmentMappingGroupKey, reuses a key across independent requests, or exposes the grouping key in the custom-method payload | Rebuild the source with one non-mutating root grouping row and one fresh unique FlexSegmentMappingGroupKey for each independent request | Yes |
| child update | Error | read_assignment_flex_mappings | The child row omits the exact fetched FlexSegmentMappingId, uses that ID as the root grouping key, or uses a grouping key other than its matching independent request root | Rebuild the child row with the fetched mapping ID and its matching unique FlexSegmentMappingGroupKey | Yes |
| delete | Error | read_assignment_flex_mappings | The Delete row omits the exact fetched DeleteFlexSegmentMappingIdList, includes FlexSegmentMappingId, uses a grouping key different from its matching root row, or reuses a key assigned to another independent request | Rebuild the Delete row with the fetched delete-list ID and its matching unique FlexSegmentMappingGroupKey | Yes |
| create, edit, or delete | Error | fetch_assignment_flex_mapping_loader_template | The source is based on a generated compact sample, removes any non-SourceRef live template column, changes the live section order, or uses an action row that does not match the selected live-template action contract | Rebuild from the current raw template; omit only SourceRef fields and retain unused action sections as headers only | Yes |
| edit | Error | read_assignment_flex_mappings | The update row omits the exact fetched FlexSegmentMappingId, changes the live update-column order, uses a directive other than MERGE, or sets a nonblank update RestAction | Rebuild the update row from the raw template with MERGE, the fetched ID, and blank RestAction | Yes |
| create, edit, or delete | Error |  | Target or current state differs from preview, approval is missing, or a route other than core.data-loader is selected | Rebuild and approve the exact business delta; use the registered Data Loader business object | Yes |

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
| FLEX_MAPPING_COMPLETE_INPUT | OFGLOBALHR-4042 | Create or edit has source segment, destination segment, and scope | Configure the supplied mapping directly and ask only when a required mapping value is missing or unclear. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when a mapping key or scope changes. |
| FLEX_MAPPING_SCOPE | OFGLOBALHR-4042 | Create and scope is omitted | Consider the supported Enterprise configuration when scope is not explicitly supplied. | Review confirmation | Confirm reviewed, Revise request, or Skip | Apply only the exact scope shown; rerun scope and identity validation. |
| FLEX_MAPPING_COMPATIBILITY | OFGLOBALHR-4042 | Create or edit | Review context and ensure the destination segment is not mapped by another source segment. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when either segment or scope changes. |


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
| Technical validation detail | Explain context, data type, precision, value-set, or duplicate-destination technical details only when they prevent configuration or the user explicitly asks for the explanation. Otherwise present only the business-facing result and required correction. Compatibility validation remains owned by core.data-loader and Fusion. |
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
| read_assignment_flex_mappings | Every request | Current mappings and mapping identity | ora_reference_lookups.md |
| fetch_assignment_flex_mapping_loader_template | create, edit, or delete | Current raw DAT sections, headers, action-section order, and allowed SourceRef omission set | ora_reference_lookups.md |
| resolve_assignment_flex_context_segment | Create or edit supplies source or destination values | Current context and segment values with a valid scope pairing | ora_reference_lookups.md |

## Existing Validation Guidance

| Validation | When Required | Required Evidence | Owner |
|---|---|---|---|
| Fusion Data Loader validation | A submitted create or edit requires datatype, precision, or value-set compatibility | Fusion acceptance or actionable load diagnostic | core.data-loader |

## Enforcement Outcomes

| Outcome | When Used | Next Action |
|---|---|---|
| passed | Every applicable design rule is satisfied | Evaluate applicable best-practice recommendations, then continue to the declared routing node |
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
| AFM.DESIGN | decision | 7 | design_enforcement | passed->AFM.BEST_PRACTICE;not_required->AFM.BEST_PRACTICE;blocked->AFM.ERROR | AFM.DEFAULTS | stop | After validation, dependencies, read-only resolution, and defaulting |
| AFM.BEST_PRACTICE | decision | 8 | design_enforcement | decision_required->AFM.BEST_PRACTICE_DECISION;not_applicable->AFM.ROUTE | AFM.DESIGN | stop | Evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| AFM.BEST_PRACTICE_DECISION | decision | 9 | design_enforcement | change_selected->AFM.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->AFM.ROUTE;skip->AFM.ROUTE;decision_missing->AFM.BEST_PRACTICE_DECISION_REQUIRED;invalid->AFM.ERROR | AFM.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
