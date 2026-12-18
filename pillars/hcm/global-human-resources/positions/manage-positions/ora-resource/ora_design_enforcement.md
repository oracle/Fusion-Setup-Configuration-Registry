# Manage Positions Design Enforcement

## Purpose

Defines the mandatory Position contract, identity, effective-reference,
source-scope, and loader-key design gates evaluated before preview or routing.
It does not perform lookups, apply defaults, or create missing setup.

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
| 1 | Confirm contract and identity | Confirm the current contract, then resolve one target or confirm create name and supplied code availability. |
| 2 | Read current content | Read requested sections and resolve an exact child target when required. |
| 3 | Validate context | Confirm YYYY/MM/DD effective context. |
| 4 | Resolve dependencies | Resolve Business Unit, Department, Job, Location, and every other supplied lookup or foreign reference exactly. |
| 5 | Validate captured mutation records | Before preview, match dependency evidence, effective dates, flexfield declarations and selectors, row intent, parent-child keys, field types, and row counts to the live Core session's captured records by section and mapped header name. Core generates DAT/ZIP only after approval. |
| 6 | Limit mutation scope | Keep only the base Position row and child objects explicitly modified by the user. |
| 7 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| CONTRACT | Every request | Blocking | inspect_positions_contract | The live positionsV2 describe contract is unavailable or its resolver mapping is unusable | Restore the live contract; never guess a childRef or mapping | Lookup fix |
| IDENTITY | Read, edit, or delete | Blocking | find_manage_positions | Identity is absent, unresolved, or ambiguous | Supply one exact PositionCode or PositionName | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_positions | Exact PositionName or supplied PositionCode already exists, or a required check is ambiguous | Supply a unique name and code when required | Input fix |
| POSITION_CODE | Create omits PositionCode | Blocking | inspect_positions_contract | Automatic code generation is not confirmed | Supply PositionCode | Input fix |
| BUSINESS_UNIT | Create or edit | Blocking | resolve_position_business_unit | The Business Unit is unresolved, inactive, or ambiguous | Supply one exact active Business Unit | Lookup fix |
| DEPARTMENT | Create or edit | Blocking | resolve_position_department | The Department is unresolved, inactive, ambiguous, or not effective on the requested date | Supply one exact effective Department | Lookup fix |
| JOB | Create or edit | Blocking | resolve_position_job | The Job is unresolved, inactive, ambiguous, or not effective on the requested date | Supply one exact effective Job | Lookup fix |
| LOCATION | Create or edit supplies a Location | Blocking | resolve_position_location | The Location is unresolved, inactive, ambiguous, or not effective on the requested date | Supply one exact effective Location | Lookup fix |
| SUPPORTED_CONTENT | Every request | Blocking | inspect_positions_contract | A section or field is not present in the current Position contract | Remove the unsupported content or use one exact current technical name or unique display label | Input fix |
| FIELD_VALUE | Create or edit supplies a lookup, foreign reference, context, or segment | Blocking | resolve_position_field_value | The value or any dependent key is unresolved, inactive, ineffective, unsupported, or ambiguous | Supply one exact supported value and complete business key | Lookup fix |
| CHILD_TARGET | Get requests one child row, or edit or delete targets a child | Blocking | read_position_section_rows | The complete child key is absent or resolves to zero or multiple current rows | Supply one complete current child business key | Input fix |
| CHILD_LINKAGE | A child mutation is included | Blocking | read_position_section_rows | The child row does not identify the same exact Position and effective context, or depends on an invented surrogate identifier | Use the current supported parent business key and effective context | Input fix |
| EDIT_KEYS | A Position or child row is edited | Blocking | read_position_section_rows | The parent Position key or any edited child key is blank, stale, ambiguous, or absent; a blank key would be interpreted as a new effective row | Re-read the current target and include its exact parent and child keys; use a blank key only for a new child row | Input or payload fix |
| ACTION_REASON_UPDATE | An effective-dated Position update is authored | Blocking |  | ActionReasonCode was copied from a create/correct payload, defaulted, or supplied without an explicit user request | Omit ActionReasonCode. Include it only when the user explicitly provides an update-appropriate reason. | Input or payload fix |
| CREATE_COPY_KEYS | A Position is created or copied | Blocking | inspect_positions_contract | Prepared content populates a new parent or child surrogate identifier, GUID, WHO column, or source-system key, or a foreign-reference ID lacks fresh exact-match evidence | Omit nonportable fields and resolve target-environment references again | Input or lookup fix |
| COPY_COMPLETENESS | A Position is copied with child objects | Blocking | read_position_section_rows | Final section row counts differ from the complete paginated source snapshot | Restore missing rows, remove invented rows, or repeat the source read | Input or lookup fix |
| CHILD_EFFECTIVE_RANGE | A create or copy contains a date-effective child row | Blocking |  | A child begins before the Position, ends after it, or ends before it begins | Rebase or correct the child effective range | Input fix |
| EVALUATION_DATE | A PositionEvaluation row is created or copied | Blocking |  | DateEvaluated is before Position.EffectiveStartDate or after Position.EffectiveEndDate | Rebase an earlier copied date to the target start or supply a valid date | Input fix |
| DELEGATE_POSITION_KEY | Any DelegatePosition field is populated | Blocking | resolve_delegate_position | DelegatePositionCode and its Business Unit fields do not resolve to the same one effective Position or do not match final dependency evidence | Use the exact delegate Position and its own Business Unit | Lookup fix |
| DELEGATE_POSITION_PAYLOAD_TYPE | Any DelegatePosition field is populated | Blocking | resolve_delegate_position | DelegatePositionBusinessUnitId is blank, nonnumeric, or contains the Business Unit display name, or the name and ID were not freshly resolved from the same delegate Position | Rebuild the row with the resolved numeric Business Unit ID and display name in their separate columns | Lookup or payload fix |
| FUNDING_POSITION_KEY | A PositionFundingRelationship row is supplied | Blocking | resolve_funding_position | FundingPositionCode and its Business Unit fields do not resolve to the same one effective Position or do not match final dependency evidence | Use the exact funding Position and its own Business Unit | Lookup fix |
| FUNDING_POSITION_PAYLOAD_TYPE | A PositionFundingRelationship row is supplied | Blocking | resolve_funding_position | FundingPositionBusinessUnitId is blank, nonnumeric, or contains the Business Unit display name, or the name and ID were not freshly resolved from the same funding Position | Rebuild the row with the resolved numeric Business Unit ID and display name in their separate columns | Lookup or payload fix |
| VALID_GRADE_KEY | A PositionGrade row is supplied | Blocking | resolve_valid_grade | GradeSetCode and GradeCode do not resolve together exactly once on the target date or do not match final dependency evidence | Supply one complete effective Grade business key | Lookup fix |
| FLEXFIELD_CONTEXT | A context-qualified segment is populated | Blocking | resolve_position_flexfield_context | The FLEX selector is blank or differs from the segment context, multiple contexts are populated in one row, the context or segment is absent from current describe, or EFF category is not POS_EIT/POS_LEG as applicable | Use one current context per row and its exact selector, segments, and EFF category | Input or lookup fix |
| FLEXFIELD_DECLARATION | A qualified DFF or EFF segment is populated in loader content | Blocking | resolve_position_flexfield_context | The matching `FLEX:FLEX_CODE` declaration is absent from the captured section headers (or supplied native DAT `METADATA` line), or its row value is blank or differs from the segment context | Correct the source header and row with the explicit resolved FLEX selector, then validate a fresh session | Payload fix |
| FINAL_EDIT_PAYLOAD_REVIEW | A Position edit is prepared | Blocking | read_position_section_rows | The live session's captured records were not compared with fresh evidence by section and mapped header name; an existing row lacks its fresh key; a new row carries an existing-row key; an ID/name pair has the wrong type, column, or resolver value; a qualified segment lacks its exact flex declaration or context; or an effective range would overlap | Resolve fresh row and dependency evidence and complete the captured-record review before preview. If source correction is needed, cancel and start a fresh session; Core alone generates DAT/ZIP in memory after approval | Input, lookup, or payload fix |
| FINAL_CREATE_COPY_REVIEW | A Position create or copy contains any child row | Blocking |  | Any applicable Position input, dependency, reference, defaulting, effective-date, flexfield, parent-child, duplicate, or copy-completeness rule is not passed for the unchanged final prepared content | Correct the content or evidence and restart the applicable rules before approval | Input or lookup fix |
| DELETE_TARGET | Delete | Blocking | read_position_section_rows | The Position or requested child is not resolved exactly once, required child or effective-split context is absent, or the request implies a REST write | Resolve one exact target and route deletion through core.data-loader | Input fix |
| DELETE_MODE | Delete targets the Position parent | Blocking |  | Zap versus effective-split intent is absent or ambiguous | Require the user to choose the destructive scope; never infer zap | Input fix |
| ZAP_DELETE | Zap delete | Blocking | find_manage_positions | The exact logical Position is unresolved, the artifact uses MERGE, contains child rows, or mixes DELETE and MERGE for that Position | Author one Position DELETE row using its resolved supported business key and disclose complete logical-object purge | Input or payload fix |
| DATE_EFFECTIVE_SPLIT_DELETE | Effective-split delete | Blocking | resolve_position_delete_history | The selected row is the first split, has no predecessor, is unresolved or ambiguous, or the final artifact does not use `SET PURGE_FUTURE_CHANGES Y` plus one Position MERGE whose start is the predecessor start and whose end is the selected row end | Rebuild the bounded MERGE from complete fresh Position history; never use DELETE for a split | Lookup or payload fix |
| MODIFIED_SECTIONS | Create, edit, or delete | Blocking |  | The mutation contains a child-object row when the user supplied no values for that child object | Keep the base Position row and only child-object rows explicitly modified by the user | Input fix |

