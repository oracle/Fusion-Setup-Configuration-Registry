# Corporate Card Expense Types Mapping Input Validation

Scope: EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING. See ../references/evidence-boundaries.md.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Intake | Read exact workbook headers and literal values using scripts/workbook_intake.py. Require matching environment, explicit Create/Update, BU, template and card code. Reject formulas, external content, numeric identifiers, duplicate targets and unexpected populated cells. Preserve cell provenance | Every populated row | |
| Create | Require mapped expense type Name. Do not switch Create to Update | Create | |
| Ownership | Only EXM_CARD_EXP_TYPE_MAP is writable. BU/template/card code are immutable keys; Name, AutomaticItemizationFlag and qualified Name1 are business fields. Protect audit fields and all nine dependency entities | Every operation | |
| Flag | Accept Y/N when supplied; do not infer a default | AutomaticItemizationFlag supplied | |
| Effective values | Merge supplied values over the exact baseline. Automatic itemization Y requires nonblank Name1 | Every operation | |
| Disabled default change | Changed Name1 with effective flag other than Y remains evidence_unresolved: importer resolves that alias only for Y. Keeping the existing default is distinct from changing it | Name1 changed | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.INPUT | step | 10 | validate_input | success->CCETM.DEPENDENCIES | none | stop | Validate captured workbook records and exact task identity |
