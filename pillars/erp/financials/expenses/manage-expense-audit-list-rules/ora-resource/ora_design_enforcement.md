# Audit-list design boundaries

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

<!-- fscr-supported-operations: create, update -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Field and reference review | Resolve applicable incomplete contracts before preview |
| 3 | Lifecycle qualification | Apply source-backed create/update matching while retaining field and runtime qualification limits |
| 4 | Governed handoff | Use current Run Book and Data Loader preview/approval contract |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create/update candidate | Error |  | Exact business/context identity ambiguous or source-proven key/audit boundary violated | Helper maps alternate keys to primary keys; readXML creates absent rows and updates existing rows. Reject ambiguous preflight targets; retain field resolver limits and runtime qualification | No inferred physical delete |
| Physical delete requested | Error |  | TBD - no CSV physical-delete mechanism qualified | Retain as separately unresolved | No inferred delete |

| BU assignment requested without the explicit assignment-only delegation and its preservation evidence | Error |  | Outside the selected rules-only workflow | Route to the assignment skill; preserve existing assignments until its gates pass | No implicit assignment changes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|

Sources: SRC-CODE-AUDLIST-AMIMPL; SRC-CODE-AUDLIST-ASSIGN-EO; SRC-CODE-AUDLIST-ASSIGN-EOIMPL; SRC-CODE-AUDLIST-ASSIGN-UNIQUE-VO; SRC-CODE-AUDLIST-ITERATOR; SRC-CODE-AUDLIST-BO-SEED; SRC-CODE-AUDLIST-ASSIGN-VO. Exact links and authority boundaries: ../references/source-register.json.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AUDLIST_DESIGN | step | 8 | design_enforcement | success->AUDLIST_HANDOFF;failure->AUDLIST_ERRORS | AUDLIST_DEFAULTS | stop | Always |

Shared lifecycle sources: SRC-CODE-MIGRATOR-HELPER; SRC-ADF-READXML; SRC-CODE-AUDLIST-ASSIGN-VOIMPL.

<!-- fscr-create-fields: EXM_AUDIT_LIST_RULE::Description, EXM_AUDIT_LIST_RULE::MonthlyReportsFlag, EXM_AUDIT_LIST_RULE::MonthlyReportsLimit, EXM_AUDIT_LIST_RULE::MonthlyReportsListDays, EXM_AUDIT_LIST_RULE::MonthlyTotalCurrencyCode, EXM_AUDIT_LIST_RULE::MonthlyTotalFlag, EXM_AUDIT_LIST_RULE::MonthlyTotalLimit, EXM_AUDIT_LIST_RULE::MonthlyTotalListDays, EXM_AUDIT_LIST_RULE::MonthlyViolationsFlag, EXM_AUDIT_LIST_RULE::MonthlyViolationsLimit, EXM_AUDIT_LIST_RULE::MonthlyViolationsListDays, EXM_AUDIT_LIST_RULE::Name, EXM_AUDIT_LIST_RULE::ReceiptDelayDays, EXM_AUDIT_LIST_RULE::ReceiptDelayFlag, EXM_AUDIT_LIST_RULE::ReceiptDelayListDays -->
<!-- fscr-update-fields: EXM_AUDIT_LIST_RULE::Description, EXM_AUDIT_LIST_RULE::MonthlyReportsFlag, EXM_AUDIT_LIST_RULE::MonthlyReportsLimit, EXM_AUDIT_LIST_RULE::MonthlyReportsListDays, EXM_AUDIT_LIST_RULE::MonthlyTotalCurrencyCode, EXM_AUDIT_LIST_RULE::MonthlyTotalFlag, EXM_AUDIT_LIST_RULE::MonthlyTotalLimit, EXM_AUDIT_LIST_RULE::MonthlyTotalListDays, EXM_AUDIT_LIST_RULE::MonthlyViolationsFlag, EXM_AUDIT_LIST_RULE::MonthlyViolationsLimit, EXM_AUDIT_LIST_RULE::MonthlyViolationsListDays, EXM_AUDIT_LIST_RULE::ReceiptDelayDays, EXM_AUDIT_LIST_RULE::ReceiptDelayFlag, EXM_AUDIT_LIST_RULE::ReceiptDelayListDays -->
