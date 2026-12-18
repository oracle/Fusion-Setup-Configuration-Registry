# Manage Enterprise HCM Information Design Enforcement

## Purpose

Defines the mandatory Enterprise classification and EFF design gates evaluated
before preview or routing. It does not perform lookups, apply defaults, or
invent parent identifiers.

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
| 2 | Resolve classification parent | Follow the Enterprise enterpriseEFF envelope and resolve the ENTERPRISE classification row |
| 3 | Validate context | Confirm the EFF context and segment from current describe metadata |
| 4 | Validate source structure | Build the Organization, freshly resolved existing OrgUnitClassification, and changed OrgInformation rows with their resolved row identities and one logical-object effective date |
| 5 | Validate segment value | Require one typed value compatible with the resolved segment contract |
| 6 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| CLASSIFICATION_NAME | Every mutation, before preview and submission | Blocking |  | Any emitted Organization, OrgUnitClassification, or OrgInformation row omits ClassificationName or its value is not `Enterprise` | Rebuild the source with `ClassificationName=Enterprise` in every included row; block if live metadata does not support it | Source rebuild |
| IDENTITY | Every request | Blocking | find_enterprise | The effective Enterprise parent is absent or unresolved | Supply one effective date covered by the Enterprise row | Lookup fix |
| CLASSIFICATION_PARENT | An OrgInformation EFF row is built | Blocking | resolve_enterprise_classification | ENTERPRISE classification parent is absent, ambiguous, or not linked to OrgInformation | Resolve the classification parent from enterpriseEFF; do not guess it | Lookup fix |
| EFF_STRUCTURE | An OrgInformation EFF segment is supplied | Blocking | resolve_enterprise_context | Existing-row identity, SequenceNumber, flexfield code, EFF category, context, segment, or classification-parent link is missing | Rebuild the source with resolved row identity, EFF controls, and parent links | Source rebuild |
| MULTIROW_KEY | A multirow context is supplied | Blocking | resolve_enterprise_context | A configured unique-key segment is missing or duplicated | Complete the context user key | Input fix |
| SEGMENT_VALUE | A proposed EFF segment value is supplied | Blocking | validate_enterprise_segment_value | The value is missing, ambiguous, type-incompatible, or mapped to the wrong target attribute | Resolve one typed value for the declared target attribute | Lookup fix |
| DELETE_ROW | Date-effective delete | Blocking | resolve_enterprise_delete_history | Complete delete or ZAP is requested, the current history row is missing or ambiguous, or it is the first date-effective row | Confirm the displayed eligible current row or refuse the delete | Input fix |
| DESIGN | A context or segment value is required | Blocking |  | The value is inferred rather than configured or exactly resolved | Supply or resolve one approved business value | Input fix |

| ENTERPRISE_NAMING | Edit | Warning |  | Enterprise name is not the official organization name or contains environment identifiers | Use a simple, recognizable official name | Input fix |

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
| ENTERPRISE_NAMING | OFGLOBALHR-2952 | Create, or edit changes the Enterprise name | Replace Setup Enterprise with the organization's official legal or corporate name. Keep the name simple and recognizable, and avoid environment identifiers such as DEV, TEST, UAT, or PROD. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed name shown in the evidence card. Revalidate the changed name before routing. |
| ENTERPRISE_POSITION_OVERRIDES | PM-GHR-BEST-PRACTICES | Position synchronization is configured so Department, Job, Location, or Grade is inherited from Position | Consider setting Allow Override at Assignment to No for the inherited attributes so assignments remain aligned with the approved position design. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when synchronized attributes or override settings change. |
| ENTERPRISE_ASSIGNMENT_CONTROLLED_HOURS | PM-GHR-BEST-PRACTICES | Position synchronization settings are created or changed | Confirm that FTE and Working Hours remain assignment-controlled when that is the approved design. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when FTE, Working Hours, synchronization, or override settings change. |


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
| find_enterprise | Every request | Effective Enterprise identity, range, and current parent values | ora_reference_lookups.md |
| resolve_enterprise_classification | An OrgInformation EFF row is built | One ENTERPRISE classification parent and effective values | ora_reference_lookups.md |
| resolve_enterprise_context | A context or segment is requested | Context collection, segment contract, type, cardinality, and value-set contract | ora_reference_lookups.md |
| validate_enterprise_segment_value | A proposed segment value is supplied | One typed stored value for the declared target attribute | ora_reference_lookups.md |
| resolve_enterprise_delete_history | Date-effective delete | Complete history, one current row, effective range, and internal eligibility | ora_reference_lookups.md |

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
| ENT.DESIGN | decision | 10 | design_enforcement | passed->ENT.BEST_PRACTICE;not_required->ENT.BEST_PRACTICE;blocked->ENT.ERROR | ENT.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| ENT.BEST_PRACTICE | decision | 11 | design_enforcement | decision_required->ENT.BEST_PRACTICE_DECISION;not_applicable->ENT.ROUTE | ENT.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| ENT.BEST_PRACTICE_DECISION | decision | 12 | design_enforcement | change_selected->ENT.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->ENT.ROUTE;skip->ENT.ROUTE;decision_missing->ENT.BEST_PRACTICE_DECISION_REQUIRED;invalid->ENT.ERROR | ENT.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
