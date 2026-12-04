# Burden Structure Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJFBS.REFS | Existing cost base, cost code and expenditure type | Yes | Requested hierarchy | Verify | Fresh owning-task FSM exports | resolve_burden_structure_references | Parent creation must not create detached or unresolved children | Resolve missing definitions through their owning tasks; resume with fresh exports | Verified exact references and eligibility |
| PJFBS.TYPE | Current calculation type | Yes | Create | Verify | Complete live lookup | resolve_burden_structure_type | Native import consumes current meaning | Correct missing/inactive/ambiguous meaning; no hidden fallback | Resolved calculation type |
| PJFBS.BASETYPE | Each selected base's actual type | Yes | Child associations | Verify | Complete live lookup and matched owning-task base row | resolve_burden_base_type | Native assignment must preserve the base's independently resolved type, including eligible non-Burden Cost types | Resolve a unique enabled/effective type; do not change the prerequisite or substitute INDIRECT COST | Verified per-base native type |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every exact reference and its type is verified | Read-only resolution permitted; parent may proceed |
| Blocked | Missing, inactive, ambiguous or failed reference evidence | No parent import and no automatic prerequisite creation |
| Downstream | Schedule version will select the completed structure | Hand off after independent create readback; no schedule build or multiplier changes here |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFBS.DEFAULTS;blocked->PJFBS.ERROR | PJFBS.REFERENCES | stop | Require every named reference result before applying defaults |
