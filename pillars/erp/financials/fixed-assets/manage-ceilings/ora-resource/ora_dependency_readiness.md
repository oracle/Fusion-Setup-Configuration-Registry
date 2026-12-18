# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Business input | Reuse supplied input and apply Input Validation and permitted proposals. |
| 2 | Task package and references | Confirm the current import contract and applicable set, identity, currency, type and additional-information results. |
| 3 | Package source readiness | Evaluate the dependency results below; return missing input or a precise technical blocker. |
| 4 | Design review and handoff | Pass Design Enforcement, then continue through the parent's existing package and submission gates. |

## Dependency Rules

Evaluate the following results in order. The referenced owner defines each
check. This task does not create missing prerequisite setup.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CEIL.PACKAGE | Import contract | Yes | Package validation | Verify | Reference Lookups: Import Contract | resolve_ceiling_fsm_contract | Confirm current files and mappings | Verify the current task package | Verified package result |
| CEIL.SET | Reference data set | Yes | Identity | Lookup | Reference Lookups | resolve_ceiling_set | Resolve the business selection | Verify the selected set | Verified set result |
| CEIL.IDENTITY | Existing ceiling and amounts | Yes | Create/compare/update | Lookup | Reference Lookups | resolve_ceiling_identity | Determine absence, match or differences | Review the comparison result | Current-state comparison |
| CEIL.CURRENCY | Monetary currency | Yes | Create | Lookup | Reference Lookups | resolve_ceiling_currency | Verify currency eligibility | Supply the intended currency | Verified currency result |
| CEIL.TYPE | Ceiling type | Yes | Create | Lookup | Reference Lookups | resolve_ceiling_type | Resolve the package value | Select Cost or Expense | Verified type result |
| CEIL.DFF | Additional information | Conditional | Applicable create/update fields | Lookup | Reference Lookups: Additional Information | resolve_ceiling_dff | Satisfy configured requirements; verified NO_CONFIGURED_DFF resolves readiness even with supplied values | Omit unconfigured fields and supplied values from user-facing output; retain unapplied input only in internal evidence for an empty scope; use Input Conversation for missing configured required values | Validated field map and values, or NO_CONFIGURED_DFF with unapplied input |
| CEIL.USAGE | Amount-update eligibility | Conditional | Amount or ending-date update | Blocked | Design Enforcement: amount or ending-date update restriction | | No supported usage verification contract is declared | Resolve the usage-contract gap before preparing this operation | No eligibility result asserted |

## Package Source Readiness

| Prerequisite | Required condition | Blocks Progress When |
|---|---|---|
| Inputs | Input Validation passed | Applicable input is missing or invalid |
| References | Applicable dependency results are verified | Evidence is missing, ambiguous or incomplete |
| Proposed values | Defaulting Rules applied to the selected operation | Required values remain unresolved |
| Package source | Same-task, same-target template and applicable mappings are verified | Source identity, schema or mapping is unresolved |

Return the failed dependency and one next action. Missing means a complete
lookup found no required match; ambiguous means several matches; unverified
means the check could not finish. Keep these results distinct. An exact match
for the complete requested effect returns no change and requires no import.

## Parent Workflow Continuation

After task checks pass, follow the parent's Shared Fixed Assets Preview and
Approval Gates and CSV Encoding Fidelity. Supply the verified definition,
amount schedule, proposed changes and additional information. Run Book/Data
Loader owns package preparation, final review and submission approval.

The parent retains accepted submission context, owns status and ProcessLog
review, and verifies the approved effect using fresh export evidence. This task
must not report completion from accepted initiation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | ready->CEIL.ENFORCE_DESIGN;blocked->CEIL.HANDLE_DEPENDENCIES;no_change->CEIL.NO_CHANGE | CEIL.APPLY_DEFAULTS | stop | Evaluate applicable Dependency Rules with verified reference/default evidence; preserve unaffected rows and values. |
