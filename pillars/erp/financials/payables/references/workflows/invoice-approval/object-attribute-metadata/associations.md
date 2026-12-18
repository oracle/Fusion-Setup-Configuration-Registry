# Invoice Approval object associations

The following parent-child links and repeating flags apply to `FinApInvoiceApproval`. A repeating flag describes the SRC fact; it does not establish a database join or guarantee a populated collection.

| Parent SRC object | Child SRC object | SRC child multiplicity | Seed collection keys |
| --- | --- | --- | --- |
| `InvoiceHeader` | `APPurchaseOrderHeaderAttributes` | Repeating | Not specified in seed |
| `InvoiceHeader` | `CostCenterTotal` | Repeating | Not specified in seed |
| `InvoiceHeader` | `InvoiceInstallments` | Repeating | Not specified in seed |
| `InvoiceHeader` | `InvoiceLine` | Repeating | InvoiceId, LineNumber |
| `InvoiceHeader` | `InvoicesHolds` | Repeating | Not specified in seed |
| `InvoiceHeader` | `RequesterHCMDetails` | Repeating | Not specified in seed |
| `InvoiceHeader` | `SubmitterHCMDetails` | Single | Not specified in seed |
| `InvoiceHeader` | `SupplierApP` | Repeating | Not specified in seed |
| `InvoiceHeader` | `SupplierSiteApP` | Repeating | Not specified in seed |
| `InvoiceLine` | `InvoiceDistribution` | Repeating | InvoiceDistributionId |
| `APPurchaseOrderHeaderAttributes` | `PoHeadersIntegrationPVOSDO` | Repeating | Not specified in seed |
| `InvoiceLine` | `PoLinesIntergrationPVOSDO` | Repeating | Not specified in seed |
| `InvoiceLine` | `PoScheduleIntegrationPVOSDO` | Repeating | Not specified in seed |
| `InvoiceDistribution` | `ProjectTask` | Repeating | Not specified in seed |
| `ProjectTask` | `ProjectClassification` | Repeating | Not specified in seed |
| `ProjectTask` | `ProjectTeamMember` | Repeating | Not specified in seed |

`InvoiceHeader` is the business root, keyed by `InvoiceId`. `Task` is separate workflow context. For a line, retain both `InvoiceId` and `LineNumber`; for a distribution retain its parent line and `InvoiceDistributionId`.

When two predicates describe the same line or distribution, keep them correlated to that child. Specify whether the policy means any child, every child or only a filtered subset; clarify empty-set behavior. Sum each allocation once. Never repeat an invoice amount per line or a line amount per distribution. Cost-center totals remain scoped to the invoice, account context, currency and selected allocations.
