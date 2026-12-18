# Manage Tax Formulas template evidence

## Verified export facts

The 2026-11-25 template export for ORA_ZX_MANAGE_TAX_FORMULAS contained 18
header-only CSV files and ASM_SETUP_CSV_METADATA.xml. The original ZIP and
extracted files remain in the originating project's exports directory; this
reference stores a reusable structural description only.

The XML reports ProcessStatus=COMPLETED and ProcessRelease=11.13.27.04.0.
The process release is an opaque source version, not evidence that public 26D
documentation exactly matches the exporting environment. Validate completion against the selected export receipt and package metadata.

The [machine-readable contract](template-contract.json) preserves CSV header
order and XML attribute types for formula headers, compounding details, and
translations. XML attribute order differs from CSV order: join types by name.
Each child inherits the six dotted parent-key columns from the formula header.

| Object | XML node | NodeSequence |
|---|---|---|
| Formula | /TaxFormulaVO/TaxFormulaVORow | 1 |
| Translation | /TaxFormulaVO/TaxFormulaVORow/TaxFormulaTranslation/TaxFormulaTranslationVORow | 1 |
| Compounding detail | /TaxFormulaVO/TaxFormulaVORow/TaxFormulaDetail/TaxFormulaDetailVORow | 2 |
| Quick rule | /TaxFormulaVO/TaxFormulaVORow/TaxQuickRule/TaxQuickRuleVORow | 4 |

NodeSequence describes exported XML metadata. It is not a certified loader
call order or permission to submit each CSV as a separate task.

## Fields to map

| Area | Exact exported columns to review |
|---|---|
| Formula identity | FormulaCode, FormulaName, FormulaDescription, FormulaTypeCode |
| Scope and ownership | TaxRegimeCode, Tax, ContentOwnerPartyTypeCode, ContentOwnerPartyNumber, LegalEntityIdentifier, BuName, PartyName, PartyType, ContentOwnerPartyId, EnterpriseId |
| Dates and enabled status | EffectiveFrom, EffectiveTo, EnabledFlag |
| Basis and adjustments | TaxableBasisTypeCode, BaseRateModifier, CashDiscountApplFlag, VolumeDiscountApplFlag, TradingDiscountApplFlag |
| Additional controls | RegimeTypeFlag, ApplyUnitPrcThrshldFlag, ApplyTxbsValAddFlag, and the exported charge-applicability flags |
| Compounding children | CompoundingTax, CompoundingTaxRegimeCode, CompoundingTypeCode, CompoundingPrecedence, EnforceCompoundingFlag |
| Translation children | Language, SourceLang, FormulaName, FormulaDescription |

These names are evidence of available columns, not permission to write every
field. Internal IDs, audit fields, program fields, and new controls need an
explicit target-supported mapping. Distinguish business ownership from import
encoding; follow the parent rule for mapped FIRST_PARTY legal-entity carriers.

## Public product documentation

