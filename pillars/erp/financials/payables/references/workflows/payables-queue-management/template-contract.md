# Payables Queue Management template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinApInvoiceExceptions` |
| Template version | `11.13.24.04.0` |
| Workflow type | `Tagging` |
| SHA-256 | `5422cd99e66472da71b8036677bd0a18e3014752e9f7c13afa551b9de2f6d584` |

Use [the maintained seed](seeded-templates/QueueManagementRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Invoice Header` → `InvoiceHeader`, `Invoice Interface Header` → `InvoiceInterfaceHeader`, `Invoice Line` → `InvoiceLine`, `Invoice Interface Line` → `InvoiceInterfaceLine`, `Invoice Holds` → `InvoicesHolds`, `Invoice Interface Rejection` → `InvoiceInterfaceRejection`, `Advanced Configuration` → `AdvancedConfiguration`.

Actions: `Queue` → `queue`.

Stages: `Import Rejections` → `Import Rejections`, `Holds` → `Holds`, `Approval Rejections` → `Approval Rejections`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it. The shared flat-action adapter now supports bounded assisted preparation and saved-cell verification using this sheet’s exact action alias, values and column. Broader conditions require separate authoring review and native coverage; do not replace the product outcome with approval routing.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
