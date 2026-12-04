# Dependency Readiness

Source: design sections 5–7 and 9. Lookup definitions are owned by ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native task contract | Inspect target-native package before preparing import bytes |
| 2 | Identity and applicable metadata | Complete supported resolver contracts before reconciliation |
| 3 | Operation scope | Check the applicable operation policy and any field-specific native encoding gap |
| 4 | Execution workflow | Owning FSCR workflow supplies target, privileges, immutable preview and approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| EXPCAT-IDENTITY | Existing category | Yes | Create/update/no-op selection | Verify | Approved target-native export snapshot | find_expenditure_category | Prevent duplicates and establish baseline state | Require matching target and task; disclose snapshot timestamp and refresh stale evidence through export workflow | Match count and baseline |
| EXPCAT-DFF | Existing extension field metadata and constraints | Conditional | Requested DFF set or clear | Verify | Same-target completed Foundation DFF export and value-set evidence through the declared shared/core service handoff | resolve_expenditure_category_dff | Resolve existing fields without manual column mapping | Block the affected request when evidence is unresolved; preserve the ordinary no-DFF flow | Exact field/context, native header, constraints and provenance |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Missing contract | Required resolver acquisition or serialization is not established | No; do not invent endpoints or encodings |
| Missing evidence | Required current target evidence absent | Only through a completed declared lookup contract; no mutation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXPCAT.CHECK_READINESS | step | 4 | resolve_dependency | ready->EXPCAT.ENFORCE_DESIGN;missing->EXPCAT.RETURN_ISSUES | EXPCAT.APPLY_DEFAULTS | stop | Check applicable resolver evidence and target-native contract |
