# Project Class Category Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFCC.BASELINE | Current native task state and schema | Yes | Create | Verify | Completed owning-task exports | inspect_project_class_category_artifacts | Create must prove absence and preserve all existing rows | Refresh missing/stale artifacts through the owning export workflow | Schema, baseline, exact absent category and accounting ranges |
| PJFCC.SET_REFS | Existing reference-data sets | Yes | Every class code | Verify | Complete current set LOV | resolve_project_class_code_sets | Each code needs at least one resolvable set | Route missing sets to their owning setup task; do not create them here | Verified distinct SetCode values |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Schema/current-state evidence and every requested set are verified | Read-only resolution allowed; prepare parent create |
| Blocked | Missing, ambiguous, conflicting or failed evidence | No parent import or automatic prerequisite creation |
| Downstream | Project type or project/template classification maintenance | Separate task after verified create; no association write in this skill |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFCC.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFCC.DEFAULTS;blocked->PJFCC.ERROR | PJFCC.SETS | stop | Require baseline/schema and every resolved set before defaulting |
