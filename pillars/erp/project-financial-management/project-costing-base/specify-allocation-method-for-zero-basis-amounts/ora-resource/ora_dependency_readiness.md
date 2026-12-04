# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Identity and Site metadata | Read fixed profile/application and exact Site capability |
| 2 | Method codes | Resolve intended nonblank choice against the live allowed lookup |
| 3 | Stored state | Establish one existing Site row or confirmed absence; distinguish null |
| 4 | Selected write capability | For change only, describe the selected POST or PATCH operation |
| 5 | Runtime authorization | Active project Run Book and exact current preview approval before submission; never before preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| profile_definition | Fixed profile definition | Yes | Every run | Verify | Live Fusion | resolve_zero_basis_profile | Prevent changing another profile/application | Wrong identity stops all operations; inactivity is reported and blocks changes | Identity and active state |
| site_capability | Site capability row | Yes | Every run; Y/Y required only for change | Verify | Live Fusion | verify_zero_basis_site_level | Expose actual capability; do not impose write permission on a view | Changes require enabled/updatable Site; never enable it implicitly | Observed flags |
| method_codes | Allowed nonblank choice | Conditional | Nonblank choice requested; assessment records activity findings | Verify | Live Fusion lookup | resolve_zero_basis_method_codes | Validate the selected choice without depending on an unrequested alternative | Correct missing, ambiguous or inactive choice | Canonical requested code and labels |
| site_state | Existing row or confirmed absence | Yes | Every run | Verify | Live Fusion configured values | resolve_zero_basis_site_value | Select one disclosed effect; null is not absence | Create requires absence; update/clear require presence | Presence and raw before-value |
| write_contract | Selected POST/PATCH contract | Conditional | Change preflight only | Verify | Live Fusion describe | verify_zero_basis_rest_contract | A readable resource does not establish a write operation | Stop if selected operation or nullability is unsupported | Selected capability |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Assessment complete | Identity and state reads completed; validation findings may still exist | Read-only; return observed state/findings |
| Change preflight satisfied | Active definition, Site Y/Y, valid requested code or explicit blank, correct row presence and selected write metadata | Preview only; no mutation authorization |
| Blocked | Ambiguous identity/state, unsupported operation, unavailable required read, inactive requested choice or failed change gate | Stop; no alternate route or implicit prerequisite repair |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZB.READINESS | step | 8 | resolve_dependency | satisfied->PJCZB.DESIGN;blocked->PJCZB.ERROR | PJCZB.READ_CONTRACT | stop | Change preflight only; select create/update/clear/no-op, not execution |
| PJCZB.ASSESS_READINESS | step | 11 | resolve_dependency | assessed->PJCZB.ASSESSED;blocked->PJCZB.ERROR | PJCZB.READ_VALUE | stop | View/validate or verified no-op after operation presence checks; return actual state/findings and no-op flag without write approval, POST/PATCH metadata or Site updatability |
