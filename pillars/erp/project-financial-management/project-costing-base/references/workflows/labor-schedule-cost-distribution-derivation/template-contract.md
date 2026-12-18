# Labor Schedule Cost Distribution Derivation template contract

| Identity | Observed value |
| --- | --- |
| Workflow | `PrjPjcLaborDistTxnDrv` |
| Template version | `11.13.25.10.0` |
| Workflow type | `Tagging` |
| SHA-256 | `a3621c8d4068e621fac26fb4d796775331c68b59fc6b1bb00881682bc7f77c2e` |

Use [the maintained seed](seeded-templates/LaborScheduleCostDistributionDerivationRulesTemplate.xlsm) as the source for a new working copy. Template version identifies the workbook; it does not establish the Fusion application release.

## Observed workbook metadata

Facts: `Labor Cost Distribution` → `LaborScheduleCostDistribution`, `Person Assignment` → `PersonAssignment`.

Actions: `Expenditure Type Name` → `hold`.

Stages: `Rules` → `Rules`.

Use [product semantics](policy-interpretation.md) for action meanings, scope, feature restrictions and unresolved bindings. Match object codes and exact spreadsheet labels against this workbook. Do not infer a database or runtime mapping from a similar label.

## Shared execution boundary

Reuse `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet` for selection, template copies, preparation and the authorized upload/ESS flow. This onboarding performed archive and metadata inspection only. No macros, Fusion calls or transaction tests were run. Native validator/readback support remains bounded; importing a template does not expand it. The shared flat-action adapter now supports bounded assisted preparation and saved-cell verification using this sheet’s exact action alias, values and column. Broader conditions require separate authoring review and native coverage; do not replace the product outcome with approval routing.

Additional workbooks under `sample-templates/` are product review/test fixtures, not maintained blank seeds or customer policy defaults.
