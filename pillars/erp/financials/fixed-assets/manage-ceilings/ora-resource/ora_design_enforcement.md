# Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create conflicts with an existing ceiling | Error | resolve_ceiling_identity | Existing definition or amounts differ | Show differences; request a new creation name or an explicit supported update | No automatic overwrite |
| Definition or amount key changes | Error | | Request changes name, set, type, currency, starting date or year of life in place | Keep existing identity and scope the supported mutable fields separately | No delete/recreate workaround |
| Amount or ending-date update | Error | | The current task has no declared contract for verifying asset/book and category-default use; identity exports cannot establish modification eligibility | Block this operation until a supported usage resolver and eligibility rules are authored. This includes filling a blank end date. Description-only updates and independent creation do not require this missing usage contract | No inferred eligibility or alternate lookup |
| Additional-information update or clear | Error | resolve_ceiling_dff | Applicable ownership, mapping or mutation behavior is unresolved | Resolve that field contract before preparing the affected change | Supported business correction only |
| Scope expansion or assignments | Error | | Candidate changes unrelated ceilings, amounts or asset/category assignments | Keep only requested changes and required parent context; route assignments separately | No implicit reassignment |
| Physical deletion | Error | | No verified FSM deletion mechanism | Report the unsupported execution route; do not infer delete from omitted rows or end dates | No |

Field validity and schedule consistency belong to Input Validation, defaults
to Defaulting Rules, and exact matching and package format to Reference Lookups.
Retain unrelated amount rows and omitted mutable values during updates.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_ceiling_identity | Existing-state decisions | Complete definition and amount comparison; no usage result is asserted | ora_reference_lookups.md |
| resolve_ceiling_dff | Additional-information changes | Verified field map and applicable mutation behavior | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CEIL.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->CEIL.PARENT_GATE;blocked->CEIL.HANDLE_DESIGN | CEIL.CHECK_DEPENDENCIES | stop | Apply Design Rules to the exact planned effect and all retained schedule rows. |
