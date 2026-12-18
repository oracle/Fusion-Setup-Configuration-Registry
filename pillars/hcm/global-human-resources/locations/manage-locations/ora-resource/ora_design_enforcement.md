# Manage Locations Design Enforcement

## Purpose

Defines the mandatory Location identity, set, address, source-scope, and
loader-key design gates evaluated before preview or routing. It does not
perform lookups, apply defaults, or create missing setup.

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
| 1 | Confirm identity | Resolve one exact target or confirm zero exact LocationCode matches for create |
| 2 | Validate context | Confirm YYYY/MM/DD effective context and one exact reference-data set |
| 3 | Validate MAIN address | Require the resolved country's mandatory MAIN-address fields on the base Location row |
| 4 | Limit mutation scope | Keep the base row and only child or EFF rows the user modified |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Read, edit, or delete | Blocking | find_manage_locations | Identity is absent, unresolved, or ambiguous | Supply one exact LocationCode or LocationName | Input fix |
| CREATE_UNIQUENESS | Create | Blocking | find_manage_locations | Exact LocationCode already exists or is ambiguous | Supply one unique LocationCode; a duplicate LocationName is permitted | Input fix |
| SET_CONTEXT | Create or edit | Blocking | resolve_location_reference_set | SetCode or SetId is unresolved or ambiguous | Supply one exact reference-data set | Lookup fix |
| MAIN_ADDRESS | Create or MAIN-address edit | Blocking | resolve_location_address_contract | Country or its SUPP_TAX_AND_RPTNG_ADDR layout is unresolved; a mandatory labelled value is missing; or a layout attribute does not map to one loader field | Supply the missing labelled values or correct the country-specific mapping | Input or lookup fix |
| MAIN_ADDRESS_EDIT | MAIN address edit | Blocking | resolve_location_address_contract | The requested delta combined with the fresh MAIN address fails the resulting country/style layout | Correct the delta; author only the requested changes | Input fix |
| UPDATE_ACTION_REASON | Date-effective edit includes `ActionReasonCode` | Blocking | resolve_location_action_reason | The value lacks explicit user provenance, was copied or defaulted from a prior/create row, is expired for the requested date, or is invalid for the update operation | Omit the optional field, or resolve the exact user-supplied update reason independently | Lookup or input fix |
| ZAP_PROHIBITED | ZAP or physical-delete request | Blocking |  | The requested operation would physically remove the logical Location or uses ZAP | Return `UNSUPPORTED`; do not perform target/history resolution, build a Data Loader source, preview, approve, or invoke Core Data Loader | No |
| DATE_EFFECTIVE_DELETE | Delete | Blocking | resolve_location_delete_history | The selected history row is first, unresolved, ambiguous, has no predecessor, or the derived retained start/deletion end does not exactly match complete fresh history | Resolve one non-first row and derive the range from its immediately preceding row and selected end | Lookup or input fix |
| DATE_EFFECTIVE_DELETE_SOURCE | Delete | Blocking |  | The source contains root DELETE/ZAP, mixed MERGE and DELETE, any child row, ActionReasonCode, an absent or repeated `SET PURGE_FUTURE_CHANGES Y` directive, a non-Location MERGE, an unsupported key, a root identity other than the fresh `LocationId` + `SetCode` + `LocationCode` tuple, or a range other than predecessor start through selected end | Rebuild a one-root-row Location MERGE from the live workbook with the complete root identity and derived history range | Source rebuild |
| EDIT_SURROGATE_KEYS | Edit or delete of any Location object | Blocking | find_manage_locations | Any edited base, ExtraInfo, or Legislative row lacks its live `LocationId`, `LocationExtraInfoId`, or `LocationLegId`; or a MAIN edit is represented as a LocationOtherAddress row | Resolve every edited row's live surrogate ID; keep MAIN address changes on the root row | Lookup fix |
| TIMEZONE_LOADER_VALUE | TimezoneName is included on the base Location row | Blocking | resolve_location_address_contract | TimezoneName is not the exact `Name` of one enabled time-zone LOV item matched by the selected TimezoneCode | Resolve the enabled LOV record and write its `Name`; do not use a code or display variant | Lookup fix |
| SHIP_TO_REFERENCE_CONTRACT | ShipToSiteFlag or a ship-to reference is included | Blocking | find_manage_locations | `Y` includes any ship-to reference; or `N` lacks either a resolved ID or a complete code-and-set pair; or both alternatives are populated | Omit all references for `Y`; for `N`, provide exactly one valid reference alternative | Input or lookup fix |
| LIVE_SCHEMA_COVERAGE | Create, edit, or delete | Blocking |  | An included Location section or supplied attribute is not reconciled to the current live Data Loader template and its value contract | Resolve or remove the unsupported value, regenerate the source from current metadata, and restart review | Source rebuild |
| LIVE_VALUE_CONSTRAINTS | Create, edit, or delete | Blocking |  | Any supplied value violates the current live data type, maximum length, precision/scale, allowed value/domain, or reference contract; this includes any dynamically resolved EFF segment | Correct or resolve the value from current live metadata; never hardcode an EFF segment contract; regenerate and restart review | Input or lookup fix |
| EFF_CONTEXT_COVERAGE | A LocationExtraInfo or LocationLegislative row is included | Blocking | read_location_eff_context | Its category, context, unique-key segments, or supplied segments do not match current live metadata; or its FLEX value does not exactly equal its `LeiInformationCategory` or `LleInformationCategory` | Resolve the exact context and rebuild only that included EFF row | Input or lookup fix |
| DAT_LINE_LIMIT | A DAT artifact is generated or supplied | Blocking |  | Any emitted line, including a `METADATA` line, exceeds 4000 characters | Remove only columns blank in every data row, regenerate, and revalidate before preview | Source rebuild |
| COPY_SOURCE | Create is based on an existing Location | Blocking |  | ShipToLocationId, ShipToLocationCode, or a site flag is copied without explicit user input | Use the source only as value evidence and omit unrequested fields | Input fix |
| MODIFIED_SECTIONS | Create, edit, or delete | Blocking |  | The mutation includes child or EFF rows the user did not modify, uses an unkeyed additional-address row, or uses LocationOtherAddress for MAIN | Keep the base Location row and only explicitly modified EFF rows or keyed non-MAIN additional-address rows | Input fix |


