# Manage Collective Agreements Design Enforcement

## Purpose

Defines the mandatory Collective Agreement design gates evaluated before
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
| 1 | Confirm operation and target | Require one supported operation and the exact applicable agreement or create-availability evidence |
| 2 | Confirm effective and EFF evidence | Require one effective row and current EFF metadata and values when applicable |
| 3 | Validate source scope | Keep the parent and requested EFF rows together with complete row identity |
| 4 | Confirm route safety | Require the Core Data Loader route and safe user-facing output |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| OPERATION | Every request | Blocking |  | Operation is missing, mixed, or unsupported by the registered Data Loader object | Select one supported operation | Input fix |
| TARGET_CARDINALITY | Read, edit, delete, or create uniqueness check | Blocking | find_manage_collective_agreements | The target, effective row, or uniqueness result has invalid cardinality | Supply one exact target and effective date, or a unique create identity | Lookup fix |
| EFF_METADATA | An EFF context or segment is requested | Blocking | resolve_collective_agreement_eff_metadata | Current context, segment, target attribute, type, cardinality, or category metadata is unavailable | Resolve the current EFF contract before authoring the row | Lookup fix |
| EFF_VALUE | A supplied EFF segment declares an LOV | Blocking | resolve_collective_agreement_eff_value_set | The value does not resolve to one compatible metadata-declared typed stored value | Supply one exact compatible EFF value | Lookup fix |
| EFF_ROW_IDENTITY | An EFF row is authored | Blocking | resolve_collective_agreement_eff_metadata | Parent and requested EFF rows are split, EFF_CATEGORY_CODE is absent, or required sequence or unique values are blank or repeated | Rebuild one parent-scoped source with complete distinct EFF row identity | Source rebuild |
| SENSITIVE_OUTPUT | A preview or user-facing result is produced | Blocking |  | Credentials, runtime links, raw payloads, or surrogate IDs are exposed | Regenerate the output with sensitive and transient values removed | Re-preview |
| ROUTE | A mutation is requested | Blocking |  | Fusion REST, FSM CSV, ZAP, permanent deletion, deactivation, or an unapproved retry is proposed instead of Core Data Loader | Use only the declared Core Data Loader route | No |


| AGREEMENT_PLANNING | Create or edit | Warning |  | Planned change lacks a future effective date or review, or bulk import was not explicitly requested | Use a future date for planned changes, review the change, and use bulk import only when requested | Input fix |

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
| COLLECTIVE_AGREEMENT_NAMING | OFGLOBALHR-3369 | Create, or edit changes the agreement name or code | Use a clear agreement name and unique identifying code. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| COLLECTIVE_AGREEMENT_EFFECTIVE_DATE | OFGLOBALHR-3369 | Create or edit | Provide a valid effective start date and use a future date for planned changes. Enter an end date only when the agreement has a defined expiry. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when dates or change timing changes. |
| COLLECTIVE_AGREEMENT_SCOPE | OFGLOBALHR-3369 | Create or edit changes scope or associations | Confirm the correct country, Legal Employer, Worker Union, and Bargaining Unit. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any association or effective date changes. |
| COLLECTIVE_AGREEMENT_DESCRIPTION | OFGLOBALHR-3369 | Create or edit leaves description or comment absent or unclear | Add a meaningful description and comment explaining the agreement's purpose and scope. | Value replacement | Apply, Keep as configured, or Skip | Apply only the exact description and comment shown. |
| COLLECTIVE_AGREEMENT_NEGOTIATORS | OFGLOBALHR-3369 | Create or edit | Add employee and employer negotiators when required. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when scope or negotiator requirements change. |
| COLLECTIVE_AGREEMENT_ATTACHMENT | PM-GHR-BEST-PRACTICES | Create completes successfully | Manually attach the verified collective-agreement document when required so users and application agents can understand its terms. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when the agreement document or version changes. |
| COLLECTIVE_AGREEMENT_BULK_ROUTE | OFGLOBALHR-3369 | CSV or ZIP import is proposed | Use bulk import only for explicitly requested bulk setup work. | Impact warning | Revise request, Continue as configured, or Skip | Re-evaluate when record volume or requested route changes. |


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
| find_manage_collective_agreements | Read, edit, delete, or create uniqueness check | Exact identity, effective row, current values, or create-availability evidence | ora_reference_lookups.md |
| resolve_collective_agreement_eff_metadata | An EFF context, segment, or row is requested | Context, segment, category, target attribute, type, cardinality, and row-identity contract | ora_reference_lookups.md |
| resolve_collective_agreement_eff_value_set | A supplied EFF segment declares an LOV | One compatible metadata-declared typed stored value | ora_reference_lookups.md |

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
| CA.ENFORCE | decision | 6 | design_enforcement | passed->CA.BEST_PRACTICE;not_required->CA.BEST_PRACTICE;blocked->CA.ERROR | CA.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| CA.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->CA.BEST_PRACTICE_DECISION;not_applicable->CA.ROUTE | CA.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| CA.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->CA.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->CA.ROUTE;skip->CA.ROUTE;decision_missing->CA.BEST_PRACTICE_DECISION_REQUIRED;invalid->CA.ERROR | CA.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |

## Date-effective Split Delete Gate

Block deletion unless all effective-dated splits were fetched and displayed through hcmDateEffectiveObjectChanges, a non-first displayed split is selected, and the source is a bounded HDL/Data Loader MERGE. Block REST or HDL DELETE, a missing `SET PURGE_FUTURE_CHANGES Y` directive, non-`YYYY/MM/DD` DAT dates, a source without the retained predecessor MERGE, or a range that deletes more than the selected contiguous splits.

## Strict Data Loader Route

The only permitted deletion implementation is hcmDateEffectiveObjectChanges for history resolution plus Core Data Loader/HDL MERGE for mutation. The source must contain `SET PURGE_FUTURE_CHANGES Y` and the retained predecessor MERGE bounded through the final selected split end date; it must contain no HDL DELETE instruction. For multiple noncontiguous selections, require newest-to-oldest separate preflight, preview, approval, merge submission, and timeline verification.

## Mutation Transport Enforcement

Block the request if hcmDateEffectiveObjectChanges is proposed as the mutation transport. It is read-only; HDL/Core Data Loader MERGE is the exclusive transport for deletion and effective-date updates.


## Corrected HDL Split-Deletion Contract (Supersedes Earlier Examples)

Use exactly one `SET PURGE_FUTURE_CHANGES Y` directive and one retained-predecessor `MERGE` row, with DAT dates in `YYYY/MM/DD`. The retained predecessor start and final selected end bound the contiguous removal. Reject HDL DELETE, mixed instructions, ISO DAT dates, first/only split deletion, and any REST mutation.
