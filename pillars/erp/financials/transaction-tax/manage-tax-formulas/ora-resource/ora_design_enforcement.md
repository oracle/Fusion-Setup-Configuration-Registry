# Formula import design gates

Source: exported parent/child contract, observed UI, and Oracle 26D FSM update
rules. The exact-tuple and field-preservation rules below are conservative FSCR
preparation policy; they do not assert undocumented Oracle update restrictions.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Update | Error | | No complete current baseline or not exactly one selected record | Refresh the task data baseline and resolve the exact six-key tuple plus formula category | No |
| Update | Error | | Request changes FormulaCode, EffectiveFrom, EnabledFlag, TaxRegimeCode, or configuration-owner key carriers under ordinary update | Keep exported linkage identity unchanged; treat a key change as a separate explicitly designed operation | No |
| Update | Error | | Candidate blanks or defaults an unchanged baseline field | Overlay only the explicit approved change set on the exact baseline; no defaulting or unrelated changes. The provenance-only path in references/import-contract.md permits only the named RecordTypeCode correction | Yes, before a new preview |
| Child update | Error | | Parent tuple differs from intended header, duplicate child reference, or requested delete-by-omission | Preserve exact parent linkage and identify the specific child; omission does not establish deletion | No |
| Formula-only candidate | Error | | Unrequested related-rule rows or an invented metadata/import sequence | Preserve the native metadata and member shapes; route related data through its owner or explicitly scope the reviewed candidate | No |
| Calculation formula import | Error | | No linked compounding detail row, including an unchanged legacy calculation row in a provenance-only update | Block the selected calculation header with ZX_FORMULA_COMPND_DET; request the intended compounded tax and rule through the parent workflow | No |
| Compounding with blank formula header regime | Error | | Detail rows exist but header TaxRegimeCode is blank, even when child CompoundingTaxRegimeCode is populated | Stop with ZX_FORMULA_TAX_REGIME_REQUIRED. Header scope is part of the protected linkage tuple; do not convert the existing generic formula to a regime-scoped identity through an ordinary retry | No |
| Selected legacy anomaly | Error | | Selected ordinary candidate contains an unsupported code; withholding rows are a separate scope disposition, not an ordinary-code failure | Preserve original export; apply only an explicitly approved, hash-bound local provenance correction and revalidate a new candidate; never alias compounding codes | No |
| New unsupported feature combination | Error | | A lookup code is active but formula/rate/feature applicability lacks evidence | Resolve the conditional requirement using the target and current product guidance | No |

Oracle's generic FSM rule is create-if-absent/update-if-present and changed;
unchanged matches are not modified and omitted records are not deleted.
Business-object validation may impose additional restrictions. UI markers and
lookups do not prove a successful import or a complete mutable-field allowlist.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.DESIGN | step | 8 | design_enforcement | valid->MTF.GATE;invalid->MTF.ERROR | MTF.DEFAULTS | stop | Apply operation identity, full-row update preservation, native package, child linkage and explicit-scope gates |
