# Audit-list default boundaries

## Assignment-only delegation

For an explicit `AUDIT_LIST` Business Unit assignment-only request routed from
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
| EXM_AUDIT_LIST_RULE criterion flags | No automatic criterion default is applied by this skill; clarify intended choice when needed | Flag omitted | No automatic default |  |
| Audit history fields in either entity | Framework-owned; retain baseline/framework behavior and do not solicit audit mutation | Any candidate | Never mutate user-supplied history into the baseline |  |
| Other business fields | No automatic business default is applied by this skill; preserve supplied values and update baselines, disclose unqualified server default behavior | Value omitted | Do not manufacture a value |  |

Sources: SRC-CODE-AUDLIST-ROOT-EO; SRC-CODE-AUDLIST-UI-AM; SRC-CODE-AUDLIST-UI-PAGE; SRC-CODE-AUDLIST-ASSIGN-VO; SRC-CODE-AUDLIST-AMIMPL. Exact links and authority boundaries: ../references/source-register.json.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AUDLIST_DEFAULTS | step | 7 | apply_default | success->AUDLIST_DESIGN;failure->AUDLIST_ERRORS | AUDLIST_DEPENDENCIES | stop | Always |
