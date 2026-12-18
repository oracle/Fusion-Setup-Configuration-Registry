# Receivables Transaction Approval Rules object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Transaction Header | TransactionHeader | Root | N | CustomerTrxId |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| ARTransactionUserBasedApprovalStage | Transaction Header | CustomerTrxId | — |
| ARTransactionRolesBasedApprovalStage | Transaction Header | CustomerTrxId | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
