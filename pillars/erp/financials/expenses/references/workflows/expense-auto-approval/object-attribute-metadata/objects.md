# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Expense Item | Expense Item | ExpenseItem | One expense item evaluated by the touchless auto-approval workflow, identified by ExpenseId; distinct from the containing expense report. | [Expense Item](attributes/src-expense-item.md) |
| Expense Attendees | Expense Attendees | ExpenseAttendees | One attendee associated with an expense item, identified by ExpenseAttendeeId; preserve the parent expense relationship and attendee-row correlation. | [Expense Attendees](attributes/src-expense-attendees.md) |

## Workflows

- [Automatic Approvals for Touchless Expenses](../policy-interpretation.md) — `FinExmWorkflowExpAutoApproval`
