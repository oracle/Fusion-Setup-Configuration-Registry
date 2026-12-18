# Fast Formulas Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| SourceSystemOwner | No value; column optional in DAT METADATA, empty in its operation-row position when included | Every supported FastFormula HDL preparation | No; never request, generate, derive, default, or copy a nonblank value | |
| SourceSystemId | No value; column optional in DAT METADATA, empty in its operation-row position when included | Every supported FastFormula HDL preparation | No; never request, generate, derive, default, or copy a nonblank value | |
| EffectiveEndDate | End of time | EffectiveEndDate is blank for MERGE | No; preserve any explicitly supplied valid end date | |
| FormulaCode | Exact FormulaName value, preserving case, spacing, punctuation, and all other supplied characters | FormulaCode is absent during MERGE FastFormula DAT preparation; if explicitly supplied, validate that it equals FormulaName | No; reject a supplied FormulaCode that differs from FormulaName | |

For DELETE, skip create/update defaults: retain the resolved existing identity.
Dates are optional for non-user keys; user-key deletes require both confirmed
dates. Never fill missing delete dates with today or end of time.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| FF.APPLY_DEFAULTS | decision | 4 | apply_default | applied->FF.ENFORCE_DESIGN;skipped->FF.ENFORCE_DESIGN;invalid->FF.HANDLE_ERROR | FF.RESOLVE_REFERENCES | stop | Every supported HDL preparation; enforce blank source-system values, apply FormulaCode and EffectiveEndDate defaults only for MERGE, and preserve existing identity for DELETE |

## Sources

- Developer-provided /scratch/share/FastFormulasExport.xls, accessed 2026-08-17.
- Developer-provided Fast Formula name-to-code derivation instructions, received 2026-08-17.

- Live authenticated FastFormula Data Loader component, attribute metadata, and UCM template in HCM_FSCR_BRONZE_2701B, accessed 2026-10-16: business object 300100124409165; SupportedActionsCode=MERGE_DELETE; SupportedActions=Create, update and delete; DateEffectivity=Date effective; IntkeySupportFlag=true. Read-only GETs only.
- Oracle Fusion Cloud HCM, Data Deletion Using HCM Data Loader, accessed 2026-10-16: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/data-deletion-using-hcm-data-loader.html
