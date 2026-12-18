# Formula input validation

Sources: the current task's exported CSV/XML contract and unsaved Transaction
Tax create forms inspected on 2026-11-25. UI requirements are recorded separately
from import identity and FSCR preparation requirements. Do not infer requiredness
for other columns from their presence in the template.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Formula category | FormulaTypeCode or exact category label | Stop | Select taxable basis or tax calculation and resolve its actual code | Every candidate | resolve_formula_type_code |
| Formula identity | FormulaCode, FormulaName, EffectiveFrom | Stop before preview | Collect the exact code, name and start date; code is at most 30 characters, name at most 80 | Create; preserve baseline values on update | |
| Configuration owner | Explicit business owner and verified target import encoding | Stop | Obtain the same-target parent identity receipt; an unchanged existing GCO provenance-only update may instead use the exact completed-baseline evidence defined in references/import-contract.md; never infer a new owner | Every candidate | |
| Calculation regime | TaxRegimeCode | Stop | Supply and verify the intended regime; the UI scope's prefill is not a default | FormulaTypeCode=TAX_CALCULATION create | |
| Basis choice | TaxableBasisTypeCode or exact basis meaning | Apply only the documented blank-create default | Resolve the target code and check applicability | FormulaTypeCode=TAXABLE_BASIS | resolve_taxable_basis_code |
| Calculation compounding details | At least one linked ORA_ZX_TAX_FORMULA_DET row with supported regime/tax and compounding values | Stop before preview | Obtain intended compounding details; never invent a tax reference. The live importer returned ZX_FORMULA_COMPND_DET when an existing calculation header was imported without details, even for provenance-only update | Every imported TAX_CALCULATION header, create or update | |
| Formula header regime when compounding | Header TaxRegimeCode, distinct from CompoundingTaxRegimeCode | Stop before preview | The live importer returned ZX_FORMULA_TAX_REGIME_REQUIRED for a calculation update with child details and a blank header regime. Require a header regime for an ordinary candidate carrying details. If the existing header is unscoped, do not auto-fill this identity/linkage field; resolve the supported scope-change contract and obtain explicit approval | Any ordinary imported header with compounding details; conservative preparation guard based on observed calculation import | |
| Compounding reference | CompoundingTaxRegimeCode, CompoundingTax, complete six-column parent tuple | Stop | Require both starred child fields and matching parent; verify exact referenced tax through parent identity workflow | Each requested compounding row | |
| Enabled status and record provenance | Explicit EnabledFlag and source-backed RecordTypeCode | Stop | Preserve an existing exported value for updates; obtain explicit supported create values rather than assuming an unseen UI default | Every import row where these fields apply | |
| Special-adjustment native header flags | Explicit Y/N for CashDiscountApplFlag, VolumeDiscountApplFlag, TradingDiscountApplFlag, TransportChargeApplFlag, TransferChargeApplFlag, InsuranceChargeApplFlag, OtherChargeApplFlag | Stop before preview on any blank or non-native value | Native import on 2026-11-26 rejected all seven blanks with JBO-27014. Validate with scripts/review_formula_export.py::invalid_special_adjustment_flags; this pure helper also accepts captured header dictionaries. Preserve explicit values and full update baselines; resolve missing create intent rather than inventing defaults | Ordinary I / TAXABLE_BASIS / LINE_AMOUNT_WITH_ADJUSTMENT native import; no exemption inferred from hidden controls | |
| Narrow withholding source-backed create | Completed source hash, exactly selected W/GCO/TAXABLE_BASIS/LINE_AMOUNT header with no details, explicit new identity/dates and unchanged business values | Stop outside this scope | Apply references/withholding-line-amount-create.md and scripts/review_withholding_candidate.py; preserve W classification and source values, clear creation audit attributes, require current W regime/owner/Tax/source-visibility/absence evidence | Explicitly selected custom W Line Amount create with no compounding only; other W cases remain deferred | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Date intent | Require an explicit start date for create; end date is optional and cannot precede start. The completed native export uses yyyy/MM/dd for EffectiveFrom/EffectiveTo; validate actual calendar dates and reconfirm current target template/loader compatibility, not UI locale formatting | Header rows | |
| Flags | Map explicit true/false or checked/unchecked intent to verified Y/N serialization; preserve existing update values. Do not convert blank to false on update | Mapped flag columns | |
| Native versus UI requiredness | The seven special-adjustment header flags are mandatory import attributes even when the UI does not expose corresponding controls. Reject blanks before preview; a hidden control does not establish importer optionality or a saved false value | Ordinary special-adjustment taxable-basis imports | |
| Formula category | Accept only one unique active target code; category is part of operation intent even though it is not repeated in the six dotted child keys | Every header | resolve_formula_type_code |
| Basis and compounding | Determine category/basis/feature applicability before requiring a rule. Ordinary Prior Tax has no independent Add business control; do not collect/default ADD solely from CSV column presence. Validate any supplied native code without rewriting it. Tax calculation, special adjustment and withholding rules need their own applicable contracts; code membership alone does not prove applicability | Supplied or defaulted codes; see references/direct-verification.md for business versus raw-field verification | |
| Numeric adjustment | Require a finite numeric BaseRateModifier when supplied; do not invent a positive-only restriction or a default zero | BaseRateModifier supplied | |
| Package structure | Current target member inventory and headers remain authoritative; reject unsafe paths, entity declarations, duplicate headers, unequal CSV widths, and orphan or ambiguous child tuples | Native FSM ZIP | |
| Related rules | Reject accidental populated quick-rule/default/result members from formula-only scope. Preserve source package separately; require their owning workflow or an explicit reviewed candidate selection | Related CSVs contain rows | |
| Legacy and out-of-scope rows | First select RegimeTypeFlag=I, then TAXABLE_BASIS or TAX_CALCULATION. Classify all W records separately, including W taxable-basis rows; W group categories and SUBTRACT children are not ordinary-code anomalies. Do not silently omit requested withholding scope | Selected formula headers and children | |
| Record provenance | Preserve exported provenance; a lookup-valid USER_DEFINED value exists but no importer default is inferred. A local USER_DEFIEND to USER_DEFINED correction requires exact field-level consent, source hash and selected CSV records; never extend another task's forced-provenance policy to formulas | Selected import rows | |
| Audit and target IDs | Do not manufacture audit values, process metadata, ContentOwnerPartyId, or EnterpriseId; use verified importer/owner mapping | Candidate preparation | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.INPUT | step | 1 | validate_input | valid->MTF.FORMULA_CODES;invalid->MTF.ERROR | none | stop | Validate explicit create/update intent and required input groups; defer only declared code resolution and defaults to their nodes |
