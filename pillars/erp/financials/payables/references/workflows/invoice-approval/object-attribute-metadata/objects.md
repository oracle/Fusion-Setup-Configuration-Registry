# Invoice Approval objects

Each row maps a business display name to the exact SRC `FUN_WF_OBJECTS_B.OBJECT_CODE`. Attribute codes belong to `FUN_WF_ATTRIBUTES_B.ATTRIBUTE_CODE` and are qualified by their object. These are metadata codes, not environment-specific numeric row IDs.

| Policy object display names | SRC object display name (exact) | SRC workflow fact alias (exact) | SRC object code | Description |
| --- | --- | --- | --- | --- |
| Invoice Header | Invoice Header | Invoice Header | `InvoiceHeader` | One invoice and its document-wide amount, supplier, requester, currency and business-unit context. |
| Task | Task | Task | `Task` | Workflow-task context. Workflow Submitter identifies the person submitting the approval workflow, not automatically the invoice creator or requester. |
| Purchase Order Header Attributes | Purchase Order Header Attributes | Purchase Order Header Attributes | `APPurchaseOrderHeaderAttributes` | AP wrapper linking the invoice to additional purchase-order header facts; not the purchasing header itself. |
| Cost Center Total | Cost Center Total | Cost Center Total | `CostCenterTotal` | A derived cost-center group within an invoice; its amounts are totals for that group. |
| Invoice Installments | Invoice Installments | Invoice Installments | `InvoiceInstallments` | Payment installments associated with the invoice. Retrieve the target workflow attribute metadata before using installment conditions. |
| Invoice Line; Invoice Lines | Invoice Line | Invoice Line | `InvoiceLine` | One invoice item, service or charge line; amounts and matching conditions apply to that line. |
| Invoice Holds; Invoices Holds | Invoices Holds | Invoice Holds | `InvoicesHolds` | Holds recorded against an invoice, with hold, release and notification context; not an approval decision. |
| Invoice Requester | Invoice Requester | Invoice Requester | `RequesterHCMDetails` | HCM assignment and manager context of the invoice requester; not necessarily the invoice creator. |
| Invoice Creator | Invoice Creator | Invoice Creator | `SubmitterHCMDetails` | HCM assignment and manager context of the invoice creator. Creator is distinct from requester and workflow submitter. |
| Supplier Descriptive Flexfields | Supplier Descriptive Flexfields | Supplier Descriptive Flexfields | `SupplierApP` | Supplier-owned descriptive-flexfield values exposed to Invoice Approval. |
| Supplier Site Descriptive Flexfields | Supplier Site Descriptive Flexfields | Supplier Site Descriptive Flexfields | `SupplierSiteApP` | Supplier-site-owned descriptive-flexfield values exposed to Invoice Approval; qualify by the supplier and site. |
| Invoice Distribution | Invoice Distribution | Invoice Distribution | `InvoiceDistribution` | One accounting allocation of an invoice line; supplies account, cost-center and project conditions. |
| Purchase Order Header Additional Attributes | Purchase Order Header Additional Attributes | Purchase Order Header Additional Attributes | `PoHeadersIntegrationPVOSDO` | Purchasing-owned order-header terms and aggregate matched amount. |
| Purchase Order Line Additional Attributes | Purchase Order Line Additional Attributes | Purchase Order Line Additional Attributes | `PoLinesIntergrationPVOSDO` | Purchasing-owned order-line identity, category and purchase basis. Preserve the seeded spelling of the object code. |
| Purchase Order Schedule Additional Attributes | Purchase Order Schedule Additional Attributes | Purchase Order Schedule Additional Attributes | `PoScheduleIntegrationPVOSDO` | Purchasing-owned schedule or shipment context, including destination, match approval level and matched amount. |
| Project Task | Project Task | Project Task | `ProjectTask` | Project and task context referred to by an invoice distribution, including project and task managers. |
| Project Classification | Project Classification | Project Classification | `ProjectClassification` | A classification category/code and percentage assigned to a project. |
| Project Team Member | Project Team Member | Project Team Member | `ProjectTeamMember` | An effective-dated project team-member assignment and its role, email and user identity. |

SRC object display names and workflow fact aliases are distinct metadata fields. For example, object `InvoicesHolds` has object display name `Invoices Holds`, while Invoice Approval uses fact alias `Invoice Holds`. Qualify condition labels with the workflow fact alias.

Use the five AP attribute files under `attributes/` for invoice header, line, distribution, holds and cost-center totals. Referenced HCM, project, PO and supplier dictionaries are in [dependent objects](../dependent-objects/enterprise-context.md). Invoice Installments is a registered child but is outside this attribute dictionary; load its target metadata only when a policy needs it. The PO-header wrapper contains the list attribute `poHeaderAdditionalAttributes`; it is a relationship, not a policy scalar.

Confirm that the target workflow and template expose each selected object and attribute before conversion.
