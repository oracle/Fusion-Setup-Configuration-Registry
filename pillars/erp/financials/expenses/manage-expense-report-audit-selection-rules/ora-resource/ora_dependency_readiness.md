# Audit selection dependencies

## Assignment-only delegation

For an explicit `AUDIT_RULE` Business Unit assignment-only request routed from
[the assignment skill](../../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md), apply its
[ora_design_enforcement.md](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_design_enforcement.md)
controls at this resource. Require its exact owning-task template, fresh
baseline, complete current-request history and reference evidence, and a
preservation manifest proving all rule definitions and other members unchanged.
The definition-specific rules below apply to rule-definition mutations; their
lookups and defaults do not apply to unchanged retained definitions. Never
select this delegation from a populated child CSV alone or permit mixed
definition/assignment mutations. Unresolved assignment qualifications remain
blocking; this section grants no validation waiver or execution approval.
Core Data Loader owns the final immutable preview and later approval.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and target | Existing active Run Book, exact task and nonproduction environment authorization |
| 2 | Current source evidence | Same-task template/current data and schema fingerprint; complete retained values |
| 3 | Conditional references | Use only the exact applicable resolver definitions |
| 4 | Edit eligibility | Verify assignment history and UI-only preservation before an existing-record update |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| EXMAS_CURRENCY | Currency | Conditional | TotalAmountCurrencyCode supplied or retained for amount rule | Verify | Selected Fusion environment | resolve_audit_currency | Currency must be usable in the destination | Resolve complete fresh evidence; never infer from export usage | Verified code only |
| EXMAS_STATUS | Employment status | Conditional | EmploymentStatusCode supplied or required | Verify | Selected Fusion environment | resolve_employment_status | Label/code and context must agree | Resolve current choice contract; no guessed codes | Verified code only |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact current verified evidence exists | Declared read-only lookup only |
| Blocked | Missing, stale, ambiguous or partial context | No mutation or implicit prerequisite creation |
| Unavailable | Auth, transport or schema failure | Stop and route to owning core service |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXMAS_DEP | step | 3 | resolve_dependency | success->EXMAS_DEFAULT;failure->EXMAS_RETURN_ISSUES | EXMAS_LOOKUPS | stop | Selected task preparation |
