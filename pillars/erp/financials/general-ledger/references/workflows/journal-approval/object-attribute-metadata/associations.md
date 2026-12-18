# Journal Approval object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Journal Batch | JournalBatch | Root | N | JeBatchId |
| Task | Task | Root | N | — |
| Journal Batch Creator | BatchCreatorHCMDetails | Journal Batch | N | — |
| Journal Batch Approval Requester | BatchSubmitterHCMDetails | Journal Batch | N | — |
| Journal Calendar | Calendar | Journal Batch | N | — |
| Journal Batch Ledger | JournalBatchLedger | Journal Batch | N | — |
| Journal Batch Source | JournalBatchSource | Journal Batch | N | — |
| Journal Header | JournalHeader | Journal Batch | Y | — |
| Maximum Amount Journal | MaxJournalAmount | Journal Batch | N | — |
| Maximum Amount Journal Line | MaxJournalLineAmount | Journal Batch | N | — |
| Period | Period | Journal Batch | N | — |
| Submitted Period | SubmittedPeriod | Journal Batch | N | — |
| Journal Category | JournalHeaderCategory | Journal Header | Y | — |
| Journal Line | JournalLine | Journal Header | Y | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