| POSITION_CONFIGURATION | Create or edit | Warning |  | FTE, synchronization, or budgeting settings are requested without confirming their intended use and prerequisites | Confirm the intended setting and required position status before change | Input fix |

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
| POSITION_NAMING | OFGLOBALHR-2955 | Create, or edit changes the Position name or code | Use a clear, meaningful Position name and a simple code that identifies the Position without embedding business details. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| POSITION_PARENT | OFGLOBALHR-2955 | Create or edit changes Parent Position | Link the Position to the appropriate Parent Position to maintain the intended hierarchy. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the Position, Parent Position, or effective date changes. |
| POSITION_ORGANIZATION_REFERENCES | OFGLOBALHR-2955 | Create or edit changes Department, Job, Business Unit, or Location | Confirm the Position is associated with the intended Department, Job, Business Unit, and Location. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when any reference or effective date changes. |
| POSITION_VALID_GRADE_DEFAULTING | OFGLOBALHR-2955 | Create or edit has a selected Job, ORA_PER_MATCH_POS_GRADES_WITH_JOB_GRADES_ENABLED resolves to Y, and eligible Job valid grades are missing from current and explicitly supplied Position grades | Recommend adding only those missing Job valid grades to the Position. Show profile value and scope, selected Job, current and supplied Position grades, and the exact Grade names, GradeSetCode/GradeCode keys and effective ranges proposed for addition. | Value replacement | Apply, Keep as configured, or Skip | Apply adds only the displayed missing PositionGrade rows to the local request, preserves existing and supplied rows, and restarts from POS.INPUT. Never change the profile, Job, Entry Grade, or unrelated Position values. Re-evaluate when profile, Job, grade associations, supplied rows or effective context changes. |
| POSITION_FTE_SYNCHRONIZATION | OFGLOBALHR-2955 | Create or edit changes Calculate FTE or position synchronization | Confirm deliberately whether Calculate FTE and position synchronization should be enabled. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when FTE, synchronization, or synchronized attributes change. |
| POSITION_BUDGETING | OFGLOBALHR-2955 | Create or edit when remaining headcount, FTE, or budget balances must be calculated | Consider enabling position budgeting, using an Approved Hiring Status, and enabling the Budgeted Position flag. Confirm the required budgeting profile and design. If the user retains different values, explain the potential budget-eligibility impact and allow the request to continue. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when budgeting requirements, profile evidence, Hiring Status, or the Budgeted Position flag changes. |
| POSITION_LIFECYCLE | OFGLOBALHR-2955 | Inactivate or end-date and current evidence shows active worker assignments | Review the active-assignment impact before proceeding. | Impact warning | Revise request, Continue as configured, or Skip | Refresh assignment evidence if the effective date or target Position changes. |


