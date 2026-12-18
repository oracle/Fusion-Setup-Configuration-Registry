# Exception Invoice Owner template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinApInvoiceExceptionsOwner` |
| Template version | `11.13.24.10.0` |
| Workflow type | `Tagging` |
| SHA-256 | `d5a3a922c7fced5448f81b9ce14dafbaa6ecba7da7c096b117558ee2fd43531a` |

Use [the maintained seed](seeded-templates/ExceptionInvoiceOwnerRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Invoice Header` → `InvoiceHeader`, `Invoice Interface Header` → `InvoiceInterfaceHeader`.

Actions: `Invoice Owner` → `user`.

Stages: `Import Rejections` → `Import Rejections`, `Holds and Approval Rejections` → `Holds and Approval Rejections`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it. The shared flat-action adapter now supports bounded assisted preparation and saved-cell verification using this sheet’s exact action alias, values and column. Broader conditions require separate authoring review and native coverage; do not replace the product outcome with approval routing.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
