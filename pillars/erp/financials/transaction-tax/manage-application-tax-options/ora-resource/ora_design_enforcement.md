# Design Enforcement

Source IDs resolve in ../references/source-register.json.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Classify request | Create-only: skip an existing key without change; reject every update/delete/end-date/rollback request |
| 2 | Preserve business state | Only requested rows/fields change; retain blanks, unrelated fields and original metadata |
| 3 | Build and independently validate | Task adapter plus semantic validator, deterministic candidate, source hashes and required receipts |
| 4 | Review immutable preview | List exact old/new values, defaults, skips, unresolved fields and target environment |
| 5 | Execute through current framework | Active Run Book and core.data-loader only; existing authorization applies within exact scope; preview changes need renewed approval |
| 6 | Verify persistence | Same process polling then fresh exact-task export; compare each requirement and preserved baseline |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every candidate | Error | resolve_existing_options | Existence unknown or multiple matches | Resolve exact current state; do not infer absence from failed export | No guessed fix |
| Create-if-absent | Skip | resolve_existing_options | Exact key already exists | Report SKIPPED_EXISTING and no modification; no Data Loader if all skipped | No update substitution |
| Update/delete/end-date/rollback | Error |  | Any such requested action | Explain create-only scope; no candidate or execution | No operation substitution |
| Hierarchy | Error | resolve_hierarchy | Gaps, duplicates, wrong application lookup or excluded account source | Use verified canonical lookup codes | No automatic reorder |
| Classification | Error | resolve_classification | Required classification missing; reference unresolved; requested irrelevant value will be cleared | Explain source-backed clearing before preview; remove only with explicit intent | No silent clear |
| Source mismatch | Error |  | Task/member/header/type/node sequence mismatch; release compatibility unverified | Refresh bound export and template/report | No hand-edited metadata |
| Live execution | Error |  | Candidate approval absent, readiness unresolved or earlier attempt uncertain | Prepare concrete preview; reconcile original attempt before retry | No automatic replay |
| Delete/end date | Error |  | No supported package contract | Report unavailable in this route; separate evidence needed | No invented operation |

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_APPLICATION_TAX_OPTIONS::AllowTaxRoundingOvrdFlag, ZX_APPLICATION_TAX_OPTIONS::ApplicationShortName, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier1Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier2Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier3Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier4Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier5Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier6Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier7Code, ZX_APPLICATION_TAX_OPTIONS::EnterpriseId, ZX_APPLICATION_TAX_OPTIONS::EntityCode, ZX_APPLICATION_TAX_OPTIONS::EventClassCode, ZX_APPLICATION_TAX_OPTIONS::HomeCountryDefaultFlag, ZX_APPLICATION_TAX_OPTIONS::InclusiveTaxUsedFlag, ZX_APPLICATION_TAX_OPTIONS::Name, ZX_APPLICATION_TAX_OPTIONS::RecordTypeCode, ZX_APPLICATION_TAX_OPTIONS::SalesTaxGeocode, ZX_APPLICATION_TAX_OPTIONS::TaxAllowCompoundFlag, ZX_APPLICATION_TAX_OPTIONS::TaxClassificationCode, ZX_APPLICATION_TAX_OPTIONS::TaxCurrencyCode, ZX_APPLICATION_TAX_OPTIONS::TaxMethodCode, ZX_APPLICATION_TAX_OPTIONS::TaxMinimumAccountableUnit, ZX_APPLICATION_TAX_OPTIONS::TaxPrecision, ZX_APPLICATION_TAX_OPTIONS::TaxRoundingRule, ZX_APPLICATION_TAX_OPTIONS::TaxUseCustomerExemptFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseLocExcRateFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseProductExemptFlag, ZX_APPLICATION_TAX_OPTIONS::UseTaxClassificationFlag, ZX_APPLICATION_TAX_OPTIONS::WhtTaxFlag -->

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_existing_options | Create-if-absent | Exact target state | ora_reference_lookups.md |
| resolve_hierarchy | Hierarchy supplied | Canonical eligible codes | ora_reference_lookups.md |
| resolve_classification | Classification supplied or required | Application and BU eligible classification | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ATO.DESIGN | decision | 5 | design_enforcement | valid->ATO.GATE;blocked->ATO.BLOCKED | ATO.DEFAULTS | stop | Before immutable preview |
