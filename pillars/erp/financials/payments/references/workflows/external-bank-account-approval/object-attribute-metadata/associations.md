# External Bank Account Approval object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| External Bank Account | ExternalBankAccount | Root | Y | BankAccountOwner, ExternalBankAccountId |
| External Bank Account Change | ExternalBankAccountChange | Root | N | BankAccountOwner, ExternalBankAccountId |
| External Bank Account Owner | ExternalBankAccountOwner | External Bank Account Change | Y | — |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| ExternalBankAccountApprovalStage | External Bank Account Change | ExtBankAcctChangeHistId | External Bank Account Owner |
| ExternalBankAccountApprovalStage | External Bank Account Owner | AccountOwnerId | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
