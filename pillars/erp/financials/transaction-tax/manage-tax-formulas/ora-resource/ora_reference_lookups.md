# Formula reference lookups

Source: live standard lookup GETs verified on 2026-11-25; public Oracle 26D
standard-lookup contract. Use core.fusion-api.apps-common.lookups and the
shared standard Fusion REST client with explicit target properties, standard
scope, managed external token cache, and REST-Framework-Version: 9. Set the fields query parameter to Requested Fields for each request. These
operations are read-only. Follow pagination until hasMore=false; never treat a
403 or an incomplete page as an absent code. Retain sanitized receipts in the
selected project. Lookup meanings map to codes; HTML option indexes never do.

## Live Lookups

| Rule ID | Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|---|
| MTF.FORMULA_CODES | resolve_formula_type_code | Every import preflight | FormulaTypeCode or exact formula-category meaning; selected target | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ZX_FORMULA_TYPES/child/lookupCodes?onlyData=true&limit=100 | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Exact code or unique exact meaning; enabled and active on the operation date; complete pagination | Verified FormulaTypeCode and evidence | Stop with exact field and target; never guess a code |
| MTF.BASIS_CODES | resolve_taxable_basis_code | Taxable basis formula; skip for tax calculation formulas | TaxableBasisTypeCode or exact basis meaning; selected target | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ZX_TAXABLE_BASIS_TYPES/child/lookupCodes?onlyData=true&limit=100 | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Exact active code or unique exact meaning; compare applicability separately | Verified TaxableBasisTypeCode and evidence | Stop on absent, inactive, ambiguous, or incomplete evidence |
| MTF.COMPOUND_CODES | resolve_compounding_type_code | Compounding detail requested; skip when no children | CompoundingTypeCode or exact rule meaning; selected target | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ZX_COMPOUNDING_TYPES/child/lookupCodes?onlyData=true&limit=100 | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Exact active code or unique exact meaning; preserve SUBSTRACT as the code for Subtract; validate formula applicability separately | Verified CompoundingTypeCode and evidence | Stop on unsupported or ambiguous value; do not correct SUBSTRACT to SUBTRACT |
| MTF.RECORD_CODES | resolve_formula_record_type | Every candidate with mapped RecordTypeCode | Explicit source-backed RecordTypeCode; selected target | GET /fscmRestApi/resources/11.13.18.05/standardLookups/ZX_RECORD_TYPE/child/lookupCodes?onlyData=true&limit=100 | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Exact enabled code active on operation date; complete pagination; membership does not establish a default | Verified record provenance code and evidence | Block affected candidate on unknown legacy spelling; do not normalize or infer default |


## Lookup Execution Rules

The separate source-backed W Line Amount create branch uses the exact
TAXABLE_BASIS, LINE_AMOUNT and USER_DEFINED values present in its selected
native W source, refreshed through the declared lookups above. It does not
apply those code lists to migrated W groups or alias W compounding operations.
See references/withholding-line-amount-create.md relative to the task root.

| Situation | What Happens |
|---|---|
| Absent optional basis or child rows | Skip only the inapplicable lookup; record why |
| Lookup code exists but UI context filters it | Code membership alone does not prove applicability; require matching formula/rate/feature evidence |
| Ordinary Prior Tax without an independent rule control | Do not require an Add business input or invent a default. Validate a supplied native CompoundingTypeCode if present and preserve it; a raw serialized cell and a configurable business control are separate concerns. Use the direct-verification applicability rule for post-load checks |
| Rejected cached token | Follow core authentication once for the safe GET; preserve target and scope |
| Missing privilege or malformed response | Stop before preview; never try another environment or a raw fallback client |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.FORMULA_CODES | step | 2 | reference_lookup | valid->MTF.BASIS_CODES;invalid->MTF.ERROR | MTF.INPUT | stop | Resolve the exact formula category using resolve_formula_type_code |
| MTF.BASIS_CODES | step | 3 | reference_lookup | valid->MTF.COMPOUND_CODES;not_applicable->MTF.COMPOUND_CODES;invalid->MTF.ERROR | MTF.FORMULA_CODES | stop | Run resolve_taxable_basis_code for taxable basis formulas; otherwise record not_applicable |
| MTF.COMPOUND_CODES | step | 4 | reference_lookup | valid->MTF.RECORD_CODES;not_applicable->MTF.RECORD_CODES;invalid->MTF.ERROR | MTF.BASIS_CODES | stop | Run resolve_compounding_type_code when detail rows are requested; otherwise record not_applicable |
| MTF.RECORD_CODES | step | 5 | reference_lookup | valid->MTF.DEPENDENCIES;invalid->MTF.ERROR | MTF.COMPOUND_CODES | stop | Verify explicit source-backed provenance using resolve_formula_record_type; do not manufacture a default |

## Post-load direct record verification

For requested saved-record checks, use [the direct verification procedure](../references/direct-verification.md). Determine rule applicability before requiredness; ordinary Prior Tax has no independent Add business control. Keep a preserved native ADD cell separate from business-setting verification and never infer its stored value. The target advertises taxFormulasView, taxFormulaCompoundingDetailsView and taxFormulaTranslationsView, but the inspected projections do not establish all required identity, basis and compounding fields. Do not use a broad scan or guess missing fields. Report the missing API projection/filter as a capability gap when no complete API contract is available; do not automatically use browser sign-in or UI inspection. The declared assisted UI procedure requires explicit user selection. Record observed values and completeness, compare them with the immutable candidate, and keep missing applicable fields unverified. A post-load check does not trigger a new data export. This separate read workflow does not add a node to the pre-import graph.
