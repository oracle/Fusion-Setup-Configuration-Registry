# Manual Subledger Entry Approval object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Subledger Entry Header | AEJournalHeader | Root | N | — |
| Task | Task | Root | N | — |
| Subledger Entry Calendar | AEJournalCalendar | Subledger Entry Header | N | — |
| Subledger Entry Category | AEJournalCategory | Subledger Entry Header | Y | — |
| Subledger Entry Creator | AEJournalCreatorHCMDetails | Subledger Entry Header | N | — |
| Subledger Entry Line | AEJournalLine | Subledger Entry Header | Y | — |
| Subledger Entry Source | AEJournalSource | Subledger Entry Header | N | — |
| Subledger Entry Approval Requester | AEJournalSubmitterHCMDetails | Subledger Entry Header | N | — |
| Period | AEPeriod | Subledger Entry Header | N | — |
| Subledger Entry Submitted Period | AESubmittedPeriod | Subledger Entry Header | N | — |
| Subledger Entry Ledger | AccountingEntryJournalLedger | Subledger Entry Header | N | — |
| Maximum Amount Subledger Entry Header | MaxAEJournalAmount | Subledger Entry Header | N | — |
| Maximum Amount Subledger Entry Line | MaxAEJournalLineAmount | Subledger Entry Header | Y | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
