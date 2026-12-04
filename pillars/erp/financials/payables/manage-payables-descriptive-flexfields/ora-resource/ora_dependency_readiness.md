# Payables DFF Dependency Readiness

Sources: enclosing task SKILL.md and core DFF references/descriptive-flexfields.md.
Lookup mechanics are owned by ora_reference_lookups.md.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task eligibility and current baseline | Shared task-level export workflow rechecks exact task identity and both support flags as Y before export; return current-data ZIP and task-format evidence |
| 2 | Selected application/DFF and scope | Use resolve_payables_dff_baseline to confirm exact identities, applicable parent contexts and update rows, and complete assignment evidence for segment requests; accept its alternative setup-page evidence result for omitted DFF export rows and carry any supplied registration/usage restrictions forward |
| 2a | Existing parent metadata | Run resolve_payables_dff_parent_metadata; preserve current exported values or derive omitted-parent Name, Description and Delimiter from SKILL.md; no browser or technical-field prompts; retain parent row |
| 3 | Defaulted design and value sets | Resolve omitted values, then verify each requested segment value set before design and candidate gates |
| 4 | Import and deployment workflow handoff | Core owns package processing and Data Loader import; deployment is eligible only after verified import success with its separate approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| payables_dff_baseline | Confirmed DFF and parent scope | Yes | All create/update requests | Verify | Current task-scoped baseline, including alternative setup-page evidence resolved under ora_reference_lookups.md; separate registration/usage metadata when present | resolve_payables_dff_baseline | Names, candidate codes and interface tables alone do not prove task membership; complete baseline evidence remains required under the Payables availability policy, but an existing export row is not required for a page-verified DFF | Select evidenced candidates and resolve missing required baseline evidence; accept the resolver's verified empty configuration for first-time setup; do not request separate registration/usage metadata merely because it is absent; apply the Payables availability policy in ora_design_enforcement.md before preparation | Resolved baseline identity, scope, assignments or verified empty scopes, evidence provenance, task format and any supplied restrictions from resolve_payables_dff_baseline |
| payables_dff_parent_metadata | Existing registered parent metadata | Yes | All native package preparation | Verify | Current task export or SKILL.md Native parent metadata defaults | resolve_payables_dff_parent_metadata | Native children require an actual parent CSV row; identity alone is insufficient | Preserve exported values or derive from explicit SKILL.md rules; no browser or user transcription; block unknown mappings and incomplete rules | Exact parent row, metadata provenance and time |
| payables_dff_value_set | Existing compatible value-set definition | Conditional | Requested segments have nonblank ValueSetCode | Verify | Target Fusion environment via declared Value Sets workflow | verify_payables_dff_value_set | Segment references do not prove definition validity | Resolve missing, ambiguous or incompatible code; no creation authority is implied | Verified code, data type and compatibility result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required dependency evidence exists and applicable checks passed, including accepted alternative setup-page evidence where used; omitted DFF export rows or absent separate registration/usage metadata alone do not prevent satisfaction | Only declared read-only lookup when required; no create |
| Verify | Exact identity or definition must be checked | Named resolver through its declared workflow only |
| Blocked | Missing required baseline evidence under both accepted evidence paths, conflicting evidence or required value-set evidence, unsupported task flags or ambiguous identity/scope; omitted DFF export rows and absent separate registration/usage metadata alone are not blockers | No package preparation, import or deployment |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.DEPENDENCIES | step | 30 | resolve_dependency | ready->PDFF.DEFAULTS;blocked->PDFF.ERROR | PDFF.BASELINE | stop | Confirm required baseline evidence and resolve_payables_dff_parent_metadata through the export or SKILL.md defaults;classify dependencies using Dependency Rules and Dependency Classification;schedule conditional value-set verification after defaults, without claiming it has already passed |
