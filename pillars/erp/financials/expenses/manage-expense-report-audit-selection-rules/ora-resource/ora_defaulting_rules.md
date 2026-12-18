# Audit selection defaults and preservation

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

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AuditTypeCode | SELECTION_RULE | New selection-rule root only; task-specific UI WHERE predicate SRC-UI-CREATE-VO | No subtype conversion |  |
| EmploymentStatusCode | No import default assumed | UI defaults BOTH; CSV view has no default | No silent value |  |
| Optional update field | Retained exact baseline value | Cell omitted/blank on update | Only explicit supported nonblank change |  |
| Audit history | Fusion-owned | All operations | No |  |

## Create Defaults

| Field | Default Value | Applies When | Override User Value? | Why | Source IDs |
|---|---|---|---|---|---|
| EXM_AUDIT_RULE.AuditTypeCode | SELECTION_RULE | Create selection rule | No | Exact task UI subtype scope | SRC-UI-CREATE-VO, SRC-EDM-26D-AUDIT |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXMAS_DEFAULT | step | 4 | apply_default | success->EXMAS_DESIGN;failure->EXMAS_RETURN_ISSUES | EXMAS_DEP | stop | Selected task preparation |
