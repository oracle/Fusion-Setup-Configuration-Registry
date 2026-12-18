# Maintenance Condition Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.DESIGN | step | 50 | design_enforcement | allowed->MCC.HANDOFF;invalid->MCC.ISSUES | MCC.DEFAULTS | stop | Evaluate supplied condition intent and implemented checks |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Intent and source scope | Compare requested create/update/enable/disable with exact native parent/child members |
| 2 | Selection and assignment impacts | Disclose affected population, enabled state, job/hierarchy restrictions, pool/calendar/role and rates |
| 3 | Preservation and evidence | Preserve supplied native values and parent references; use authorized state when already available |
| 4 | Governed handoff | Delegate exact native source to core.data-loader and its Task Hook/approval workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Native import | Error | | Source is malformed, targets another task, adds unsupported columns or bypasses core.data-loader | Correct source/identity and use the supported native workflow | Input correction only |
| Existing condition update | Error | | Known supplied state conflicts with target identity or the prepared source does not honor actual requested values | Reconcile the evidenced conflict and preserve actual field intent | No automatic fix |
| Job-based selection | Error | | JobBasedFlag=Y and no job was actually selected | Request the missing business job selection; distinguish this from an unavailable job lookup | Input correction only |
| Unexpected native field | Error | | Source adds Location/Position or another column absent from the exact native schema | Correct the actual unsupported source column; do not invent a schema field or use a browser fallback | Input correction only |
| Condition save versus application | Error | | A condition import/save is being treated as resource maintenance or search-index completion | Keep each separately routed process and its actual outcome separate; saving this task submits neither consumer process | No automatic fix |
| Changed approval scope | Error | | Exact target, task or immutable source differs from the owner's approved binding | Restart the core owner's validation and approval workflow | No automatic fix |

## Business Interpretation

Conditions are intended to be evaluated by ascending ProcessOrder; public guidance
describes alphabetical condition-name order for ties. Do not impose unique order
values or fabricate locale/tie execution results. Consumer processing remains a separate
operation from this condition-definition import.

One HCM person is intended to have one project enterprise resource even when
several conditions match. This skill defines condition state only; it does not
claim to verify per-person resource effects. Do not create jobs, departments,
trees, pools, calendars, roles or currencies implicitly.
