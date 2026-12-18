# Manage Legislative Data Groups Design Enforcement

## Purpose

Defines the mandatory Legislative Data Group identity and country-localization
design gates evaluated before preview or routing. It does not perform lookups,
apply defaults, or infer legislation.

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
| 1 | Confirm identity | Require zero exact Name matches for create or one exact target for other operations |
| 2 | Confirm context | Retain the current target values needed by the requested operation; for delete, retain only the fresh LegislativeDataGroupId locator |
| 3 | Resolve country localization | Resolve country-derived LegislationCode and DefaultCurrencyCode; use TerritoryShortName only when available |
| 4 | Confirm related setup | Require one exact related value when the request needs it |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Every request | Blocking | find_manage_legislative_data_groups | Create Name already exists, or another operation is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| CONTEXT | Current target context is required | Blocking | find_manage_legislative_data_groups | Required current values are absent or unresolved | Re-read one exact Legislative Data Group | Lookup fix |
| COUNTRY_CURRENCY | Create, or edit when Country or Currency changes | Blocking | resolve_country_localization | Country is unresolved, or Currency differs from its default | Supply one exact Country and its default Currency | Lookup fix |
| LOADER_CODES | Create | Blocking | resolve_country_localization | LegislationCode or DefaultCurrencyCode is blank | Resolve the required loader codes before preview; TerritoryShortName is optional | Lookup fix |
| TERRITORY_NAME | Create | Blocking |  | TerritoryShortName is invented or treated as mandatory when the resolver does not return it | Omit TerritoryShortName when it is unavailable | Input fix |
| RELATED | A related business value is supplied or required | Blocking |  | The related value is absent or ambiguous | Supply one exact related value | Input fix |
| ZAP_DELETE | Delete | Blocking | find_manage_legislative_data_groups | The target lacks one fresh LegislativeDataGroupId, the final artifact has any row other than one root DELETE row, contains MERGE, dates, split directives, country, currency, child, EFF, or source-system-key values | Re-read the exact target and rebuild the root-only DELETE row using its returned locator | Lookup or payload fix |



| LDG_CONFIGURATION | Create or edit | Warning |  | Country, legislation, currency, or cost allocation structure is not confirmed | Confirm the required country configuration before payroll setup | Input fix |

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
| LDG_COUNTRY_COVERAGE | OFGLOBALHR-3612 | Creating an LDG, or reviewing LDG coverage for a country in which the enterprise operates | Maintain at least one Legislative Data Group for each country in which the enterprise operates. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the country or enterprise operating scope changes. |
| LDG_NAMING | OFGLOBALHR-3612 | Create, or edit changes the LDG name | Use a unique, meaningful LDG name that identifies its legislative scope. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown and reruns identity checks. |
| LDG_CONFIGURATION | OFGLOBALHR-3612 | Create or edit before payroll objects are configured | Confirm the correct country or legislation, default currency, and cost allocation structure before configuring payroll objects. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when country, currency, cost allocation structure, or payroll-readiness context changes. |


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
| find_manage_legislative_data_groups | Target, current-context, create-uniqueness, or zap-delete evaluation | Exact Name result, current Legislative Data Group values, and a fresh LegislativeDataGroupId for delete | ora_reference_lookups.md |
| resolve_country_localization | Create, or edit when Country or Currency changes | One country code, default currency, and optional TerritoryShortName | ora_reference_lookups.md |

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
| LDG.DESIGN | decision | 6 | design_enforcement | passed->LDG.BEST_PRACTICE;not_required->LDG.BEST_PRACTICE;blocked->LDG.ERROR | LDG.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| LDG.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->LDG.BEST_PRACTICE_DECISION;not_applicable->LDG.ROUTE | LDG.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| LDG.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->LDG.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->LDG.ROUTE;skip->LDG.ROUTE;decision_missing->LDG.BEST_PRACTICE_DECISION_REQUIRED;invalid->LDG.ERROR | LDG.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
