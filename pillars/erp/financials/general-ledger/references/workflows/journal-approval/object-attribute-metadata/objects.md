# SRC product objects

Read the workflow semantics first, then load only the required object dictionaries. Match the policy display name or an unambiguous scoped synonym to the exact spreadsheet label and registered SRC code. A registered display name can differ from the spreadsheet display name. Never silently substitute one for the other.

| Policy object name | Registered SRC object display name | SRC object code | Description | Attribute dictionary |
| --- | --- | --- | --- | --- |
| Maximum Amount Journal | Maximum Amount Journal | MaxJournalAmount | Product transaction object; interpret its attributes only at this object scope. | [Maximum Amount Journal](attributes/src-max-journal-amount.md) |
| Journal Line | Journal Line | JournalLine | Product transaction object; interpret its attributes only at this object scope. | [Journal Line](attributes/src-journal-line.md) |
| Submitted Period | Submitted Period | SubmittedPeriod | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Submitted Period](../dependent-objects/src-submitted-period.md) |
| Journal Category | Journal Category | JournalHeaderCategory | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Category](../dependent-objects/src-journal-header-category.md) |
| Maximum Amount Journal Line | Maximum Amount Journal Line | MaxJournalLineAmount | Product transaction object; interpret its attributes only at this object scope. | [Maximum Amount Journal Line](attributes/src-max-journal-line-amount.md) |
| Journal Header | Journal Header | JournalHeader | Product transaction object; interpret its attributes only at this object scope. | [Journal Header](attributes/src-journal-header.md) |
| Journal Batch Source | Journal Batch Source | JournalBatchSource | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Batch Source](../dependent-objects/src-journal-batch-source.md) |
| Journal Batch | Journal Batch | JournalBatch | Product transaction object; interpret its attributes only at this object scope. | [Journal Batch](attributes/src-journal-batch.md) |
| Journal Batch Ledger | Journal Batch Ledger | JournalBatchLedger | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Batch Ledger](../dependent-objects/src-journal-batch-ledger.md) |
| Journal Calendar | Journal Calendar | Calendar | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Calendar](../dependent-objects/src-calendar.md) |
| Period | Period | Period | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Period](../dependent-objects/src-period.md) |
| Journal Batch Creator | Journal Batch Creator | BatchCreatorHCMDetails | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Batch Creator](../dependent-objects/src-batch-creator-hcmdetails.md) |
| Journal Batch Approval Requestor | Journal Batch Approval Requester | BatchSubmitterHCMDetails | Referenced enterprise or workforce object; use the workflow-specific identity and parent relationship. | [Journal Batch Approval Requestor](../dependent-objects/src-batch-submitter-hcmdetails.md) |

## Workflows

- [Journal Approval](../policy-interpretation.md) — `FinGlJournalApproval`