### Job valid-grade defaulting applicability and action

Resolve evidence through `resolve_job_grade_defaulting_recommendation` before evaluating `POSITION_VALID_GRADE_DEFAULTING`. This is an FSCR recommendation, not a separate Fusion UI activity or automatic grade assignment. Evaluate create and edit requests even when an existing Position keeps its Job.

| Resolved evidence | Recommendation outcome |
|---|---|
| Profile value is N | Not applicable; do not show this recommendation. |
| Profile value is Y and the Job has no eligible valid grades | Not applicable; do not show this recommendation. |
| Profile value is Y and all eligible Job grades already exist in current or explicitly supplied PositionGrade rows | Not applicable; do not show this recommendation. |
| Profile value is Y and some eligible Job grades are missing | Show one recommendation proposing only the missing grades; never propose duplicate rows. |
| Profile, Job associations, Position associations, or Grade identity/effectivity evidence is missing, failed, ambiguous or incompletely paginated | Unverified; stop the dependent evaluation and disclose the missing evidence rather than suppressing the recommendation as if the lists were empty. |

Compare canonical GradeSetCode plus GradeCode keys on the Position effective date, resolving GradeId through the current contract when necessary. A Position's EntryGrade does not count as a validGrades association. For creates, compare against explicitly supplied PositionGrade rows; for edits, include all current effective associations as well. Preserve grades that are not associated with the selected Job. Bound each proposed row to the shared effective range of the Position, Job-grade association and Grade, and apply existing row-key and overlap checks.

