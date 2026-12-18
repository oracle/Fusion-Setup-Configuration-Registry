# Audit selection design gates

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

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate | Resolve every source and business-input issue |
| 2 | Preserve | Bind exact fresh baseline and field-scoped intent |
| 3 | Qualify | Verify references, edit eligibility and UI-only fields |
| 4 | Govern | Use current Run Book/Data Loader preview, approval and status contracts |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Selected task | Error |  | Wrong task, subtype, target or non-implementor entity | Correct exact scope | No invented identity |
| Existing rule update | Error |  | Missing complete assignment history or UI-only preservation evidence; assigned rule edit restricted | Use verified eligible identity and capture baseline | No bypass of UI restriction |
| Conditional references | Error | resolve_audit_currency | Missing/stale/ambiguous required currency evidence | Resolve selected environment | No guessed code |
| Employment status | Error | resolve_employment_status | TBD code/context or unqualified import validation | Complete exact field contract or governed uncertainty decision where eligible | No hard-control override |
| Unsupported columns or clear | Error |  | Audit fields, identity/subtype change, keyword CSV column, physical delete, or unqualified clear | Return exact limitation without dropping input | No |
| Preview/live handoff | Error |  | Incomplete reachable task nodes, invalid candidate, missing target authorization, inactive Run Book, missing exact core preview/approval or uncertain prior submission | Stop and follow owning workflow | No automatic retry |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_audit_currency | Amount criterion | Complete current currency evidence | ora_reference_lookups.md |
| resolve_employment_status | Status criterion | Exact code/label/context | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EXMAS_DESIGN | step | 5 | design_enforcement | success->EXMAS_HANDOFF;failure->EXMAS_RETURN_ISSUES | EXMAS_DEFAULT | stop | Selected task preparation |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AuditTypeCode, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::Name, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->
<!-- fscr-update-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->
