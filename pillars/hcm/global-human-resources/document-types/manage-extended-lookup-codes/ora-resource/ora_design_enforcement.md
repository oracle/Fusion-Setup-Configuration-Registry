# Manage Extended Lookup Codes Design Enforcement

## Purpose

Defines the mandatory Extended Lookup Code design gates evaluated before
preview or routing. It does not perform lookups, apply defaults, or create a
missing parent lookup.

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
| 1 | Confirm business key | Resolve the complete scoped key or create-availability evidence |
| 2 | Confirm parent scope | Resolve one enabled current parent and its exact legislation scope |
| 3 | Validate source | Keep only the selected current XLSX rows and the supported source-key mode; remove unused template columns |
| 4 | Confirm mutation control | Require the declared Data Loader route and approved immutable preview |
| 5 | Decide readiness | Continue only when no applicable blocking rule remains |

## Design Rules

| Rule ID | Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|---|
| IDENTITY | Create, edit, delete, or duplicate check | Blocking | find_extended_lookup_codes | The business key is incomplete, its scope is implicit, or the result is ambiguous | Correct the complete scoped key and resolve all required pages | Lookup fix |
| INTERNAL_ID | Every operation | Blocking | find_extended_lookup_codes | A caller-supplied or saved ExtendedLookupCodeId is treated as authority | Discard it and resolve the business key fresh; retain a fresh ID only within the current edit, delete, or translation DAT | Lookup fix |
| PARENT | Create, edit, or delete | Blocking | resolve_extended_lookup_parent_scope | The parent lookup is missing, disabled, ambiguous, or scope-incompatible | Resolve one enabled current parent tuple; never create it implicitly | Lookup fix |
| SOURCE | Create, edit, or delete | Blocking |  | XLSX source is stale, incomplete, unsafe, or contains unrelated changes | Rebuild the smallest selected-row source and revalidate it | Source rebuild |
| SOURCE_KEY_MODE | Base create | Blocking |  | SourceSystemOwner or SourceSystemId is absent or blank, only one is present, or a caller-supplied pair lacks validated provenance | Add the deterministic FDOS pair or preserve a complete validated caller pair; never submit a keyless MERGE | Source rebuild |
| XLSX_CONTRACT | Create, edit, or delete | Blocking |  | The editable source is not an XLSX generated from current Core Data Loader metadata, or a hand-authored DAT is proposed as the approval source | Regenerate the XLSX through Core Data Loader and review it before internal DAT conversion | Source rebuild |
| DAT_CONTRACT | Create, edit, or delete | Blocking |  | The internally generated header is not the live `ExtendedLookupCode` or `ExtendedLookupCodeTranslation` DAT contract, it includes `RestAction`, or its ZIP member is not named after the exact top-level discriminator | Regenerate internally through Core Data Loader from the frozen XLSX, use the native DAT record verb, and emit `ExtendedLookupCode.dat` or `ExtendedLookupCodeTranslation.dat` as applicable | Source rebuild |
| DAT_VERB | Create, edit, or delete | Blocking |  | Internal conversion does not use `MERGE` for create or edit, or `DELETE` for delete | Rebuild through Core Data Loader before preview | Source rebuild |
| MINIMAL_SOURCE | Create, edit, or delete | Blocking |  | The source retains unused GUID, source-reference, or DFF columns, or omits a requested DFF value | Build the smallest current-template source with only requested values and required keys | Source rebuild |
| MUTATION_ROUTE | Create, edit, or delete | Blocking |  | REST, FSM, CSV, or another mutation route is proposed | Use only Core Data Loader with business object ExtendedLookupCode | No |
| APPROVAL | Create, edit, or delete | Blocking |  | Preview or approval is missing, stale, or not bound to both the frozen XLSX and generated ZIP fingerprints | Regenerate and approve the exact immutable preview | Re-preview |
| VERIFY | After load | Blocking | find_extended_lookup_codes | Reconciliation does not prove the requested state | Report failed or unknown; do not replay automatically | No |


| LOOKUP_NAMING | Create or edit | Warning |  | Name is unclear, inconsistent, or duplicated | Use concise, business-recognizable, consistently capitalized names | Input fix |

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
| EXTENDED_LOOKUP_NAMING | OFGLOBALHR-3053 | Create, or edit changes the display name | Use business terminology users recognize, keep the name concise at about two to four words, and use consistent Title Case. | Value replacement | Apply, Keep as configured, or Skip | Apply uses only the exact proposed display name shown and reruns the scoped lookup check. |
| EXTENDED_LOOKUP_DUPLICATE_NAME | OFGLOBALHR-3053 | Create and find_extended_lookup_codes reports an exact display-name match without a blocking scoped-key collision | Consider reusing the existing code or choosing a distinct display name. The duplicate-name recommendation is nonblocking. | Existing-record reuse | Reuse existing, Continue with requested configuration, or Skip | Recheck when the final name, parent lookup, or legislation scope changes. |
| EXTENDED_LOOKUP_LEGISLATIVE_SCOPE | PM-GHR-BEST-PRACTICES | Create or edit supplies or changes legislation applicability | Confirm whether the code is global or legislation-specific and that the selected legislation matches the intended business use. | Review confirmation | Confirm reviewed, Revise request, or Skip | Re-evaluate when the parent lookup, legislation applicability, or intended business use changes. |
| EXTENDED_LOOKUP_PRODUCTION_READINESS | PM-GHR-BEST-PRACTICES | The Extended Lookup Code configuration is being prepared for migration to production | Review the final name, code, parent lookup, enabled and effective state, legislation applicability, and duplicate evidence before migration. | Review confirmation | Confirm reviewed, Revise request, or Skip | Refresh the review when any configuration value, duplicate evidence, or target migration scope changes. |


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
| find_extended_lookup_codes | Identity, current-run ID, uniqueness, or reconciliation evaluation | Complete business key, exact scope, current values, and match cardinality | ora_reference_lookups.md |
| resolve_extended_lookup_parent_scope | Create, edit, or delete | One enabled current parent tuple and exact LegislationCode | ora_reference_lookups.md |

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
| XLOOK.ENFORCE | decision | 5 | design_enforcement | passed->XLOOK.BEST_PRACTICE;not_required->XLOOK.BEST_PRACTICE;blocked->XLOOK.ERROR | XLOOK.DEFAULTS | stop | After validation, dependencies, lookups, and defaulting are complete |
| XLOOK.BEST_PRACTICE | decision | 6 | design_enforcement | decision_required->XLOOK.BEST_PRACTICE_DECISION;not_applicable->XLOOK.ROUTE | XLOOK.ENFORCE | stop | Present applicable pre-existing Warning rows as nonblocking guidance, then evaluate the Best-practice Recommendations rows in table order after blocking design checks pass; render one evidence card per applicable recommendation and require one decision per Recommendation ID |
| XLOOK.BEST_PRACTICE_DECISION | decision | 7 | design_enforcement | change_selected->XLOOK.BEST_PRACTICE_RESTART_REQUIRED;preserve_selected->XLOOK.ROUTE;skip->XLOOK.ROUTE;decision_missing->XLOOK.BEST_PRACTICE_DECISION_REQUIRED;invalid->XLOOK.ERROR | XLOOK.BEST_PRACTICE | stop | Validate a complete decision set using the Recommendation Decision Contract, persist each decision, and map every user-facing choice to one declared internal outcome |
