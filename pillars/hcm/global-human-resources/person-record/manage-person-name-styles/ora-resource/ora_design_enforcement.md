# Manage Person Name Styles Design Enforcement

## Purpose

Defines the mandatory Name Style country, component, source-order, and route
design gates evaluated before preview or routing. It does not perform lookups,
apply defaults, or infer missing setup.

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
| 1 | Confirm identity | Resolve one exact business record |
| 2 | Validate country and structure | Confirm one country context, supported fields, and required last-name component |
| 3 | Validate dependencies | Resolve supplied components and order parent rows before child rows |
| 4 | Confirm route | Require the reviewed FSM source and Core Data Loader for create or ordinary field edit; reject deletion and component removal |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Every request | Blocking | find_manage_person_name_styles | Identity is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| COUNTRY | Read, create, or ordinary field edit of a country-specific style | Blocking | resolve_country_context | A supplied country or legislation is unresolved or ambiguous | Supply one exact country or legislation | Lookup fix |
| COMPONENT | A Name Component is supplied | Blocking | resolve_name_style_component | Component is not one enabled compatible PER_NAME_STYLE_ATTRIBUTES code | Resolve the component through Common Lookups | Lookup fix |
| STRUCTURE | Child setup rows are requested | Blocking | validate_parent_before_child | Parent row is absent, follows a child row, or a required last-name component is removed | Correct the scoped source rows | Input fix |
| ROUTE | Create or edit is requested | Blocking |  | The request bypasses the reviewed FSM ZIP and Core Data Loader | Use the approved Core Data Loader FSM create or edit route | No |
| DELETE_UNSUPPORTED | Whole-style deletion or child-component removal, including an edit that removes existing components | Blocking |  | Requested effect deletes a style or component; FSM imports do not delete existing records | Stop with unsupported-operation response; do not plan, preview, approve, or execute deletion through any route | No |


| NAME_STYLE_SAFETY | Create or ordinary field edit | Warning |  | Delivered components are removed, unsupported components are used, or an existing style is not considered | Reuse delivered setup where suitable and preserve required delivered components | Input fix |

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
| NAME_STYLE_DELIVERED_REUSE | OFGLOBALHR-3916 | Create a user-defined Person Name Style | Use a delivered style when it meets the requirement; create a user-defined style only when needed and maintain one style per country. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the country or matched delivered style changes. |
| NAME_STYLE_LAST_NAME | OFGLOBALHR-3916 | Create or edit changes components or required settings | Always include Last Name and do not make an Oracle-delivered required component inactive. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when component membership or required settings change. |
| NAME_STYLE_COMPONENT_SCOPE | OFGLOBALHR-3916 | Create or edit changes components | Use supported components; reserve Name Information 1 through 14 for localization and 15 through 30 for country-specific additions. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any component or country context changes. |
| NAME_STYLE_PROMPTS_ORDER | OFGLOBALHR-3916 | Create or edit changes prompts, order, or required settings | Use clear prompts and configure component order and required settings deliberately. | Value replacement | Apply, Keep as configured, or Skip | Apply only exact prompt, order, and required values shown. |
| NAME_STYLE_PREDEFINED_PRESERVATION | OFGLOBALHR-3916 | Editing or deleting a predefined style or delivered component | Mark an eligible component inactive instead of deleting it, and do not delete a predefined Person Name Style. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when style type or requested operation changes. |
| NAME_STYLE_USER_DEFINED_DELETE | OFGLOBALHR-3916 | Delete a user-defined style | Confirm that Universal Name will become the default for names already created with the style. | Impact warning | Revise request, Continue as configured, or Skip | Refresh style usage evidence if the target changes. |
| NAME_STYLE_SCOPED_UPDATE | OFGLOBALHR-3916 | Edit | Preserve unrelated configuration and verify final display prompts after completion. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when mutation scope changes. |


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
| find_manage_person_name_styles | Exact read or edit target | Parent style and expanded nameSetups | ora_reference_lookups.md |
| resolve_country_context | Country-specific read, create, or edit | CountryName and LegislationCode | ora_reference_lookups.md |
| resolve_name_style_component | Component is supplied | Stored component code | ora_reference_lookups.md |
| validate_parent_before_child | Create or edit source is prepared | Validated FSM package, keys, and row order | ora_reference_lookups.md |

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
| PNS.ENFORCE | decision | 5 | design_enforcement | passed->PNS.BEST_PRACTICE;not_required->PNS.BEST_PRACTICE;blocked->PNS.ERROR | PNS.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| PNS.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->PNS.BEST_PRACTICE_DECISION;not_applicable->PNS.ROUTE | PNS.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| PNS.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->PNS.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->PNS.ROUTE;skip->PNS.ROUTE;decision_missing->PNS.BEST_PRACTICE_DECISION_REQUIRED;invalid->PNS.ERROR | PNS.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
