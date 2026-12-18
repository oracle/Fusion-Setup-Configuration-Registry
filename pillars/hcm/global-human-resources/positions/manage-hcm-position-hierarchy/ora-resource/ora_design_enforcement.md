# Manage HCM Position Hierarchy Design Enforcement

## Purpose

Defines the mandatory hierarchy graph, relationship, source-set, key, preview,
and verification design gates. It does not perform lookups, apply defaults, or
change an underlying Position implicitly.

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
| 1 | Confirm graph | When required, complete every page and validate all parent links. |
| 2 | Confirm operation identities | Resolve selected, parent, destination, child, and new Position identities for one effective context. |
| 3 | Prevent invalid design | Reject a self-parent, cycle, duplicate edge, no-op, missing original parent, and range gap. |
| 4 | Select the owning object | Use Position Hierarchy only for relationship rows; delegate Position attributes and Position lifecycle actions to Manage Positions. |
| 5 | Build the exact source set | Apply the build, add, move, remove, or combined Position plus Position Hierarchy create algorithm without extra rows. |
| 6 | Apply Data Loader keys | Prefer confirmed user keys; never invent source keys or surrogate identifiers. |
| 7 | Preview and approve | Bind the immutable operation-specific source set and complete assertions to one standalone approval. |
| 8 | Revalidate and verify | Recheck fresh state before upload and prove all relationships after completion. |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| GRAPH | View, build, existing-child add, move, removal, Position delete, or parent edit | Blocking | read_position_hierarchy_descendants | Required pagination is incomplete, or the graph has duplicate IDs, cycles, multiple parents, or unresolved or disconnected nodes | Correct access or hierarchy data and rebuild the graph | Lookup fix |
| MEMBERS | Every mutation | Blocking | resolve_position_hierarchy_members | A required Position or effective row is missing, ambiguous, inaccessible, or outside range, or a new child or duplicate lacks reviewed Position source in the combined load | Supply exact Position codes, a valid effective date, and any required reviewed Position source | Input fix |
| RELATIONSHIP | Build, add, move, or create link | Blocking | resolve_position_hierarchy_members | Child equals parent, destination is a descendant, the edge exists, or the relationship range exceeds either Position range | Select a valid parent and bounded range | Input fix |
| MOVE_MODE | move_position | Blocking | read_position_hierarchy_descendants | Move mode is absent, inferred, or not with_children or without_children | Supply one explicit supported mode | Input fix |
| MOVE_WITH_CHILDREN | move_position with children | Blocking | read_position_hierarchy_descendants | The workbook contains direct-child rows or changes a child relationship | Keep exactly one selected-Position relationship row | Source rebuild |
| MOVE_WITHOUT_CHILDREN | move_position without children | Blocking | read_position_hierarchy_descendants | Original parent is absent, the direct-child snapshot is stale or incomplete, or a direct child is omitted, duplicated, or assigned away from the original parent | Rebuild one XLSX with the selected row and exactly one row per direct child | Source rebuild |
| REMOVE | remove_from_hierarchy | Blocking | read_position_hierarchy_descendants | The selected node has no parent, its earliest relationship start is unknown, removal precedes that start, MERGE is not used for a later date, DELETE is not used for the same date, or children are not reassigned to the grandparent | Refresh the relationship history and rebuild the required removal and reparent rows | Source rebuild |
| COMBINED_CREATE | create_child_position or duplicate_position | Blocking | resolve_position_hierarchy_members | Position.xlsx or PositionHierarchy.xlsx is absent, their Business Unit or code differs, live validation fails, DAT members are not named Position.dat and PositionHierarchy.dat, or separate submissions are planned | Rebuild both reviewed sources and one immutable combined ZIP | Source rebuild |
| DELETE_POSITION | delete_position | Blocking | resolve_position_hierarchy_members | The Position has an incumbent or child, or deletion is attempted through Position Hierarchy | Remove dependencies, then use Manage Positions for the leaf Position delete | No |
| XLSX_SOURCE | Agent-authored relationship mutation | Blocking | inspect_position_hierarchy_loader_contract | Source is not a fresh reviewed Position Hierarchy XLSX, headers differ, or another sheet has data | Regenerate from live metadata and retain only required relationship rows | Source rebuild |
| KEYS | Any Data Loader row | Blocking | inspect_position_hierarchy_loader_contract | Source keys are partial or invented, PositionHierarchyId or GUID is unverified, a Business Unit ID conflicts with its name, or a required key alternative is incomplete | Use one confirmed Business Unit name-or-ID plus PositionCode pair for each side, confirmed Position IDs, or one complete explicit source-key strategy | Source rebuild |
| PREVIEW | Before load | Blocking | verify_position_hierarchy_result | Preview omits an affected row, old or new parent, effective range, environment alias, source identity, combined-ZIP fingerprint, dependency order, or verification assertion, or standalone approval is absent or stale | Rebuild the complete immutable preview and obtain standalone approval | Re-preview |
| VERIFY | After load | Blocking | verify_position_hierarchy_result | Affected relationships are not observed in fresh applicable reads | Return failed, reconcile current state, and do not retry automatically | No |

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
| POSITION_HIERARCHY_PARENT | OFGLOBALHR-2955 | Create or edit changes a Position's parent relationship | Assign every non-top Position to the appropriate valid Parent Position so the hierarchy has no unintended disconnected branches. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the child, parent, effective date, or ancestor evidence changes. |
| POSITION_HIERARCHY_EFFECTIVE_CONTEXT | OFGLOBALHR-2955 | Create or edit changes hierarchy membership | Confirm that parent and child Positions are effective for the requested hierarchy date. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when membership or effective date changes. |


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
| read_position_hierarchy_descendants | An operation requires descendants or cycle evidence | Complete parent map, descendant set, direct children, and page completeness | ora_reference_lookups.md |
| resolve_position_hierarchy_members | Every operation-specific Position or relationship | Exact identity, Business Unit, effective range, old parent, and later split | ora_reference_lookups.md |
| inspect_position_hierarchy_loader_contract | Every relationship mutation | Current section, headers, key alternatives, and source fingerprint | ora_reference_lookups.md |
| verify_position_hierarchy_result | Before approval assertion design and after load | Expected and observed child-parent relationships | ora_reference_lookups.md |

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
| POSH.DESIGN | decision | 9 | design_enforcement | passed->POSH.BEST_PRACTICE;not_required->POSH.BEST_PRACTICE;blocked->POSH.ERROR | POSH.DEPENDENCIES | stop | After validation, dependencies, lookups, and defaulting are complete |
| POSH.BEST_PRACTICE | decision | 10 | design_enforcement | decision_required->POSH.BEST_PRACTICE_DECISION;not_applicable->POSH.ROUTE | POSH.DESIGN | stop | Evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| POSH.BEST_PRACTICE_DECISION | decision | 11 | design_enforcement | change_selected->POSH.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->POSH.ROUTE;skip->POSH.ROUTE;decision_missing->POSH.BEST_PRACTICE_DECISION_REQUIRED;invalid->POSH.ERROR | POSH.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
