# Automatic Approvals for Touchless Expenses template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinExmWorkflowExpAutoApproval` |
| Template version | `11.13.25.04.0` |
| Workflow type | `Approval` |
| SHA-256 | `b90e6704e3c34794b93dbf437c2d6d624dec1962c91729974a53add8ce96f84d` |

Use [the maintained seed](seeded-templates/AutomaticApprovalRulesforTouchlessExpensesTemplate-Basic.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Expense Item` → `ExpenseItem`, `Expense Attendees` → `ExpenseAttendees`, `Advanced Configuration` → `AdvancedConfiguration`.

Actions: `Approval Routing` → `routing`, `Rule Priority` → `rulePriority`.

Stages: `Expenses Approval Rules` → `ExpensesApprovalStage`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
