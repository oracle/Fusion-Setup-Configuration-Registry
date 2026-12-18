# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Maximum Amount Subledger Entry Header | Maximum Amount Subledger Entry Header | MaxAEJournalAmount | Product transaction object; interpret its attributes only at this object scope. | [Maximum Amount Subledger Entry Header](attributes/src-max-aejournal-amount.md) |
| Subledger Entry Line | Subledger Entry Line | AEJournalLine | Product transaction object; interpret its attributes only at this object scope. | [Subledger Entry Line](attributes/src-aejournal-line.md) |
| Subledger Entry Submitted Period | Subledger Entry Submitted Period | AESubmittedPeriod | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Submitted Period](../dependent-objects/src-aesubmitted-period.md) |
| Subledger Entry Category | Subledger Entry Category | AEJournalCategory | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Category](../dependent-objects/src-aejournal-category.md) |
| Maximum Amount Subledger Entry Line | Maximum Amount Subledger Entry Line | MaxAEJournalLineAmount | Product transaction object; interpret its attributes only at this object scope. | [Maximum Amount Subledger Entry Line](attributes/src-max-aejournal-line-amount.md) |
| Subledger Entry Header | Subledger Entry Header | AEJournalHeader | Product transaction object; interpret its attributes only at this object scope. | [Subledger Entry Header](attributes/src-aejournal-header.md) |
| Subledger Entry Source | Subledger Entry Source | AEJournalSource | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Source](../dependent-objects/src-aejournal-source.md) |
| Subledger Entry Ledger | Subledger Entry Ledger | AccountingEntryJournalLedger | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Ledger](../dependent-objects/src-accounting-entry-journal-ledger.md) |
| Subledger Entry Calendar | Subledger Entry Calendar | AEJournalCalendar | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Calendar](../dependent-objects/src-aejournal-calendar.md) |
| Period | Period | AEPeriod | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Period](../dependent-objects/src-aeperiod.md) |
| Subledger Entry Creator | Subledger Entry Creator | AEJournalCreatorHCMDetails | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Creator](../dependent-objects/src-aejournal-creator-hcmdetails.md) |
| Subledger Entry Approval Requestor | Subledger Entry Approval Requester | AEJournalSubmitterHCMDetails | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Subledger Entry Approval Requestor](../dependent-objects/src-aejournal-submitter-hcmdetails.md) |

## Workflows

- [Manual Subledger Entry Approval](../policy-interpretation.md) — `FinXlaAccountingEntryApproval`
