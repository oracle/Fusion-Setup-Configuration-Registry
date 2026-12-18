# Manage Job Design Enforcement

## Purpose

Defines the mandatory Job, reference-data-set, Job Family, and Job Subfamily
design gates evaluated before preview or routing. It does not perform lookups,
apply defaults, or infer related setup.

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
| 3 | Validate dependencies | Resolve supplied Job Family, Job Subfamily, and reference-data-set values through their declared resolvers |
| 4 | Validate mutation scope | Keep only explicitly modified child or EFF objects |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Read, edit, inactivate, or delete-effective-split | Blocking | find_manage_job | Identity is absent, unresolved, or ambiguous | Supply one exact business identifier | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_job | One or more exact matches already exist, or the uniqueness check is ambiguous | Supply a unique exact job identity | Input fix |
| DATE_EFFECTIVE_HISTORY | A create supplies multiple effective rows | Blocking |  | Rows do not form one valid Job history under the same JobCode and SetCode | Author the earliest row as create and later rows as updates in one logical object | Source rebuild |
| DATE_EFFECTIVE_SPLIT_DELETE | delete-effective-split is requested | Blocking | resolve_job_delete_history | Source uses HDL `DELETE`, omits `SET PURGE_FUTURE_CHANGES Y`, would remove the logical first split, or does not exactly bound future splits to remove | Use a Job `MERGE` row with the confirmed retained EffectiveStartDate and inclusive EffectiveEndDate; omit child rows and non-key attributes | Source rebuild |
| EFF_SHAPE | A Job EFF row is supplied | Blocking |  | Its category, context discriminator, or configured multirow unique key is incomplete or inconsistent | Correct the EFF row through input validation | Input fix |
| JOB_EFF_CHILD_CREATE_SHAPE | A new Job includes JobLegislative or JobExtraInfo | Blocking | read_job_eff_context | The child omits a parent link, context identity, effective boundary, multirow key, or fixed/default value required by the current child contract | Resolve the current child contract, apply only its confirmed values, and rebuild the source | Source rebuild |
| MODIFIED_OBJECTS_ONLY | Create, edit, or delete | Blocking |  | XLSX or DAT contains a child or EFF object that the user did not modify | Remove its worksheet and Data Loader Map row; retain only modified objects | Source rebuild |
| JOB_FAMILY_CONTEXT | A Job Family is supplied for create or edit | Blocking | resolve_job_family_for_job | The Job Family is unresolved, ineffective, ambiguous, or cannot be confirmed in the selected reference-data-set context | Resolve one effective Job Family and carry its code and confirmed set context into the base Job row | Lookup fix |
| CONTEXT | A date-effective or contextual value is requested | Blocking | find_manage_job | Required effective context is absent or invalid | Supply one supported effective context | Input fix |
| JOB_SUBFAMILY | A Job Subfamily is supplied | Blocking | resolve_job_subfamily_for_job | Job Subfamily is unresolved, ineffective, or ambiguous for the resolved Job Family | Resolve one exact effective Job Subfamily | Lookup fix |
| REFERENCE_DATA_SET | Reference-data scope is required | Blocking | resolve_job_reference_data_set | Set value is unresolved, unsupported, or ambiguous | Resolve one exact allowed set value | Lookup fix |
| DESIGN | A Job Family, Job Subfamily, or set is used | Blocking |  | The value is inferred from display text rather than exactly resolved | Supply or resolve one approved business value | Input fix |

| NAMING | Create or edit | Warning |  | Job name or code is not meaningful, or the code contains business logic | Use a meaningful name and an identifying code | Input fix |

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
| JOB_NAMING | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Create, or edit changes the Job name or code | Use a clear, globally reusable Job name and a simple code that identifies the Job without embedding business details. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| JOB_DUPLICATE_NAME | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Create and find_manage_job reports exact name matches without a blocking key collision | Consider reusing the existing Job or choosing a distinct name. A duplicate name is a warning and may be retained. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Recheck when the final name, set, or effective date changes. |
| JOB_FAMILY_ASSOCIATION | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Create or edit changes Job Family or subfamily | Associate the Job with the appropriate Job Family and a valid Job Subfamily where used. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the Job Family, subfamily, or Job changes. |
| JOB_GRADE_ASSOCIATION | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Create or edit changes grade-related configuration | Confirm the Job has the intended valid Grade configuration. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the Job, Grade, or effective date changes. |
| JOB_EFFECTIVE_DATE | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Create, edit, inactivate, or end-date | Review the effective date against the intended workforce change. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the operation or effective date changes. |
| JOB_LIFECYCLE | OFGLOBALHR-2949, PM-GHR-BEST-PRACTICES | Inactivate or end-date and current evidence shows active workers or positions associated with the Job | Review the active worker and position impact before proceeding. | Impact warning | Revise request, Continue as configured, or Skip | Refresh association evidence if the effective date or target Job changes. |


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
| find_manage_job | Target, create-uniqueness, or effective-context evaluation | Exact identity, current values, effective context, and cardinality | ora_reference_lookups.md |
| resolve_job_delete_history | delete-effective-split | Confirmed retained start, inclusive deletion end, and preserved predecessor values | ora_reference_lookups.md |
| resolve_job_reference_data_set | Reference-data scope is required | One exact allowed stored set value | ora_reference_lookups.md |
| resolve_job_family_for_job | A Job Family is supplied | One effective Job Family in the selected set context | ora_reference_lookups.md |
| resolve_job_subfamily_for_job | A Job Subfamily is supplied | One effective Job Subfamily compatible with the resolved Job Family | ora_reference_lookups.md |
| read_job_eff_context | A new Job includes JobLegislative or JobExtraInfo | Current child linkage, identity, effective-boundary, multirow-key, and fixed/default contract | ora_reference_lookups.md |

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
| JOB.DESIGN | decision | 6 | design_enforcement | passed->JOB.BEST_PRACTICE;not_required->JOB.BEST_PRACTICE;blocked->JOB.ERROR | JOB.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| JOB.BEST_PRACTICE | decision | 7 | design_enforcement | decision_required->JOB.BEST_PRACTICE_DECISION;not_applicable->JOB.ROUTE | JOB.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| JOB.BEST_PRACTICE_DECISION | decision | 8 | design_enforcement | change_selected->JOB.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->JOB.ROUTE;skip->JOB.ROUTE;decision_missing->JOB.BEST_PRACTICE_DECISION_REQUIRED;invalid->JOB.ERROR | JOB.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
