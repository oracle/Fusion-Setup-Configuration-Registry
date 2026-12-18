# Manage Person Name Formats Design Enforcement

## Purpose

Defines the mandatory Name Format scope, reference, token, route, and preview
design gates evaluated before routing. It does not perform lookups, apply
defaults, or infer mask tokens.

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
| 1 | Confirm format scope | Resolve one country-scoped format and exclude unrelated source rows |
| 2 | Resolve component tokens | Resolve every supplied component or separator label to one stored token |
| 3 | Confirm mutation control | Require the declared Data Loader route and approved immutable preview |
| 4 | Confirm reconciliation | Require post-load evidence for the requested state |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| SCOPE | A source is prepared | Blocking |  | Source includes unrelated rows or baseline create rows | Rebuild the scoped XLSX source | Source rebuild |
| FORMAT_REFERENCE | A format target or country scope is required | Blocking | find_manage_person_name_formats | Country, format type, name type, or exact format is missing, inactive, or ambiguous | Resolve one exact current format scope | Lookup fix |
| COMPONENT_TOKEN | Create or edit supplies components or separators | Blocking | resolve_name_format_component_token | A label has no unique proven token in the applicable contract | Resolve every label to one supported stored token | Lookup fix |
| REPLACEMENT_COMPONENT | Create or edit supplies `<$preferred$$fallback$>` | Blocking | resolve_name_format_component_token | The replacement component does not contain exactly two independently proven core tokens in preferred-then-fallback order, or it contains nesting, punctuation, or separators | Rebuild the replacement component from the two resolved tokens | Source rebuild |
| LITERAL_SEPARATOR | A human-readable layout contains whitespace, a comma, or another literal character | Blocking | resolve_name_format_component_token | Whitespace is not mapped to `$SPA$`, a comma is not mapped to `$COM$`, or another character lacks one exact proven separator token | Resolve each literal before rebuilding the source | Lookup fix |
| FORMAT_MASK | A FormatMask source value is prepared | Blocking |  | The value contains an unescaped pipe | Backslash-escape every pipe and revalidate the complete mask | Source rebuild |
| MUTATION_ROUTE | Create, edit, or delete | Blocking |  | REST, FSM, CSV, or another mutation route is proposed | Use only Core Data Loader with business object NameFormat | No |
| APPROVAL | A mutation is ready for submission | Blocking |  | The immutable preview is absent, stale, or unapproved | Revalidate and approve the exact preview | Re-preview |
| VERIFY | After load | Blocking | find_manage_person_name_formats | Reconciliation does not prove the requested state | Report failed or unknown; do not replay automatically | No |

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
| NAME_FORMAT_DELIVERED_REUSE | OFGLOBALHR-3925 | Create or edit | Use delivered configuration when it meets the requirement and make scoped changes only for a business or legislative need. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Re-evaluate when the requirement or delivered match changes. |
| NAME_FORMAT_TYPE_READINESS | OFGLOBALHR-3925 | Create or edit changes Format Type | Confirm the Format Type exists in the PER_NAME_FORMATS lookup; establish a required new type through Manage Person Lookups first. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when Format Type or lookup evidence changes. |
| NAME_FORMAT_NONBLANK_COMPONENT | OFGLOBALHR-3925 | Create or edit changes components | Include at least one component that is never blank to avoid blank person names. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when components or conditions change. |
| NAME_FORMAT_GLOBAL_LOCAL | OFGLOBALHR-3925 | Create or edit changes Global or Local scope | Choose Global or Local deliberately; select legislation for Local and use Global for consistent enterprise-wide representation. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when scope, legislation, or language changes. |
| NAME_FORMAT_LOCAL_DISPLAY | OFGLOBALHR-3925 | A Local format is created or changed | Confirm enterprise global-name language, Local Name language, intended viewers, and the HR_LOCAL_OR_GLOBAL_NAME_FORMAT Site or User profile policy. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when language, audience, or profile policy changes. |
| NAME_FORMAT_STYLE_OWNERSHIP | OFGLOBALHR-3925 | Create or edit arranges name components | Treat Person Name Styles as the source of captured components and use Person Name Formats only to arrange them for a format type. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when components or style context changes. |
| NAME_FORMAT_REPLACE_CONDITION | OFGLOBALHR-3925 | Replace Condition is supplied or changed | Use it only for a fallback attribute; do not nest conditions or place punctuation, separators, or subcomponents in the condition. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when component or condition changes. |
| NAME_FORMAT_PRESERVATION | OFGLOBALHR-3925 | Edit | Preserve unrelated format rows and components. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when mutation scope changes. |
| NAME_FORMAT_POST_PROCESS | OFGLOBALHR-3925 | A name-format change, new-language installation, P2T, or data masking is completed | Run Apply Name Formats to Person Names, Keywords and LDAP manually when needed; do not schedule it routinely. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when the triggering change or process state changes. |
| NAME_FORMAT_RESULT_REVIEW | OFGLOBALHR-3925 | A format change is prepared or completed | Validate the intended person display, ordered-list, and keyword or name-search results. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate after any relevant format or language change. |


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
| find_manage_person_name_formats | Target, country scope, or reconciliation evaluation | Exact format identity, scope, ordered components, and current values | ora_reference_lookups.md |
| resolve_name_format_component_token | Create or edit supplies components or separators | One proven stored token for every ordered label | ora_reference_lookups.md |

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
| PNF.ENFORCE | decision | 5 | design_enforcement | passed->PNF.BEST_PRACTICE;not_required->PNF.BEST_PRACTICE;blocked->PNF.ERROR | PNF.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| PNF.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->PNF.BEST_PRACTICE_DECISION;not_applicable->PNF.ROUTE | PNF.ENFORCE | stop | Evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| PNF.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->PNF.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->PNF.ROUTE;skip->PNF.ROUTE;decision_missing->PNF.BEST_PRACTICE_DECISION_REQUIRED;invalid->PNF.ERROR | PNF.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
