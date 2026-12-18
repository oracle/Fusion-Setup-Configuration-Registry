# Search Index ESS Defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.DEFAULTS | step | 40 | apply_default | resolved->SIDX.DESIGN;invalid->SIDX.RETURN_ISSUES | SIDX.DEPENDENCIES | stop | Fixed process identifiers and optional caller presence handling |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| jobDefinitionId | JobSet://oracle/apps/ess/projects/resourceManagement/setup/MaintainMatchEngineJobSet | New immediate refresh | No; conflicting value is unsupported scope | |
| application | FscmEss | New immediate refresh | No | |
| product | PJR | New immediate refresh | No | |
| Business request parameters | Absent | Parameterless job set | No caller business parameters added | |
| Operation | Resume when a known requestId is supplied; otherwise prepare submission | Operation omitted | No explicit contradictory choice is silently replaced | |
| Optional notes, schedule and notification | No requested override | Omitted by requester | No recurrence, recipient, note or clearing intent is invented | |
| Resource filter | None supplied by caller | Every refresh | No resource, pool, BU or qualification scope inferred | |

The native job-set metadata owns its internal infrastructure defaults. Do not
copy hidden metadata settings into user inputs or add task-level retry controls.
A requested future/recurring run stays scheduled intent; it must not silently
become an immediate submission if the selected scheduler contract is unavailable.
