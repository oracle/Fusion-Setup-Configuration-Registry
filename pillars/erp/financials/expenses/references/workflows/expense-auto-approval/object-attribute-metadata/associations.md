# Automatic Approvals for Touchless Expenses object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Expense Item | ExpenseItem | Root | Y | ExpenseId |
| Expense Attendees | ExpenseAttendees | Expense Item | Y | ExpenseAttendeeId |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| ExpensesApprovalStage | Expense Item | ExpenseId | Expense Attendees |
| ExpensesApprovalStage | Expense Attendees | ExpenseAttendeeId | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.

## Configured evaluation bindings

| Fact | View definition | View instance | Identity |
| --- | --- | --- | --- |
| Expense Item | oracle.apps.financials.expenses.shared.common.autoApprovals.view.ExpenseVO | Expense1 | ExpenseId |
| Expense Attendees | oracle.apps.financials.expenses.shared.common.autoApprovals.view.ExpenseAttendeeVO | ExpenseAttendee1 | ExpenseAttendeeId |

The configuration declares an accessor association from Expense Item to Expense Attendees using `ExpenseItemVoExpenseAttendeeVOViewLink` in `oracle.apps.financials.expenses.shared.common.autoApprovals.view.link`. ExpenseVO exposes the `ExpenseAttendee` ViewLinkAccessor as a RowIterator. These are technical relationship bindings, not additional spreadsheet condition attributes. See the [workflow evidence](../policy-interpretation.md#evidence-and-scope).
