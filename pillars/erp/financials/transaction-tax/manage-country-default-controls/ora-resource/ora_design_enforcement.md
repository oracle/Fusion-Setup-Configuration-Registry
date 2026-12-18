# Design enforcement

Catalog resolution follows the later SRC-USER-CATALOG-NATIVE-FSM-VALIDATION (2026-11-23): canonical CatalogCode is prepared locally and validated during the approved native FSM import, then verified by fresh exact-task export. This field-specific rule supersedes read-only API prevalidation requirements for catalog resolution only. Name-to-code mapping still needs one exact verified identity when a name is supplied. Other references retain their existing checks.

## EBS mapping enforcement

Authority: SRC-USER-EBS-REFERENCE-MAPPINGS (2026-11-05). The user supplies the target name and/or code for every required EBS source reference ID within the requested scope. Accept a source-provided name/code or an explicit user-provided crosswalk, retain source-ID-to-target linkage, and validate the target name/code with the scoped resolver before packaging. For a required category-set ID, obtain the target category-set/catalog name or CatalogCode; never copy the EBS ID as CatalogCode or infer a target match from numerical similarity. If a required mapping is absent or ambiguous, ask the user which target name/code corresponds to each listed source ID and stop the affected row before candidate generation. Bundle missing mappings into one question when practical. Do not silently drop the requested setting, select the first lookup match, invent names/codes, create prerequisite master data or import to test a mapping. Technical record IDs and audit values excluded by the CSV contract require no business crosswalk and are not imported. Other independently valid rows may continue through the normal governed workflow; identify every paused row and never include unresolved rows in a candidate.

## Create-only execution policy

Authority: SRC-USER-CREATE-ONLY-POLICY, explicit user instruction. This task accepts create requests only; underlying source update declarations are evidence, not permission to update.

1. Validate the supplied CountryCode before lookup or candidate generation. If it exceeds two characters, reject the request with `Invalid CountryCode '{CountryCode}': country codes must not exceed 2 characters. Request rejected.` Never truncate or silently repair it. Missing or invalid territory codes remain input errors.
2. Resolve canonical country identity, then check a current task-matched baseline through the selected read-only workflow. If a record exists for that CountryCode, return `SKIPPED_EXISTING` and `Country Default Controls already exist for country '{CountryCode}'. Request skipped; no changes made.` Skip regardless of whether the requested values match or differ. Do not request update intent or offer an update override.
3. Do not update, merge, upsert, clear or overwrite any existing record. Reject explicit update requests with `Updates to existing Country Default Controls are not permitted. Request rejected; no changes made.` Do not generate an update or reverse-update artifact.
4. Exclude skipped existing records from every import candidate. If every requested country is skipped, produce the outcome report only and do not invoke Data Loader. In a bulk request, report each rejected/skipped country separately; only independently valid new countries may proceed through the ordinary preview/approval workflow.
5. If current existence cannot be established, block creation rather than assuming absence. Recheck absence before submission through the active workflow; a changed baseline invalidates the candidate and its approval. No server-side atomic create-if-absent guarantee has been demonstrated, so do not claim that a generic FSM merge route enforces this policy.


## Fixed record type

RecordTypeCode is assigned internally as USER_DEFINED for every new country; it is not user intake. No REST/LOV lookup or external reference evidence is required, and an unavailable ZX_RECORD_TYPE lookup must not block preparation. Reject other prepared values locally; do not change existing rows. Authority: SRC-USER-FIXED-RECORD-TYPE.

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Identity | Resolve country and compare baseline |
| 2 | References | Canonical populated references with field-specific blockers |
| 3 | Dependencies | Local nullable flags have no default; Y regime flags require TaxRegimeCode; Y tax flags require Tax; supplied Tax requires TaxRegimeCode |
| 4 | Lifecycle/package | Apply source-backed field boundaries and shared immutable preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Intended use supplied with unknown owner or unproven branch applicability | Error | resolve_intended_use | The INTENDED_USE owner or selected branch API/population/country evidence is unresolved | Obtain owner configuration and the branch-specific API receipt; do not infer from IDs or substitute the other population | With evidence |
| Country missing/invalid | Error | validate_country_identity | No canonical country | Supply country | Yes |
| Existing CountryCode | Information |  | Stop preparation for this country; baseline contains record | SKIPPED_EXISTING; no changes, no candidate and no update offer | No |
| DefRegimeForInvoiceFlag=Y | Error |  | TaxRegimeCode missing | Supply applicable TaxRegimeCode | Yes |
| DefRegimeForLeTrFlag=Y | Error |  | TaxRegimeCode missing | Supply applicable TaxRegimeCode | Yes |
| DefTaxForInvoiceFlag=Y | Error |  | Tax missing | Supply applicable Tax | Yes |
| DefTaxForLeTrFlag=Y | Error |  | Tax missing | Supply applicable Tax | Yes |
| Supplied Tax | Error | resolve_tax | TaxRegimeCode missing | Supply and validate TaxRegimeCode before Tax API validation | Yes |
| Four DefRegime/DefTax flags | Error | resolve_flags_codes | Value outside canonical Y/N/actual null/blank/omission after existing Yes/No/true/false alias normalization, or an inferred default | Correct locally; omit absent flag values, preserve explicit N; no default | Yes |
| Any update request | Error |  | User policy excludes all updates | Reject request; no update/merge/overwrite/clearing or override | No |
| Unproven clearing/deletion | Error |  | No evidenced task contract | Obtain separate contract | With evidence |
| Any candidate | Error |  | Unsupported/unresolved requested field or reached conditional resolver blocker | Correct input or complete field evidence | With evidence |
| Live import | Error |  | Route is not FSM CSV import or immutable candidate approval is absent | Use core.data-loader in FSM mode; no UI save or alternate mutation fallback | Yes |

