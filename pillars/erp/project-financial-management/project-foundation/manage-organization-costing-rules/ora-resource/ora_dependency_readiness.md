# Organization Costing Rule Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| OCR.BASELINE | Current complete rules and template | Yes | Every create | Verify | Current task exports | inspect_organization_rule_baseline | Protect existing rows and reject overlap | Obtain current complete task data | Absence, baseline and schema |
| OCR.SCOPE | Current unique business unit and/or organization | Yes | Every create | Verify | BU identity LOV, Project Accounting configuration, organization membership and classification reads | resolve_organization_rule_scope | Names and configured tree names alone are unsafe identity and membership evidence | Resolve current scope through the declared FSM/REST composition; do not create a prerequisite | Scope identity and eligibility |
| OCR.LABOR | Existing active Labor costing rule | Conditional | LABOR | Verify | Exact Labor rule read | resolve_organization_labor_rule | Method controls the schedule requirement | Resolve the active rule and its method | CompRuleSetName and method |
| OCR.RATE | Existing eligible cost rate schedule | Conditional | NON-LABOR or LABOR_RATES | Verify | Current rate schedule GET | resolve_organization_rate_schedule | Type and applicable set must agree | Use an existing compatible schedule | RateScheduleName and eligibility |
| OCR.RATE_SET | Supported Common schedule set | Conditional | A rate schedule is supplied | Verify | Exact rateSchedules GET result | enforce_common_rate_set_scope | Only Common schedules are supported in this first version; non-Common assignments remain unverified | Reject a non-Common schedule before preview | Supported set decision |
| OCR.CREATE_CONTRACT | Complete native create field mapping | Yes | Every import proposal | Verify | Native template, current task model and shared CSV/import contract | | All 13 fields must be present; empty optional cells become XML nulls on a new row, not instructions to change an existing row | Follow the field mapping in ora_design_enforcement.md; require explicit start and end dates | Verified create mapping |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFOCR.DEPENDENCIES | step | 40 | resolve_dependency | satisfied->PJFOCR.DESIGN;issues->PJFOCR.ERROR | PJFOCR.REFERENCES | stop | Evaluate existing prerequisites and native create contract |
