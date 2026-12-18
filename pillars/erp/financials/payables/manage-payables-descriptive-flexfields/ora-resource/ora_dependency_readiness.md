# Payables DFF Dependency Readiness

Sources: enclosing task SKILL.md and core DFF references/descriptive-flexfields.md.
Lookup mechanics are owned by ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task eligibility and current baseline | Shared task-level export workflow rechecks exact task identity and both support flags as Y before export; return current-data ZIP and task-format evidence |
| 2 | Selected application/DFF and scope | For a header-only update resolve each exact current parent through resolve_payables_dff_parent_metadata. For context and segment requests use resolve_payables_dff_baseline for applicable context and assignment evidence |
| 2a | Existing parent metadata | Run resolve_payables_dff_parent_metadata; preserve the current exported parent or resolve current target header evidence when omitted; retain parent row |
| 3 | Defaulted design and value sets | Resolve omitted values, then verify each requested segment value set before design and candidate gates |
| 4 | Import and deployment workflow handoff | Core owns package processing and Data Loader import; deployment is eligible only after verified import success with its separate approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| payables_dff_baseline | Confirmed DFF and parent scope | Yes | Context and segment create/update requests | Verify | Current task export or supplied setup-page evidence, with first-time eligibility resolved under ora_reference_lookups.md; separate registration/usage metadata when present | resolve_payables_dff_baseline | The Payables availability policy requires a resolved baseline and exact scope for the requested operation | Select evidenced candidates and resolve missing required baseline evidence; accept verified empty scopes or the resolver's create-only assumed empty scopes; do not request separate registration/usage metadata merely because it is absent; apply the Payables availability policy in ora_design_enforcement.md before preparation | Resolved baseline identity, scope, assignments or verified or assumed empty scopes, evidence provenance, task format and any supplied restrictions from resolve_payables_dff_baseline |
| payables_dff_parent_metadata | Existing registered parent metadata | Yes | All native package preparation | Verify | Current task export or saved header evidence from the authorized setup UI or user | resolve_payables_dff_parent_metadata | Native children require an actual parent CSV row | Resolve the parent and include field provenance in the preview | Resolved parent identity, Name and Delimiter. When the shared column is included, resolve the saved UI Description for each row without an explicit value |
| payables_dff_value_set | Existing compatible value-set definition | Conditional | Requested segments have nonblank ValueSetCode | Verify | Target Fusion environment via declared Value Sets workflow | verify_payables_dff_value_set | Segment references do not prove definition validity | Resolve missing, ambiguous or incompatible code; no creation authority is implied | Verified code, data type and compatibility result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required dependency evidence exists and applicable checks passed, including an accepted setup-page or create-only first-time empty-export baseline; omitted DFF export rows or absent separate registration/usage metadata alone do not prevent satisfaction | Only declared read-only lookup when required; no create |
| Verify | Exact identity or definition must be checked | Named resolver through its declared workflow only |
| Blocked | Unresolved baseline under ora_reference_lookups.md, conflicting evidence or required value-set evidence, unsupported task flags or ambiguous identity/scope; omitted DFF export rows and absent separate registration/usage metadata alone are not blockers | No package preparation, import or deployment |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.DEPENDENCIES | step | 30 | resolve_dependency | ready->PDFF.DEFAULTS;blocked->PDFF.ERROR | PDFF.BASELINE | stop | Use the exported or seeded Name;resolve saved Delimiter from the export, authorized setup UI or user before packaging;resolve remaining dependencies and schedule value-set checks only for segments |
