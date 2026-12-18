# User-Defined Holds template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `FinApUserHolds` |
| Template version | `11.13.24.07.0` |
| Workflow type | `Tagging` |
| SHA-256 | `fe09912590a37c34d6715c6cf52bfe320309fc4ea4829a987e82c8490882cac8` |

Use [the maintained seed](seeded-templates/UserDefinedHoldsRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Invoice Header` → `InvoiceHeader`, `Invoice Line` → `InvoiceLine`, `Advanced Configuration` → `AdvancedConfiguration`.

Actions: `Hold` → `hold`, `Release Manual Holds` → `releaseManualHolds`.

Stages: `User-Defined Holds` → `User Holds`, `Settings` → `Settings`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it. The shared flat-action adapter now supports bounded assisted preparation and saved-cell verification using this sheet’s exact action alias, values and column. Broader conditions require separate authoring review and native coverage; do not replace the product outcome with approval routing.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