Apply changes only the local proposed source: append the displayed missing PositionGrade rows and restart the task, resolving the profile and associations again before preview. On restart, already accepted planned rows count as supplied rows, so the same additions must not be suggested again. Keep as configured or Skip adds nothing and follows the normal workflow. A missing Job-grade association on the Position is advisory, not a blocking requirement to accept the recommendation. No grade is loaded until the separate Core Data Loader preview and approval completes.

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
| inspect_positions_contract | Every request | Describe-backed technical names, child references, and source-to-target mappings | ora_reference_lookups.md |
| find_manage_positions | Read, edit, delete, or create uniqueness check | Exact identity, duplicate-check result, effective range, and current values | ora_reference_lookups.md |
| read_position_section_rows | Get, or edit or delete requires current section values or child identity | Requested current section values and exact parent or child keys | ora_reference_lookups.md |
| resolve_position_delete_history | Effective-split delete | Complete ordered history, non-first eligibility, predecessor start, selected-row end, and verification evidence | ora_reference_lookups.md |
| resolve_position_business_unit | Create or edit | One exact active Business Unit identity | ora_reference_lookups.md |
| resolve_position_department | Create or edit | One exact Department effective on the requested date | ora_reference_lookups.md |
| resolve_position_job | Create or edit | One exact Job effective on the requested date | ora_reference_lookups.md |
| resolve_position_location | Create or edit when Location is supplied | One exact Location effective on the requested date | ora_reference_lookups.md |
| resolve_delegate_position | Create or edit supplies any DelegatePosition field | One exact effective delegate Position and its own Business Unit | ora_reference_lookups.md |
| resolve_funding_position | A funding relationship is created or copied | One exact effective funding Position and its own Business Unit | ora_reference_lookups.md |
| resolve_valid_grade | A valid-grade row is created or copied | One exact GradeSetCode and GradeCode effective on the target date | ora_reference_lookups.md |
| resolve_job_grade_defaulting_recommendation | Create or edit has a selected Job | Profile value and scope; complete eligible Job and current/planned Position grade sets; missing canonical keys and proposed effective ranges | ora_reference_lookups.md |
| resolve_position_flexfield_context | A context-qualified segment is populated | One current context, exact selector, segment contract, and EFF category when applicable | ora_reference_lookups.md |
| resolve_position_field_value | Create or edit supplies another lookup, foreign reference, context, or segment | Exact current contract-declared target value or complete supported business key | ora_reference_lookups.md |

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
| POS.DESIGN | decision | 12 | design_enforcement | passed->POS.BEST_PRACTICE;not_required->POS.BEST_PRACTICE;blocked->POS.ERROR | POS.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| POS.BEST_PRACTICE | decision | 13 | design_enforcement | decision_required->POS.BEST_PRACTICE_DECISION;not_applicable->POS.ROUTE | POS.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| POS.BEST_PRACTICE_DECISION | decision | 14 | design_enforcement | change_selected->POS.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->POS.ROUTE;skip->POS.ROUTE;decision_missing->POS.BEST_PRACTICE_DECISION_REQUIRED;invalid->POS.ERROR | POS.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
