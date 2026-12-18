# Defaulting

## Create-only execution policy

Authority: SRC-USER-CREATE-ONLY-POLICY, explicit user instruction. This task accepts create requests only; underlying source update declarations are evidence, not permission to update.

1. Validate the supplied CountryCode before lookup or candidate generation. If it exceeds two characters, reject the request with `Invalid CountryCode '{CountryCode}': country codes must not exceed 2 characters. Request rejected.` Never truncate or silently repair it. Missing or invalid territory codes remain input errors.
2. Resolve canonical country identity, then check a current task-matched baseline through the selected read-only workflow. If a record exists for that CountryCode, return `SKIPPED_EXISTING` and `Country Default Controls already exist for country '{CountryCode}'. Request skipped; no changes made.` Skip regardless of whether the requested values match or differ. Do not request update intent or offer an update override.
3. Do not update, merge, upsert, clear or overwrite any existing record. Reject explicit update requests with `Updates to existing Country Default Controls are not permitted. Request rejected; no changes made.` Do not generate an update or reverse-update artifact.
4. Exclude skipped existing records from every import candidate. If every requested country is skipped, produce the outcome report only and do not invoke Data Loader. In a bulk request, report each rejected/skipped country separately; only independently valid new countries may proceed through the ordinary preview/approval workflow.
5. If current existence cannot be established, block creation rather than assuming absence. Recheck absence before submission through the active workflow; a changed baseline invalidates the candidate and its approval. No server-side atomic create-if-absent guarantee has been demonstrated, so do not claim that a generic FSM merge route enforces this policy.


## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver | Source IDs |
|---|---|---|---|---|---|
| ZX_COUNTRY_DEFAULTS.RecordTypeCode | USER_DEFINED | Every new record; fixed technical value, not user intake | No user override | assign_record_type | SRC-USER-FIXED-RECORD-TYPE, SRC-CODE-COUNTRY-EO |

For Rounding Rule, SRC-USER-ROUNDING-INPUT-DOMAIN explicitly limits intake to UP, NEAREST, DOWN or null. Validate supplied values locally; no target lookup is needed for this closed input domain. A supplied valid code or corresponding name is explicit input and is preserved. Authority: SRC-USER-COUNTRY-NO-ROUNDING-DEFAULT (2026-11-18). This task policy supersedes source-level rounding default declarations. Null, blank, omission and null/(null) display markers mean absence with no default. Leave RoundingRuleCode out of the normalized design and leave its CSV cell blank. A local receipt may record absence; it must not apply or report an inferred rounding value. Null markers never enter the CSV as strings. Existing countries are skipped before defaulting; their stored null or other settings remain unchanged.

The adapter generator reads the fixed RecordTypeCode create value into createDefaults. Normalization assigns it only to new operations after existing countries have been skipped, records the assigned value in explicitDefaults, and serializes it into the candidate CSV. RoundingRuleCode is excluded from createDefaults. Explicit values are preserved and remain subject to their declared validation.

## Inputs without defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CountryCode | No default | Every candidate | No |  |
| RoundingRuleCode | No business default | Absent input; leave CSV blank; no lookup required | No |  |
| CatalogCode; IntendedUseDefault; ProductCategDefault; authorities; TaxRegimeCode; Tax | No business default | Absent input | No |  |
| Four DefRegime/DefTax flags | No CSV default proven | Absent input | No |  |
| Audit columns/technical IDs | Framework managed | Create/update | No |  |
| Existing records | Skip without changing any value or applying defaults | Existing CountryCode | No |  |

RecordTypeCode is a fixed technical create value USER_DEFINED, confirmed by SRC-USER-FIXED-RECORD-TYPE on 2026-11-05. Do not ask the user for it, perform REST/LOV validation, or block creation because ZX_RECORD_TYPE lookup evidence is unavailable. Assign the constant locally and reject a different prepared value before packaging. Validate other supplied references through their declared resolvers and validate rounding locally. Skip existing countries before assigning any default.

Source: SRC-CODE-COUNTRY-EO. Record every explicit applied default. Do not rely on untested blank CSV versus omitted XML behavior. Seeded/configurable lookup codes remain subject to their confirmed import validators.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXCOUNTRY.APPLY_SAFE_DEFAULTS | step | 5 | apply_default | applied->TAXCOUNTRY.ENFORCE_IMPORT_BOUNDARY;skipped->TAXCOUNTRY.ENFORCE_IMPORT_BOUNDARY | TAXCOUNTRY.REFERENCE_POLICY | stop | Apply only source-backed create defaults and preserve explicit choices |
