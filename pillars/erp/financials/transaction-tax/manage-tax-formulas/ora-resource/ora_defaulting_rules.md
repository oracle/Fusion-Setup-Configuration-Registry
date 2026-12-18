# Formula defaulting

Source: unsaved create forms inspected on 2026-11-25, reconciled with live
standard lookup meanings. These are explicit FSCR candidate-preparation defaults
for blank create inputs. They are not claims that FSM defaults an omitted CSV
cell identically. Serialize the resolved candidate value and record its source.
Never apply create defaults to a partial update. The completed native export
confirms Y/N for these populated mapped flags and enforcement. Packing charge
exports are predominantly blank and contain Y, but no N; do not serialize an
unobserved false mapping for that field without target-supported evidence.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| TaxableBasisTypeCode | LINE_AMOUNT | Create taxable basis formula; input omitted; current target code is verified | No | resolve_taxable_basis_code |
| CashDiscountApplFlag, TradingDiscountApplFlag | N | Create line-amount formula; mapped option is omitted and applicable | No | |
| TransportChargeApplFlag, InsuranceChargeApplFlag, OtherChargeApplFlag | N | Create line-amount formula; mapped charge option is omitted and applicable | No | |
| EnforceCompoundingFlag | N | Create compounding row; omitted; exact Y/N serialization verified | No | |
| CompoundingTypeCode | ADD | Create tax calculation compounding row; omitted; target Add code verified | No | resolve_compounding_type_code |

For ordinary special-adjustment taxable-basis imports, the seven flags listed
in `ora_input_validation.md` require explicit native Y/N values. The observed
JBO-27014 failure establishes requiredness, not an importer default or universal
No policy. Resolve intended values before preview. A scoped correction may
explicitly select N for no discounts/charges, retaining its authorization and
field-level change receipt. Preserve supported Y values and update baselines;
never apply the Line Amount defaults simply because these attributes exist.

Do not default owner, formula code/name, start date, regime, tax, EnabledFlag,
RecordTypeCode, target IDs, language, or provenance from the UI screenshot.
The create form displays today's application date; require the business's
explicit start date. Regime prefill comes from selected task scope. Leave an
optional omitted end date and modifier blank on create. Disabled controls and
unseen fields have no inferred writable defaults. On update, retain all
baseline values outside the explicitly approved change set.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.DEFAULTS | step | 7 | apply_default | valid->MTF.DESIGN;invalid->MTF.ERROR | MTF.DEPENDENCIES | stop | Apply only applicable blank-create defaults after live code verification; preserve all explicit supported values and update baseline values |
