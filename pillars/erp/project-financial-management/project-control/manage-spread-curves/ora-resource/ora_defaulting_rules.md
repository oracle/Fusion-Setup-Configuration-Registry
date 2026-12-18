# Manage Spread Curves: defaults

Existing UI From Date is insert-only. Do not apply create defaults over existing data. Repeated exported values are observations, not universal defaults.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Point1 through Point10 | 0 for each new entity; ordinary curve still requires a positive total | Entity creation | No |  |
| From Date | Current application date in task UI; native import requires explicit StartDate; no importer default asserted | Task UI creation only | No |  |
| Amount Scale | Code 1 in task UI; native import requires explicit verified code | Task UI creation only | No | resolve_spread_curve_amount_scale |
| Total Distribution | Sum of ten factors with null contributing zero; never supplied as editable input | Derivation | Not applicable |  |
| SpreadCurveCode | Preserve existing classification; do not supply a seeded code for custom creation or clear code to bypass restrictions | Existing curve or custom create | No | find_spread_curve_by_exact_name |
| Omitted existing fields | Omit untouched non-key CSV columns and translation rows; retain baseline state without re-emitting stale text. Included blank is not certified preservation or clearing; no optional clear | Native update | No |  |
| Translations | Ordinary entity creation initializes installed-language rows with current language as source; native rows need explicit verified relationship | Entity creation | No | resolve_spread_curve_languages |
| Business parent Description language | No default. Require explicit installed parentDescriptionLanguage and an existing exact baseline translation; preparation maps Description to that TL key and removes native parent Description before capture | Changed business parent Description on update | No | resolve_spread_curve_languages |

## Task Nodes

Apply documented defaults during preparation. During Task Hook evaluation verify already-prepared values in the final immutable ZIP; do not inject defaults or change its bytes. Return issues and prepare a new candidate if values are wrong, then repeat preflight and evaluation. UI defaults do not establish importer defaults.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SC.DEFAULTS | step | 40 | apply_default | applied->SC.DESIGN;invalid->SC.ISSUES | SC.DEPENDENCIES | stop | Task Hook evaluation before preview: verify values already prepared in the final ZIP; do not mutate its bytes |