## API-only reference enforcement

Authority: SRC-USER-COUNTRY-API-ONLY-VALIDATION (2026-11-18). Except for native catalog resolution, every supplied in-scope reference requires supported read-only API evidence under [the API-only reference contract](ora_reference_lookups.md#api-only-reference-validation). Unavailable, incomplete, ambiguous or context-unproven API results block the affected new row with no UI fallback. REST resources named LOV remain valid API routes. A separately supplied collecting, issuing or reporting authority requires exact profile identity plus proven requested-role eligibility; this rule does not certify unproven roles or create/mapping contracts. The four DefRegime/DefTax flags are validated locally as canonical Y/N/actual null/blank/omission with no default; existing Yes/No and true/false aliases normalize to Y/N.

## Conditional resolver gaps

| Gap ID | Applicable Fields | Runtime Result | Next Action | Source IDs |
| --- | --- | --- | --- | --- |
| RESOLVER-CLASSIFICATION | ZX_COUNTRY_DEFAULTS.ClassificationCode, ZX_COUNTRY_DEFAULTS.ClassificationTypeCode, ZX_COUNTRY_DEFAULTS.ParentClassificationCode | Block candidate only when affected field is populated for a new record: Inventory-backed IDs, no-match surfaced validation and tuple/IntendedUseDefault consistency need controlled evidence. | Validate through a supported read-only API with proven branch/type/parent mapping and context; otherwise block. Do not import to test reference values. | SRC-CODE-COUNTRY-AMIMPL, SRC-CODE-COUNTRY-CLASSIFRESOLVER |
| RESOLVER-PRODUCT | ZX_COUNTRY_DEFAULTS.ProductCategDefault | Block the affected new row until the declared supported read-only API receipt verifies supplied code/name, the canonical path and proven selected-country/global task context; absence of an import-side existence validator remains a source limitation. | Follow [API-only reference validation](ora_reference_lookups.md#api-only-reference-validation); retain request-bound evidence and block unavailable, incomplete, ambiguous or context-unproven API results. Unsupported create/mapping contracts stay blocked; no UI fallback. | SRC-CODE-COUNTRY-UIVO, SRC-CODE-COUNTRY-PRODUCTLOV, SRC-USER-COUNTRY-API-ONLY-VALIDATION, SRC-USER-PRODUCT-CATEGORY-ENABLED-ASSUMPTION |
| RESOLVER-TAX | ZX_COUNTRY_DEFAULTS.Tax | Block the affected new row until fresh BOSS default-deployment API evidence verifies one exact Tax under the requested regime and equivalent Country Defaults context. Rates and configuration counts alone do not clear this check. | Follow the BOSS Tax section in ora_reference_lookups.md; leave the deployment ID blank, retain request-bound API evidence and stop on unavailable/incomplete or ambiguous results. Do not fall back to a Tax page LOV. | SRC-CODE-COUNTRY-EO, SRC-CODE-COUNTRY-EOIMPL, SRC-USER-COUNTRY-TAX-DEFAULT-DEPLOYMENT |
| RESOLVER-VALIDATIONLEVEL | ZX_COUNTRY_DEFAULTS.ValidationLevel | Block the affected new row until an exact supported lookup API verifies the code with proven Validation Level context; no FSM rejection behavior is inferred. | Follow [API-only reference validation](ora_reference_lookups.md#api-only-reference-validation); retain request-bound evidence and block unavailable, incomplete, ambiguous or context-unproven API results. Unsupported create/mapping contracts stay blocked; no UI fallback. | SRC-CODE-COUNTRY-EO, SRC-CODE-COUNTRY-UIVO, SRC-CODE-COUNTRY-PAGE, SRC-USER-COUNTRY-API-ONLY-VALIDATION |
| RESOLVER-UNIQUENESS | ZX_COUNTRY_DEFAULTS.UniquenessValidationLevel | Block the affected new row until an exact supported lookup API verifies the code with proven Duplicate Validation Level context; do not guess persisted codes from meanings. | Follow [API-only reference validation](ora_reference_lookups.md#api-only-reference-validation); retain request-bound evidence and block unavailable, incomplete, ambiguous or context-unproven API results. Unsupported create/mapping contracts stay blocked; no UI fallback. | SRC-CODE-COUNTRY-EO, SRC-CODE-COUNTRY-UIVO, SRC-CODE-COUNTRY-PAGE, SRC-USER-COUNTRY-API-ONLY-VALIDATION |
| RESOLVER-VALIDATIONTYPE | ZX_COUNTRY_DEFAULTS.ValidationType | Block the affected new row until retained REST Tax Reporting Type evidence verifies one exact full ValidationType identifier for the selected country with Purpose Tax registration number type and applicable supplied validation levels. No page LOV fallback; unresolved REST purpose/field mapping or incomplete results remain blocked. | Follow the ValidationType REST purpose rule in ora_reference_lookups.md; retain canonical code, country and verified purpose evidence. Preserve colon suffixes and do not invent a purpose wire code or query filter. | SRC-CODE-COUNTRY-UIVO, SRC-USER-VALIDATIONTYPE-REST-PURPOSE |

Rules cite SRC-CODE-COUNTRY-EO, EOIMPL, AMIMPL and reviewed resolver Source IDs. SRC-USER-CREATE-ONLY-POLICY restricts this task to create only despite backend update declarations. Environment acceptance and persisted state remain independently verified.


## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
| --- | --- | --- | --- |
| validate_country_identity | CountryCode or CountryName supplied | Canonical CountryCode; consistent code/name identity | ora_reference_lookups.md |
| resolve_inventory_catalog | CatalogCode or CatalogName supplied for a new country | Canonical CatalogCode and native-pending receipt; verified identity mapping for supplied names; later native diagnostics/fresh export | ora_reference_lookups.md native catalog contract |
| resolve_intended_use | IntendedUseDefault or IntendedUseDefaultName supplied for a new country | Established INTENDED_USE owner and unique eligible canonical classification/category code with branch-bound API receipt | ora_reference_lookups.md |
| resolve_rounding_codes | Supplied code/name for a new country; local absence receipt optional when omitted | Explicit canonical UP/NEAREST/DOWN; absent input remains omitted with blank CSV and no default | ora_reference_lookups.md |
| resolve_tax | Tax supplied for a new country | One exact Tax under the supplied regime with verified Country Defaults context and complete API evidence | ora_reference_lookups.md |
| resolve_flags_codes | Any of the four DefRegime/DefTax flags supplied for a new country | Locally valid nullable Y/N flags with no default and satisfied regime/tax dependencies | ora_reference_lookups.md |
| resolve_product_category | ProductCategDefault or ProductCategDefaultName supplied for a new country | Canonical ProductCategDefault; same-country/global unique match and receipt | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAXCOUNTRY.ENFORCE_IMPORT_BOUNDARY | decision | 6 | design_enforcement | compliant->TAXCOUNTRY.READY_STATIC;blocked->TAXCOUNTRY.BLOCKED | TAXCOUNTRY.APPLY_SAFE_DEFAULTS | stop | Check input, references, operation support and package readiness |

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_COUNTRY_DEFAULTS::CatalogCode, ZX_COUNTRY_DEFAULTS::CollectPartyName, ZX_COUNTRY_DEFAULTS::CountryCode, ZX_COUNTRY_DEFAULTS::DefRegimeForInvoiceFlag, ZX_COUNTRY_DEFAULTS::DefRegimeForLeTrFlag, ZX_COUNTRY_DEFAULTS::DefTaxForInvoiceFlag, ZX_COUNTRY_DEFAULTS::DefTaxForLeTrFlag, ZX_COUNTRY_DEFAULTS::IntendedUseDefault, ZX_COUNTRY_DEFAULTS::IssuePartyName, ZX_COUNTRY_DEFAULTS::ProductCategDefault, ZX_COUNTRY_DEFAULTS::RecordTypeCode, ZX_COUNTRY_DEFAULTS::RegistrationStatusCode, ZX_COUNTRY_DEFAULTS::RegistrationTypeCode, ZX_COUNTRY_DEFAULTS::ReportPartyName, ZX_COUNTRY_DEFAULTS::RoundingRuleCode, ZX_COUNTRY_DEFAULTS::Tax, ZX_COUNTRY_DEFAULTS::TaxRegimeCode, ZX_COUNTRY_DEFAULTS::UniquenessValidationLevel, ZX_COUNTRY_DEFAULTS::ValidationLevel, ZX_COUNTRY_DEFAULTS::ValidationType -->

## FSM-only route enforcement

Apply the required execution route in [SKILL.md](../SKILL.md#required-execution-route-fsm-csv-exportimport-only) before any live action. The current baseline and template must be same-task FSM CSV exports; submission must use `core.data-loader` in FSM mode; verification must include fresh task CSV export reconciliation. Block a proposed application-page save, alternate loader, direct business-object REST mutation or database write. Navigating through Setup and Maintenance does not satisfy this route. Browser use is limited to authentication and declared FSM controls; do not perform browser/page LOV validation. Internal UI VO/binding evidence is retained only as product-context evidence. A missing or failed FSM stage is a blocker, never permission for UI creation.
