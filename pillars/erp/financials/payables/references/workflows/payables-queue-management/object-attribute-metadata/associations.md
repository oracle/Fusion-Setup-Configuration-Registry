# Payables Queue Management object relationships

Use these parent/child bindings when interpreting repeated objects. A root is not automatically the rule stage collection; use the workflow stage and product evaluation relationship below.

| Object / alias | Object code | Parent alias | Repeating | Collection keys |
| --- | --- | --- | --- | --- |
| Invoice Interface Rejection | InvoiceInterfaceRejection | Root | N | ParentTable, ParentId, LoadRequestId, RejectLookupCode |
| Invoice Holds | InvoicesHolds | Root | N | HoldId |
| Invoice Header | InvoiceHeader | Invoice Holds | N | InvoiceId |
| Invoice Interface Header | InvoiceInterfaceHeader | Invoice Interface Rejection | N | InvoiceId, LoadRequestId |
| Invoice Interface Line | InvoiceInterfaceLine | Invoice Interface Rejection | Y | InvoiceLineId |
| Invoice Line | InvoiceLine | Invoice Holds | Y | InvoiceId, LineNumber |
| Invoice Distribution | InvoiceDistribution | Invoice Line | Y | InvoiceDistributionId |

## Product evaluation relationships

| Stage | Object | Identity key | Child object |
| --- | --- | --- | --- |
| Holds | Invoice Holds | HoldId | Invoice Header |
| Holds | Invoice Header | InvoiceId | Invoice Line |
| Holds | Invoice Line | InvoiceId,LineNumber | — |
| Approval Rejections | Invoice Header | InvoiceId | Invoice Line |
| Approval Rejections | Invoice Line | InvoiceId,LineNumber | — |
| Import Rejections | Invoice Interface Rejection | ParentId,LoadRequestId,ParentTable,RejectLookupCode | Invoice Interface Header |
| Import Rejections | Invoice Interface Header | InvoiceId,LoadRequestId | Invoice Interface Line |
| Import Rejections | Invoice Interface Line | InvoiceLineId,LoadRequestId | — |

Do not join objects by similar display labels. Preserve the supplied parent relationship, effective dates and transaction/run identifiers. Objects absent from the workbook fact list are not selectable conditions merely because they are registered.
