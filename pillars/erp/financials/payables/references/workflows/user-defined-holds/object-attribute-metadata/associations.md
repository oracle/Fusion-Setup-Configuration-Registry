# User-Defined Holds object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Invoice Header | InvoiceHeader | Root | N | InvoiceId |
| Invoice Line | InvoiceLine | Invoice Header | Y | InvoiceId, LineNumber |
| Invoice Distribution | InvoiceDistribution | Invoice Line | Y | InvoiceDistributionId |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| User Holds | Invoice Header | InvoiceId | Invoice Line |
| User Holds | Invoice Line | InvoiceId,LineNumber | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