The repository's Financials product-guidance entry points to 26C. Public 26D
documentation was verified on 2026-11-25 using the
[Financials books page](https://docs.oracle.com/en/cloud/saas/financials/26d/books.html)
and [Implementing Tax contents](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/toc.htm).
The current [Tax Formulas](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/tax-formulas.html)
page describes both formula categories and conditional basis choices. Cash
discount applicability is Receivables-specific; an enforced missing compounded
tax makes the formula tax inapplicable.

- [Taxable basis examples](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/examples-of-taxable-basis-tax-formula.html)
  distinguish assessable value, line amount, prior tax, and quantity as business
  basis choices. Exact code mappings are independently verified in [lookup-codes.json](lookup-codes.json).
- [Tax calculation example](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/example-of-tax-calculation-tax-formula.html)
  illustrates adding another tax to a calculated tax amount. This establishes
  a business example, not the CompoundingTypeCode enumeration.

Release-specific or country-specific controls require current documentation and
target feature evidence before they become executable rules.

## Synthetic verification examples

These newly constructed examples are arithmetic acceptance targets, not import
fixtures or proof of target behavior. Use separate synthetic regimes/taxes and
an explicitly routed test once all applicable setup is present.

| Scenario | Inputs | Expected result |
|---|---|---|
| Assessable-value basis | Line 200; assessable value 300; rate 10% | Basis 300; tax 30 |
| Prior-tax basis | Line 200; first tax 10%; second tax 5% on first tax | First tax 20; second basis 20; second tax 1 |
| Quantity basis | Quantity 12; tax per unit 2 | Basis quantity 12; tax 24 |
| Tax amount compounding | Line 200; first tax 10%; second tax 5% plus first tax | First tax 20; second tax 30 |

## Create-form observations

Read-only UI research on 2026-11-25 inspected unsaved taxable basis and
calculation drafts. All drafts and transient compounding rows were discarded.
These observations establish UI behavior, not an importer default contract.

| Field or context | Observed requirement/default | Preparation policy |
|---|---|---|
| Configuration owner, code, name, start date | Required for both create categories | Explicit business values and verified owner encoding |
| Formula code / name | Maximum lengths 30 / 80 | Validate before preview |
| Regime | Required for calculation create; optional in observed taxable basis create | Verify supplied scope; never infer from task prefill |
| Tax | Optional; initially disabled pending owner resolution | Verify if supplied |
| Start / end date | Start displays current application date; end blank | Require explicit start; UI m/d/yy does not establish CSV format |
| Taxable basis | Line amount selected | Explicit LINE_AMOUNT candidate default only when applicable |
| Calculation compounding rule | Add selected in a new child | Explicit ADD candidate default |
| Compounding regime and tax | Both starred when a child is added | Require exact verified references |
| Enforcement, six visible charge/discount choices | Unchecked | Explicit false intent only for mapped applicable create fields; use only confirmed serialization |
| Modifier | Blank | No invented zero default |
| Disabled controls and unseen provenance/status fields | No writable default established | Preserve baseline or require supported create mapping |

For ordinary Prior Tax taxable basis formulas, there is no independent Add rule
business control in the evidenced UI. The calculation-row Add default above
does not apply to that basis. Preserve supplied native values, but do not turn
a native ADD cell into a mandatory business verification gate. See
[compounding rule applicability](direct-verification.md#compounding-rule-applicability)
for the product references, observed column evidence and separate raw-code scope.

The seeded STANDARD_TC view can show a blank regime although calculation
create requires one. Seeded legacy content does not waive current create
requirements. QUANTITY exists in the live basis lookup but was absent from the
observed create dropdown; membership alone is insufficient for applicability.
The subtract code is exactly SUBSTRACT, despite its unusual spelling.

## Update semantics and remaining candidate gates

Oracle's [26D FSM merge documentation](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html)
describes creating absent records, updating changed attributes on matched
records, leaving unchanged records alone, and retaining target records omitted
from the package. This does not disclose formula-specific matching or every
mutable field.

FSCR therefore requires a completed current baseline, an unambiguous selected
header and children, and an explicit change set. Overlay changes on preserved
baseline values. Do not treat blank CSV cells as PATCH omissions. Protect the
six exported linkage fields from ordinary update as a conservative FSCR policy,
not a claim that Oracle makes them immutable. Identity changes, clearing fields,
and child removal require additional supported semantics before submission.

The compiled task graph checks evidence and routes a resolved candidate to core
preview. It does not create an independent live-write route. Still required per
candidate: source-backed
RecordTypeCode and EnabledFlag, same-target owner/regime/tax receipts, exact
privileges, approved immutable package, core preview, and declared readback.
Unobserved fields have no inferred defaults. A native calculation-formula create
and saved-export comparison subsequently succeeded on 2026-11-26 for one
ordinary GCO single-Add/enforcement-No case. This is limited setup coverage, not
a transaction calculation test or full formula certification. Requested
post-load checks now follow [direct verification](direct-verification.md);
a new export is not the default.

## Completed populated-export cross-check

The authorized data export completed on 2026-11-25. Its archive and extracted
customer rows remain solely in the originating project's untracked exports.
All three primary CSV headers match the template contract. Formula dates use
yyyy/MM/dd; populated mapped boolean flags and enforcement use Y/N, with blank
retained as a separate value. RegimeTypeFlag is a coded classification, not a
boolean. PackingChargeApplFlag contains blank and Y without a false example, so
its unchecked UI state alone is insufficient for a serialized N default.

The package includes related-rule data and formula categories outside this
skill's two-category scope. Some stored provenance and compounding spellings
are absent from the current live lookup lists. Original data is preserved;
selected ordinary candidates require field-level correction consent and a new
validated candidate. Withholding rows are classified separately. Never replace a stored
legacy code merely because a current lookup uses another spelling. A baseline
record outside the selected candidate does not block unrelated valid formulas.

Native metadata reports COMPLETED, but ProcessId is a placeholder -999. The
client's bound process receipt supplies job identity; the metadata placeholder
must not be treated as a second job or used for polling.

## Legacy review and scope correction

Row-level review cross-checked each child against its full parent tuple and
RegimeTypeFlag before applying ordinary lookup rules. The stored SUBTRACT
children belong to W compounding groups. This establishes a scope distinction,
not an alias to ordinary SUBSTRACT or proof of a valid withholding import.
W taxable-basis rows also need the withholding contract; category alone is an
insufficient scope filter.

Oracle's [26D withholding feature topic](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/reporting-only-taxes-and-calculation-formulas-in-withholding.html)
describes expanded withholding basis/calculation and compounding behavior.
The [26D configuration overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/define-tax-configuration-setup-for-withholding-tax.html)
still describes older limitations. These same-release pages disagree; neither
supplies the internal group-code import mapping. Do not resolve that conflict
by treating W records as ordinary formulas or declaring them invalid.

The separate [source-backed withholding Line Amount contract](withholding-line-amount-create.md)
covers one narrow W/GCO create shape. Withholding groups and compounding remain
outside that contract; no general WHT formula/compounding mapping is certified.
See the [operation contract](import-contract.md) for the resolved ordinary path,
local-correction consent and remaining boundaries.