| NAMING_ADDRESS_LIFECYCLE | Create, edit, or inactivate | Warning |  | Name or code is not meaningful, address data is incomplete, or active dependencies remain before end-dating | Use meaningful identifiers, complete the address, and resolve dependencies | Input fix |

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
| LOCATION_NAMING | OFGLOBALHR-2951 | Create, or edit changes the Location name or code | Use a clear, meaningful Location name and a simple code that identifies the Location without embedding business details. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact proposed values shown and reruns identity checks. |
| LOCATION_DUPLICATE_NAME | OFGLOBALHR-2951 | Create and find_manage_locations reports exact name matches without a blocking key collision | Consider reusing the existing Location or choosing a distinct name. A duplicate name is a warning and may be retained. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Recheck when the final name, set, or effective date changes. |
| LOCATION_ADDRESS | OFGLOBALHR-2951 | Create or edit supplies incomplete, unclear, or changed address information | Keep Location address information complete and accurate. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only exact address values shown and reruns address validation. |
| LOCATION_EFFECTIVE_DATE | OFGLOBALHR-2951 | Create, edit, inactivate, or end-date | Review the effective date against the intended location lifecycle. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the operation or effective date changes. |
| LOCATION_LIFECYCLE | OFGLOBALHR-2951 | Inactivate or end-date and current evidence shows active workers, positions, or departments associated with the Location | Review the active worker, position, and department impact before proceeding. | Impact warning | Revise request, Continue as configured, or Skip | Refresh association evidence if the effective date or target Location changes. |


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
| find_manage_locations | Read, edit, delete, or create uniqueness check | Exact identity, duplicate-check result, effective range, and current values | ora_reference_lookups.md |
| resolve_location_reference_set | Create or edit | One exact SetCode or SetId | ora_reference_lookups.md |
| resolve_location_address_contract | Create, MAIN-address edit, or complete address read | Country layout and loader mapping for mutation; current MAIN address for read | ora_reference_lookups.md |
| resolve_location_action_reason | Date-effective edit includes `ActionReasonCode` | Exact user-supplied operation reason and effective date | ora_reference_lookups.md |
| resolve_location_delete_history | Date-effective delete | Fresh LocationId, selected EffectiveStartDate, and complete history | ora_reference_lookups.md |
| read_location_eff_context | A LocationExtraInfo or LocationLegislative row is included | Exact category, context, unique keys, and supplied segments | ora_reference_lookups.md |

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
| LOC.DESIGN | decision | 7 | design_enforcement | passed->LOC.BEST_PRACTICE;not_required->LOC.BEST_PRACTICE;blocked->LOC.ERROR | LOC.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| LOC.BEST_PRACTICE | decision | 8 | design_enforcement | decision_required->LOC.BEST_PRACTICE_DECISION;not_applicable->LOC.ROUTE | LOC.DESIGN | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| LOC.BEST_PRACTICE_DECISION | decision | 9 | design_enforcement | change_selected->LOC.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->LOC.ROUTE;skip->LOC.ROUTE;decision_missing->LOC.BEST_PRACTICE_DECISION_REQUIRED;invalid->LOC.ERROR | LOC.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
