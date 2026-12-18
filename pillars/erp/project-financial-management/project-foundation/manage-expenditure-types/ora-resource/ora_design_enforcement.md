# Expenditure Type Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Establish identity and references | Require current native-confirmed name absence and resolved target references |
| 2 | Enforce business invariants before assembly | Preserve each new type and its requested class, set and tax children; enforce currency/rate consistency and parent/child date containment |
| 3 | Assemble and check native artifact | After the preceding business checks pass, use the task-local helper, then check metadata/headers, UOM meaning/indicator, parent-name keys and absence of unrequested records. Do not mark ETYPE.DESIGN pass until both phases pass |
| 4 | Hand off through the owning framework | Validate exact package/target/action, obtain loader approval, submit once and independently verify |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every create | Error | inspect_expenditure_type_native_evidence | Authoritative target/name absence or native package/schema coverage is missing, incomplete, stale or inconsistent | Obtain current native evidence; a template or zero visible LOV rows alone is insufficient | Refresh read evidence only; no implicit update |
| Visible name check | Error | find_expenditure_type_header | A matching existing identity or conflicting distinct IDs are present | Reconcile the existing record or ask for a new name before building a new preview | No automatic rename/upsert |
| Every create | Error | resolve_expenditure_type_references | Selected category/revenue/UOM/class/set is unresolved or its required eligibility evidence fails | Select a valid current reference or complete its owning setup task | No inferred code or prerequisite write |
| Resolved UOM=DOLLARS | Error | | CostRateFlag is Y | Explain the currency rule and require N in the corrected preview; no silent override | User correction before new preview |
| Parent or class dates supplied/defaulted | Error | | Parent start exceeds end; class start exceeds class end or predates parent start; finite parent end is exceeded or a child end remains unbounded | Correct dates so the selected class is contained by the new type | Explicit input correction only |
| Every create | Error | | Missing parent/class/set, duplicated children, held fields/operations, existing-row changes, nonmatching child-parent names or unrelated rows are present | Preserve each requested parent and distinct child row | Do not silently discard supplied fields or records |
| Every update | Error | inspect_expenditure_type_update_evidence | The native record or child identity is missing or ambiguous, old tax code differs, a supplied field is held, or the resulting dates conflict with existing classes | Preserve every untouched value and child, include existing set assignments as unchanged context, and show before/after values for the exact changes | No create defaults or fallback; an identical request is a no-op. Hold set replacement because FSM matches using the new set key and leaves omitted existing rows in place |
| Update with a tax change | Error | | The tax row does not retain the exact business unit or the new code cannot be submitted as the native tax classification code | Preserve the business unit and let Fusion validate the new code; do not carry the old derived tax ID into the package | Verify one row for the same business unit after the import |
| Native preparation | Error | resolve_expenditure_type_references | UnitOfMeasure1 differs from the resolved meaning, Projects indicator is not Y for HOURS/DOLLARS, native headers/metadata changed, IDs or operational EState values are authored, or held translation/DFF values are inserted | Use unchanged native members/physical headers, the resolved meaning/Y mapping, blank derived EState and exact parent-name child keys | Rebuild only before immutable approval; do not alter an approved artifact |
| Before submission or repeat | Error | | Target, operation, package bytes, reference state or current-state baseline changed after approval, or an earlier outcome is uncertain | Reconcile first; use the loader's normal new immutable preview/approval for any corrected artifact | No auto-retry, approval reuse or route fallback |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_expenditure_type_native_evidence | Before every create preview and independent native readback | Exact target/task, confirmed absence, schema/baseline digests and preservation expectations | ora_reference_lookups.md |
| inspect_expenditure_type_update_evidence | Before every update preview and independent native readback | Exact target/task, existing parent and children, schema/baseline digests and preservation expectations | ora_reference_lookups.md |
| find_expenditure_type_header | Identity preflight and visible readback | Current exact-name identities and provisional/verified state distinction | ora_reference_lookups.md |
| resolve_expenditure_type_references | Reference and native mapping checks | Canonical category/revenue/UOM/class/set, current eligibility and read receipts | ora_reference_lookups.md |

The product minimum is at least one set; this implementation also requires at least one class. Product UI no-class handling is warning-based. This implementation holds that branch rather than redefining the warning as a universal save prohibition. Existing physical deletion is not a supported operation. Tax/business-unit eligibility is delegated to Fusion; a prepared package is not proof that the business layer will accept it.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.DESIGN | decision | 70 | design_enforcement | pass->ETYPE.HANDOFF;blocked->ETYPE.REFUSAL;issues->ETYPE.ISSUES | ETYPE.DEPENDENCIES | stop | Check business rules before local assembly and exact native package after assembly; pass only when both phases pass |
| ETYPE.UPDATE_DESIGN | decision | 74 | design_enforcement | pass->ETYPE.UPDATE_HANDOFF;no_change->ETYPE.UPDATE_NOOP;blocked->ETYPE.REFUSAL;issues->ETYPE.ISSUES | ETYPE.UPDATE_NATIVE | stop | Enforce explicit field scope and post-change invariants, then compare completed native package to the exact export and requested delta |
