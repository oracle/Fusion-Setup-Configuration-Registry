# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Supplied business inputs | Validate presence/shape; expenditure-type and organization reference validity remains unevaluated until native import |
| 2 | Execution workflow | Owning workflow verifies selected project, target and active Run Book before any target read or Data Loader operation |
| 3 | Native baseline and template | Acquire complete current --data baseline and native template through task-level export, or inspect supplied native template; a template alone does not establish saved state |
| 4 | Identity and preservation preparation | Resolve exact keys locally before defaults; establish absence for new rows or build an explicit complete baseline preservation merge for existing rows |
| 5 | Applicable omitted defaults | Resolve omitted new resource/assignment starts using one captured business-date context; resolve omitted Equipment through resolve_nlr_equipment_default or request Yes/No; preserve existing-key omissions |
| 6 | Requested DFF evidence | Acquire scoped metadata and complete value constraints; retain optional deployment state and known blockers through the declared handoff before complete local candidate evaluation; omitted unchanged DFFs need no new discovery |
| 7 | Data Loader | After preparation and local rules pass, owns immutable package preflight, preview and approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| NLR-DEP-INPUT | Supplied business names | Yes | Preparation | Satisfied | User request after input validation | | FSM takes business names | Fusion checks reference validity during import | NlrName, ExpenditureTypeName, Name |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready for preparation | Required supplied inputs pass | The preparation host acquires baseline and applicable expenditure/DFF evidence through declared non-UI owning workflows before local candidate evaluation; native FSM validates names and eligibility; Data Loader owns execution prerequisites |
| Missing | Artifact, applicable baseline or workflow prerequisite absent | Use declared owning workflow; never invent metadata or fill preservation gaps from comparison evidence |

## Preparation and Local Evaluation Boundary

When DFF values are requested, the preparation host follows the read-only
Foundation metadata/value-set handoff and optional deployment-state policy in
ora_reference_lookups.md, or uses complete supplied verified configuration as
declared there. The local Task Nodes consume captured candidate and evidence
results; they perform no external calls. Missing applicable DFF evidence blocks
the affected request. Omitted DFFs require no new discovery, and unchanged
opaque baseline cells remain carry-forward data.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.RESOLVE_DEPENDENCIES | step | 4 | resolve_dependency | ready->NLR.ENFORCE_DESIGN;missing->NLR.RETURN_ISSUES | NLR.APPLY_DEFAULTS | stop | Supplied input and acquired-evidence readiness; no external calls |
