# Manage Bonus Rules: Dependency Readiness

## Dependency Rules

Run these checks in the listed order. This file checks their results; the
referenced owner defines each rule. It does not create prerequisite setup.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| BONUS.CONTRACT | Import contract | Yes | Create/package validation | Verify | Reference Lookups: Import Contract | resolve_bonus_fsm_contract | Confirm the creation fields and package | Verify the current creation package | Validated contract result |
| BONUS.SET | Reference data set | Yes | Create/compare | Lookup | Reference Lookups: Reference Data Set | validate_reference_data_set_name | Resolve the business selection | Verify the selected name | Verified set result |
| BONUS.IDENTITY | Existing rule and rates | Yes | Create/compare/validate | Lookup | Reference Lookups: Existing Rule Retrieval | resolve_bonus_rule_identity | Determine absence or an existing match | Review the comparison result | Existing, absent or conflicting result |
| BONUS.PERIOD | Period references | Conditional | Period rules | Lookup | Reference Lookups: Period References | resolve_bonus_period_references | Verify applicable feature and calendar | Supply the calendar and period names | Verified period references |
| BONUS.DFF | Additional information | Yes | Create/package validation; comparison when supplied | Lookup | Reference Lookups: Additional Information | resolve_bonus_dff_segments | Satisfy configured requirements | Use Input Conversation for missing business values | Validated segment result for the rule and every rate row |

## Package Source Readiness

Evaluate these checks before Design Enforcement. This stage selects the
package source; it does not require completed design checks or a prepared ZIP.
Final Import Readiness below runs after design enforcement and package review.

| Prerequisite | Required condition | Blocks Progress When |
|---|---|---|
| Inputs | Input Validation has passed | Missing or invalid applicable input |
| References | All applicable dependency results above are verified | Missing, ambiguous or incomplete evidence |
| Proposed values | Defaulting Rules have been applied to the selected operation | A required value remains unresolved after defaulting |
| Package source | Reference Lookups confirms the current same-task, same-target template and import mappings | Source identity, schema or applicable mapping is unresolved |

Return the failed dependency and its next action. Missing means a complete
lookup found no required reference; ambiguous means several eligible matches;
unverified means the check could not finish. Do not treat these as equivalent.

## Final Import Readiness

After Design Enforcement passes, the parent follows its Design Preview and
package-creation approval gates, prepares the ZIP, and completes final artifact
review. Apply these checks at BONUS.CHECK_FINAL_READINESS before validation handoff.

| Prerequisite | Required condition | Blocks Progress When |
|---|---|---|
| Business scope | Design Enforcement has passed for the requested change | An unapproved change is included or design validation is incomplete |
| Package | Reference Lookups confirms the final package checks against the selected source contract | Shape, identity or integrity checks fail |
| Validation handoff | Required checks and immutable-artifact evidence are complete for the exact target and scope | Validation evidence is missing, stale or mismatched |

Submission approval remains owned by Data Loader after task validation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->BONUS.CLASSIFY_CHANGE;blocked->BONUS.HANDLE_ISSUES | BONUS.RESOLVE_REFERENCES | stop | Evaluate applicable dependency rules without creating prerequisite master data. |
| BONUS.SELECT_PACKAGE_SOURCE | decision | 45 | resolve_dependency | ready->BONUS.ENFORCE_DESIGN;blocked->BONUS.HANDLE_ISSUES | BONUS.APPLY_DEFAULTS | stop | Apply Package Source Readiness for new-rule creation using current reference evidence. Select the source before design enforcement; do not require a completed design check or immutable ZIP at this stage. |
| BONUS.CHECK_FINAL_READINESS | decision | 55 | resolve_dependency | ready->BONUS.IMPORT_GATE;blocked->BONUS.HANDLE_ISSUES | BONUS.ENFORCE_DESIGN | stop | Apply Final Import Readiness after parent-owned package preparation and review. Require the exact immutable artifact, target and scope before handoff; submission approval remains with Data Loader. |
