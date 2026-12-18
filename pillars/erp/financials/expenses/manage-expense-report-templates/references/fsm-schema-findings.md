# FSM schema findings

A schema-only export on 2026-09-24 returned release 11.13.26.10.0 and eleven
CSV members plus ASM_SETUP_CSV_METADATA.xml. This is authoring evidence, not
a reusable live baseline. Run `inspect_fsm_schema.py` on each fresh target
export before packaging. Preserve unrelated CSV members byte-for-byte.
The [corporate-card contract](corporate-card-contract.md) defines the
mapping member and receipt columns that the builder may change.

Both child CSVs have these parent-reference columns:

```
EXM_EXPENSE_TEMPLATE.BuName
EXM_EXPENSE_TEMPLATE.Name
EXM_EXPENSE_TYPE.BuName
EXM_EXPENSE_TYPE.TemplateName
EXM_EXPENSE_TYPE.Name
```

`EXM_EXPENSE_TYPE_ITEMIZATION.csv` additionally contains BuName,
ExpTemplateName, Name and audit columns. Its XML node is
`/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow/ExpenseTypeItemize/ExpenseTypeItemizeVORow`.
It has **no Include flag or mapping EndDate**. Include Yes describes an intended
relationship, not a literal CSV flag. Include No/removal and mapping end-dating
must remain blocked until supported import semantics are verified. Do not
silently ignore an entered end date or treat omission as deletion.

`EXM_PROJECT_EXP_TYPE_MAP.csv` additionally contains ClassificationCode,
ProjectUnitName, ExpenditureTypeName, EffectiveStartDate, EffectiveEndDate,
SysEffectiveDate, Name, ExpTemplateName, BuName and audit columns. Its XML node
is `/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow/ProjectExpTypeMap/ProjectExpTypeMapVORow`.
Headers establish structure, not valid ClassificationCode values, date defaults,
or deletion semantics. The legacy v1.2 adapter uses the complete expense-type,
Project Unit and expenditure-type relationship key and obtains the four technical
attributes from matching reference rows in the fresh export. Mapping Edit retains
the existing relationship; changing an identity requires a separate Create.
For the current workbook, the [Projects contract](project-type-contract.md)
covers type-level controls and same-BU reference-backed additions. It
preserves existing exceptions and blocks replace, remove and end-date intent.

The expense-type CSV exposes ItemizationOnlyFlag, so the builder can handle
Itemization Only Type Yes/No. It also exposes Segment1. The current workbook
accepts Expense Type Account as account_number and derives LedgerName from the
BU primary ledger; omitted edit accounts preserve existing values.
The import VO and EO expose Segment1 and the import hook resolves LedgerName
to ChartOfAccountsId (see destination-reference-contract.md).
In a 27.04 FSM test on an existing expense type with a verified account and
primary ledger, a blank Segment1 with the ledger retained failed with
`FND_VS_VAL_REQUIRED` (Account is a required field). The workbook preserves a
blank Edit account cell. Explicit clearing remains unsupported.
The [tax classification contract](tax-classification-contract.md) covers
setting or clearing `TaxClassificationCode` and assigning
`TaxProductCategoryCode` with Required Expense Location.

The template CSV has no default-template field. The 26.10 export records the
BU default as `DFLT_CC_EXP_TEMPLATE_ID` in EXM_ORG_SETTING.csv, with a numeric
SettingValue and a decoded template name. The builder uses this setting to
validate activation. The [corporate-card contract](corporate-card-contract.md)
defines the supported change to the two setting values when switching the BU
default.
Virtual-card association is absent from the observed type CSV;
policy is represented by separate members. The
[expense policy assignment contract](meals-policy-assignment-contract.md)
defines the supported policy relationship changes.

The current builder supports child relationship additions and existing-row
preservation. See `child-mappings.md` for the exact supported contract and
project reference requirements. Removal and itemization end-dating remain
unsupported. Do not ask the implementor for technical keys or substitute an
undeclared UI/REST path when reference evidence is unavailable.

## Remaining import qualification

Row deletion is outside this skill, including removal of templates, expense
types, card mappings, project-unit exceptions, and itemization relationships.
Template and expense-type renames are also outside scope.

Use `inspect_fsm_schema.py --export-zip <zip> --output <report.json>
--qualification-environment <pod>` to review a completed exact-task export.
The report records the release, archive digest, observed headers, member row
counts, and aggregate counts of populated candidate fields without copying
configuration values. Retain the export job receipt to distinguish a requested
template-only export from a current-data export that happens to have zero rows.
A populated export field can identify where to look for a test fixture. Its
presence establishes neither writability nor clear, overwrite, or removal
behavior. Record the baseline and fresh verification exports from the same
target release when qualifying an operation through the governed FSM workflow.

For campaign reconciliation, validate identities on every exported member.
`EXM_ORG_SETTING.csv` exposes `BuName` and `SettingCode`. Those fields are
incomplete and nonunique across the 27.04 current-data export. The task's
[E2E descriptor](../e2e-adapter.json) marks this member as a protected dependency
for the verified description-update scenario. Its import candidate must keep
the member header-only. Reconciliation compares all non-audit columns in the
baseline and verification exports, including duplicate counts. It accepts row
reordering and audit changes, and flags non-audit additions, removals, or edits.
The default-template change workflow continues to resolve the specific BU and
setting code through the corporate-card contract.

The adapter's current evidence covers description updates. The application
workbook still uses its own supported operations, reference checks, and
Data Loader workflow. A ready adapter and matching exports do not establish
import behavior for operations in the table below.

Sparse E2E candidates that update an expense type must include its owning
template row. FSM skips the type row when its parent CSV has only a header,
even when the template already exists in the destination. The adapter includes
each required parent once and preserves its business values unless the
confirmed design explicitly updates that parent.

| Operation | Evidence needed before enabling it |
|---|---|
| Clear a card fallback | On 27.04, FSM request 298626 accepted the blank but export 300105792766127 retained the previous fallback. The current workbook keeps clearing blocked. |
| Assign a virtual-card program | A writable task field or relationship in the target release with verified program resolution. The observed type CSV lacks it. |
| Replace or end-date a project-unit exception | Evidence for an update path for the exception. A replacement that requires deleting a row is outside scope. The technical dates used for reference lookup do not establish an end-date write. |
| End-date itemization | A supported relationship end-date update. The observed itemization CSV exposes no end-date column. |

The 27.04 template export 300105680477431 and current-data export
300105680499796 both lack a virtual-card program field or relationship and an
itemization relationship end date. The current export includes 239
itemization relationships and no populated `TaxProductCategoryCode` values.
The project exception member exposes technical dates, which still require
write and persistence evidence before the skill can use them for end-dating.
