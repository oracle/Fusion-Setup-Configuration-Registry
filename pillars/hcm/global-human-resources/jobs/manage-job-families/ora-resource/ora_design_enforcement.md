# Manage Job Families Design Enforcement

## Purpose

Defines the mandatory Job Family and Job Subfamily-association design gates
evaluated before preview or routing. It does not perform lookups, apply
defaults, or infer associations.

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
| 1 | Confirm identity | Resolve one exact business record for read, edit, or delete; confirm zero exact duplicates for create |
| 2 | Validate context | Confirm effective context and recognized fields |
| 3 | Validate dependencies | Resolve each supplied Job Subfamily association through Common Lookups |
| 4 | Validate mutation scope | Keep only explicitly modified child objects |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Read, edit, or delete | Blocking | find_manage_job_families | Identity is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_job_families | One or more exact matches already exist, or the uniqueness check is ambiguous | Supply a unique exact job-family identity | Input fix |
| MODIFIED_OBJECTS_ONLY | Create, edit, or delete | Blocking |  | XLSX or DAT contains JobSubFamilyAssociation when the user did not modify that child object | Remove its worksheet and Data Loader Map row | Source rebuild |
| CONTEXT | A date-effective or contextual value is requested | Blocking | find_manage_job_families | Required effective context is absent or invalid | Supply one supported effective context | Input fix |
| JOB_SUBFAMILY | A Job Subfamily association is supplied | Blocking | resolve_job_family_subfamily | Job Subfamily is unresolved, disabled, ineffective, or ambiguous | Resolve one exact effective stored code | Lookup fix |
| ASSOCIATION_LIMIT | Associations are supplied | Blocking | resolve_job_family_association_limit | The resulting count exceeds a configured numeric limit | Reduce the requested associations | Input fix |
| DELETE_MODE | Delete with multiple date-effective records | Blocking | find_manage_job_families | Effective-split versus zap intent is absent or ambiguous | Require the user to choose the destructive scope | Input fix |
| SINGLE_DE_RECORD_ZAP | Delete with exactly one date-effective record | Blocking | find_manage_job_families | The route is not zap | Route to zap; do not request a delete-mode choice | Route fix |
| DELETE_REFERENCES | Delete | Blocking | find_job_references_for_job_family | The Job Family has any Job reference, incomplete reference evidence, or an unsupported reference filter | Resolve complete zero-reference evidence before authoring | Lookup fix |
| ZAP_DELETE | Zap delete | Blocking | find_manage_job_families | The exact logical Job Family is unresolved, its native JobFamily.dat fails current live Data Loader validation, the artifact uses MERGE, contains child rows, or mixes DELETE and MERGE for that Job Family | Author one validated DELETE&#124;JobFamily row using its resolved supported business key and disclose complete logical-object purge | Input or payload fix |
| DATE_EFFECTIVE_SPLIT_DELETE | Effective-split delete | Blocking | read_job_family_delete_history | The selected row is first, nonfinal, nonfuture, lacks an adjacent predecessor, is unresolved or ambiguous, or the final artifact does not use `SET PURGE_FUTURE_CHANGES Y` plus one JobFamily `MERGE` from the predecessor start through the selected end | Rebuild the bounded `MERGE` from fresh finder evidence; never use `DELETE` for a split | Lookup or payload fix |
| DESIGN | A Job Subfamily association is used | Blocking |  | The association is inferred rather than explicitly supplied and exactly resolved | Supply or resolve one approved stored code | Input fix |

| JOB_FAMILY_NAMING | Create or edit | Warning |  | Job family name or code is not meaningful, or family/subfamily associations are not confirmed | Use identifying codes and valid associations | Input fix |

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
| JOB_FAMILY_NAMING | OFGLOBALHR-3059 | Create, or edit changes the Job Family name or code | Use a meaningful Job Family name and a simple code that identifies it without embedding business details. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| JOB_FAMILY_DUPLICATE_NAME | OFGLOBALHR-3059 | Create and find_manage_job_families reports exact name matches without a blocking key collision | Consider reusing the existing Job Family or choosing a distinct name. A duplicate name is a warning and may be retained. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Recheck when the final name or effective date changes. |
| JOB_FAMILY_ASSOCIATIONS | OFGLOBALHR-3059 | Create or edit changes Job or subfamily associations | Associate the family with the appropriate Jobs and valid Job Subfamilies. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when Jobs, subfamilies, or association limits change. |
| JOB_FAMILY_EFFECTIVE_DATE | OFGLOBALHR-3059 | Create, edit, inactivate, or end-date | Review the effective date against the intended configuration change. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the operation or effective date changes. |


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
| find_manage_job_families | Target, create-uniqueness, or effective-context evaluation | Exact identity, current values, effective dates, and cardinality | ora_reference_lookups.md |
| resolve_job_family_subfamily | A Job Subfamily association is supplied | One enabled exact stored code effective on the Job Family date | ora_reference_lookups.md |
| resolve_job_family_association_limit | Associations are supplied | Numeric maximum or not_configured | ora_reference_lookups.md |
| find_job_references_for_job_family | Delete | Complete zero-reference evidence | ora_reference_lookups.md |
| read_job_family_delete_history | Effective-split delete | Retained start, deleted end, and final-future eligibility | ora_reference_lookups.md |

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
| JF.DESIGN | decision | 5 | design_enforcement | passed->JF.BEST_PRACTICE;not_required->JF.BEST_PRACTICE;blocked->JF.ERROR | JF.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| JF.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->JF.BEST_PRACTICE_DECISION;not_applicable->JF.ROUTE | JF.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| JF.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->JF.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->JF.ROUTE;skip->JF.ROUTE;decision_missing->JF.BEST_PRACTICE_DECISION_REQUIRED;invalid->JF.ERROR | JF.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
