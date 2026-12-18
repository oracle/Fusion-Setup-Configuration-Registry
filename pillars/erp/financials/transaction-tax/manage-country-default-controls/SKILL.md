---
skill_id: "erp.financials.transaction-tax.manage-country-default-controls"
name: "Manage Country Default Controls Setup Task Guidance"
description: "Validate Country Default Controls inputs using a confirmed rounding domain and verified reference lookups; create missing countries through FSM CSV export/import only and skip existing countries."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_COUNTRY_DEFAULT_CONTROLS"
task_name: "Manage Country Default Controls"
parent_skill_id: "erp.financials.transaction-tax"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.22"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-country-default-controls/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-country-default-controls/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges: []
---
# Manage Country Default Controls


## Purpose

Prepare and validate country defaults for `ZX_MANAGE_COUNTRY_DEFAULT_CONTROLS` under Financials / Transaction Tax. CountryCode is the portable alternate key. Read input validation, reference lookups, dependency readiness, defaulting, design enforcement and error handling in `ora-resource/` before preparing a candidate.

Resolve the country and compare a current task-matched baseline. Skip every existing country record without changes, regardless of differing requested values. Only new records may proceed. CountryCode is insert-only. The field matrix distinguishes supported and unresolved create inputs; every update field is excluded by user policy.

Use the active Run Book and `core.data-loader` in FSM mode for immutable preview, approval and execution. Use `shared.setup-export.task-level-export` for exports and the shared setup/reference validators. Use native FSM import validation for catalog resolution under the catalog-only contract in ora_reference_lookups.md; other supplied field references use their supported read-only APIs. A source VO, page binding or UI LOV declaration is evidence of the product mechanism, not a callable validation route. Unavailable, incomplete, ambiguous or context-unproven API evidence blocks the affected new row, with no UI fallback. Confirmed FSM import resolution remains the field-mapping authority. The authorized catalog route validates during a real approved create; do not use an import as a reference probe for other fields. No direct database or speculative REST mutation is permitted.

Preserve the task metadata and all 52 CSV headers. Do not invent technical IDs or audit values. CopyPurchCatToProdFcFlag is absent from this package and remains excluded by user instruction; skip copy-purchasing-category input. Prepare no delete/end-date operation. Blank/omission clearing semantics require independent evidence.

The source label is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261012.0000.S; the supplied export release is 11.13.27.01.0. Source declarations require environment applicability checks before live execution. After an approved import inspect row warnings/errors and re-export requested countries; process completion alone cannot prove persistence.

Persist outputs using manifest project paths when the skill is used in an implementation. Authoring evidence, environment values and credentials stay outside portable skill content.

## Required execution route: FSM CSV export/import only

This policy applies to every Country Defaults request, including a single country, bulk setup, and EBS CSV migration. Opening the task in Setup and Maintenance does not make a direct application-page save an FSM import.

1. Use the active Run Book and `shared.setup-export.task-level-export` to obtain a fresh current-data CSV ZIP and its associated CSV Template Report (or a genuine empty-CSV template ZIP) for `ZX_MANAGE_COUNTRY_DEFAULT_CONTROLS` from the selected target environment. Verify task identity, environment, release, metadata and headers before preparing data. Use the current-data export as the authoritative existence baseline; a UI search is not a substitute.
2. Normalize the requested source into the matching task CSV contract. For EBS migration, require user-supplied target names/codes or an explicit crosswalk for required source reference IDs. Validate those mappings; if missing or ambiguous, ask the user and stop the affected row before candidate generation. Do not infer target mappings or copy EBS IDs, record IDs or audit fields into the import.
3. Exclude existing CountryCode records, build a create-only FSM CSV ZIP with the task-local adapter, and validate the exact immutable candidate through the shared validators and the `core.data-loader` Task Hook workflow. If all countries exist, report `SKIPPED_EXISTING` without submitting a load.
4. Route submission exclusively through `core.data-loader` with `dataloader_import_mode: FSM`, following its candidate-specific approval and upload/initiation workflow. Do not substitute a different loader mode, direct business-object REST mutation, database DML, or manual application-page entry.
5. Inspect the FSM import result and row warnings/errors, then obtain a fresh same-task CSV export through `shared.setup-export.task-level-export` and reconcile each requested new country and the unchanged baseline. Retain the candidate, process identifiers and reconciliation evidence through the active project workflow. Initiation, a successful process status, a UI screenshot, or a visible row alone is not verified FSM completion.

Determine existing or missing CountryCode records exclusively from a fresh, successful, exact-task FSM CSV export. Do not run Country Default Controls UI existence searches or capture before/after UI existence screenshots, including during E2E testing. Use a fresh post-import FSM CSV export and reconciliation to verify persisted records and preservation of the baseline. If the required export is unavailable, incomplete or failed, stop rather than substituting a UI search. Reference validation is API-only except for the native catalog route below.

Browser use, when explicitly selected by the active workflow, is limited to authentication and declared FSM export/import controls. Do not use browser/page LOVs for reference validation. Never use the Country Default Controls application's Create, Edit, Save, Save and Close, or Save and Create Another actions to persist setup. UI inspection cannot replace the CSV baseline or post-import reconciliation.

If FSM export, template validation, package preparation, approval, submission or reconciliation is unavailable or fails, stop at that stage and report the blocker and recovery action. There is no UI or alternate-mutation fallback, even for one remaining country. Preserve prior successful work and do not retry a live import without the active workflow's idempotency or retry authorization.

## CSV Template Report input support

The adapter accepts the official CSV Template Report ZIP through its existing --template argument as well as a genuine empty-CSV template ZIP. For a report, require CSVTemplateSummary.xls and the mapped HTML-based field report, exact task/entity/column/type/key/length compatibility, and a process name matching the current export. Use the current export's ZIP layout and preserve its metadata byte-for-byte; retain both original source hashes. The report remains schema evidence and is never relabeled as a native CSV export. For a report-format manifest, supply --baseline with the matching current-data ZIP. A newer or different current export requires a report bound to that export process.

Format validation and offline package generation do not validate live country/reference values, approve an import or prove persisted state. The task's create-only skip policy, required country, DFF exclusion and excluded purchasing-category scope remain unchanged. Rounding has no default; omitted input stays blank. Separately supplied authorities require API evidence of each requested role; do not treat a general profile match as role certification.

## API-only reference validation

Authority: SRC-USER-COUNTRY-API-ONLY-VALIDATION (2026-11-18). Runtime reference validation is API-only except for native catalog resolution under SRC-USER-CATALOG-NATIVE-FSM-VALIDATION. Use supported read-only REST or BOSS routes selected by the active workflow, and validate fixed/local domains locally. REST resources named LOV remain legitimate APIs; they do not authorize browser/page LOV inspection. This rule supersedes prior reference-validation presentation policies. Browser use is limited to authentication and declared FSM controls. Retain internal UI VO/binding evidence only to explain product context and filters, never as a callable runtime validation path. An unavailable, incomplete, ambiguous or context-unproven API blocks the affected new row; there is no UI fallback. Country existence and persisted-state reconciliation remain exclusively based on fresh exact-task FSM CSV exports, and normal candidate-specific import approval remains required.

Use the field routes and evidence contract in [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md#api-only-reference-validation). For a supplied Tax on a new country, use the [BOSS Tax API with default deployment](ora-resource/ora_reference_lookups.md#tax-validation-through-boss-default-deployment); leave the deployment ID blank. Use the [REST and BOSS attribute routes](ora-resource/ora_reference_lookups.md#rest-and-boss-attribute-validation) for other supplied references, distinguishing documented routes from verified target eligibility. For supplied ValidationType, apply the [REST Tax Reporting Type purpose rule](ora-resource/ora_reference_lookups.md#validation-type-rest-purpose-rule): Purpose must be Tax registration number type. Preserve the complete identifier and block unresolved country, purpose, code-mapping or context evidence.

Product Category enabled status follows SRC-USER-PRODUCT-CATEGORY-ENABLED-ASSUMPTION (2026-11-22): product categories are maintained separately, so assume EnabledFlag=Y for this field's validation and disclose it as USER_CONFIRMED, not API-verified. The declared Financials taxProductCategories route may establish the exact returned concatenated path, PRODUCT_CATEGORY type and selected-country/global applicability under [the request-bound assumption contract](ora-resource/ora_reference_lookups.md#product-category-enabled-status-assumption). Do not ask for this standing assumption again. The assumption does not populate a CSV column or replace the remaining API checks, FSM baseline, approval or reconciliation.

## Native FSM catalog validation

Catalog resolution follows the later SRC-USER-CATALOG-NATIVE-FSM-VALIDATION (2026-11-23): canonical CatalogCode is prepared locally and validated during the approved native FSM import, then verified by fresh exact-task export. This field-specific rule supersedes read-only API prevalidation requirements for catalog resolution only. Name-to-code mapping still needs one exact verified identity when a name is supplied. Other references retain their existing checks.

Use [the native catalog contract](ora-resource/ora_reference_lookups.md#catalog-validation-through-native-fsm-import). Keep the preview state FSM_IMPORT_VALIDATION_PENDING until actual import diagnostics and fresh export readback establish the result. Local package PASS is not native catalog PASS. This policy does not authorize a load or change an existing country.

## Country Defaults input validation scope

Authority: SRC-USER-COUNTRY-DFF-VALIDATION-EXCLUDED (2026-11-18). DFF fields Attribute1 through Attribute15 and AttributeCategory are excluded from the current validation scope. Do not request DFF context/value-set information, run DFF lookups or count DFF validation as an open gap or readiness blocker. Leave their CSV cells blank in new candidates and preserve their required headers. If source DFF values are present, retain the original source and report the fields excluded from the current candidate. This excludes DFF processing; it does not authorize DFF population or clearing. Generic task/package format checks and preservation of existing records remain required. When regenerating the task-owned test catalog, apply this DFF scope exclusion before recomputing coverage and baseline references; CSV header presence must not restore DFF-specific validation cases.

Authority: SRC-USER-COUNTRY-API-ONLY-VALIDATION (2026-11-18). Except for native catalog resolution under SRC-USER-CATALOG-NATIVE-FSM-VALIDATION, validate every supplied, in-scope reference through its supported read-only API with exact canonical mapping and proven task/context eligibility. This includes separately supplied authority, regime, tax and registration/validation-code inputs as well as country, Primary Inventory Category Set, Intended Use and Product Category. Omitted optional references require no lookup unless an evidenced dependency makes them applicable. Unavailable, incomplete, ambiguous or context-unproven API evidence blocks the affected new row; browser/page LOV validation is not permitted. An API route does not certify unproven authority roles, create support or import mapping. Country existence and persistence remain verified only by fresh exact-task FSM CSV exports. Rounding retains its local UP/NEAREST/DOWN domain with no default; omitted/null input stays blank; RecordTypeCode remains the fixed internal USER_DEFINED value. The four DefRegime/DefTax flags use the local nullable Y/N domain with no default. Preserve the DFF validation exclusion and skip copy-purchasing-category input.

Prepare catalogs through the native FSM contract; validate the other supplied references below through supported read-only APIs; block when API evidence is unavailable, incomplete, ambiguous or context-unproven. Validate Rounding Rule locally using the confirmed input domain below. Country is required. The other reference inputs are optional; validate them when supplied rather than asking for omitted optional values. Accept codes or uniquely resolvable names/meanings. When both are supplied, they must identify the same record. Input-only names never become CSV columns.

| UI field | Business inputs | CSV output | If omitted |
| --- | --- | --- | --- |
| Country | CountryCode or CountryName | CountryCode | Request the missing country identity |
| Primary Inventory Category Set | catalog_code and/or catalog_name (CatalogCode / CatalogName) | CatalogCode | Leave blank |
| Default Transaction Intended Use Code | intended_use_code and/or intended_use_name (IntendedUseDefault / IntendedUseDefaultName) | IntendedUseDefault | Leave blank |
| Default Product Category Code | product_category_code and/or product_category_name (ProductCategDefault / ProductCategDefaultName) | ProductCategDefault | Leave blank |
| Rounding Rule | UP, NEAREST, DOWN or null; corresponding code/name | RoundingRuleCode | Leave blank; no default |

RoundingRuleCode has the developer-confirmed input domain UP, NEAREST, DOWN or null (SRC-USER-ROUNDING-INPUT-DOMAIN, 2026-11-04). Validate this domain locally; it requires no REST/LOV lookup. Trim and normalize code case; accept the corresponding Up/Nearest/Down names. Actual null, blank/omitted input and the null display markers null/(null) mean omission. Authority: SRC-USER-COUNTRY-NO-ROUNDING-DEFAULT (2026-11-18). There is no rounding default. For a new country, omit an absent RoundingRuleCode from the normalized design and leave its CSV cell blank. Do not infer NEAREST, serialize null marker text or infer a request to clear existing setup. Reject every other value before preparing a candidate. This is the skill's explicit input policy, not a claim about Oracle lookup extensibility.

Resolve country first, check the fresh FSM baseline and skip existing countries before validating settings or applying defaults. For new countries retain target evidence for each supplied reference and a local confirmed-domain validation result for any supplied rounding rule. Omitted rounding requires no REST/LOV lookup; a local receipt may record its absence without applying a value. The source routes, field mappings, eligibility rules and offline matcher are in [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md#input-validation-scope).

Leave omitted authority inputs blank. A separately supplied CollectPartyName, IssuePartyName or ReportPartyName requires supported read-only API validation of one exact profile and its requested role; general profile identity does not certify collecting, issuing or reporting eligibility. Unproven role evidence blocks the affected new row. Copy purchasing category to product fiscal classification remains excluded by user instruction and is not added to the CSV.

Tax is optional: leave it blank when omitted and validate it through the BOSS default-deployment route when supplied. ValidationType is optional: leave it blank when omitted; when supplied, validate the complete identifier through REST Tax Reporting Type data with Purpose Tax registration number type. Keep ValidationLevel, UniquenessValidationLevel, ClassificationCode, ClassificationTypeCode and ParentClassificationCode blank for the scoped request unless separately supplied or required by an evidenced dependency. This does not remove their guarded support from other requests. If another explicitly requested setting requires one of these fields, report the dependency rather than inventing a value or silently discarding the setting.

## Local nullable checkbox flags

Authority: SRC-USER-COUNTRY-NULLABLE-FLAGS (2026-11-18). DefRegimeForInvoiceFlag, DefRegimeForLeTrFlag, DefTaxForInvoiceFlag and DefTaxForLeTrFlag have the canonical domain Y, N or actual null/blank/omission. Existing Yes/No and true/false business aliases normalize locally to Y/N; they are not additional stored values. There is no default for any of these four flags. Omit absent flags from normalized input and leave their CSV cells blank; do not infer N, serialize NULL text, request omitted choices or run reference lookups for them. A supplied Y for either regime flag requires TaxRegimeCode; a supplied Y for either tax flag requires Tax. Any supplied Tax requires TaxRegimeCode and API validation in that regime context. N and omission do not create those Y-triggered dependencies. Reject other values before candidate preparation.

## EBS source reference mappings

Authority: SRC-USER-EBS-REFERENCE-MAPPINGS (2026-11-05). The user supplies the target name and/or code for every required EBS source reference ID within the requested scope. Accept a source-provided name/code or an explicit user-provided crosswalk, retain source-ID-to-target linkage, and validate the target name/code with the scoped resolver before packaging. For a required category-set ID, obtain the target category-set/catalog name or CatalogCode; never copy the EBS ID as CatalogCode or infer a target match from numerical similarity. If a required mapping is absent or ambiguous, ask the user which target name/code corresponds to each listed source ID and stop the affected row before candidate generation. Bundle missing mappings into one question when practical. Do not silently drop the requested setting, select the first lookup match, invent names/codes, create prerequisite master data or import to test a mapping. Technical record IDs and audit values excluded by the CSV contract require no business crosswalk and are not imported. Other independently valid rows may continue through the normal governed workflow; identify every paused row and never include unresolved rows in a candidate.

For intended use, apply the [configured-owner branch contract](ora-resource/ora_reference_lookups.md#intended-use-configured-owner-branch): ZX_FC_TYPES_B.OWNER_TABLE_CODE for classification type INTENDED_USE selects ZX_FC_CODES_B intended-use codes when it equals ZX_FC_TYPES_B; otherwise an established owner selects EGP_CATEGORIES_VL category code/name. Use supported REST/BOSS APIs with verified population and context; unknown owner or unavailable API evidence blocks the affected row. Do not hard-code the previously tested owner.

## Resources

- [ora_design_enforcement.md](ora-resource/ora_design_enforcement.md)
- [ora_input_validation.md](ora-resource/ora_input_validation.md)
- [ora_dependency_readiness.md](ora-resource/ora_dependency_readiness.md)
- [ora_error_handling.md](ora-resource/ora_error_handling.md)
- [ora_defaulting_rules.md](ora-resource/ora_defaulting_rules.md)
- [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md)

## Create-only execution policy

Authority: SRC-USER-CREATE-ONLY-POLICY, explicit user instruction. This task accepts create requests only; underlying source update declarations are evidence, not permission to update.

1. Validate the supplied CountryCode before lookup or candidate generation. If it exceeds two characters, reject the request with `Invalid CountryCode '{CountryCode}': country codes must not exceed 2 characters. Request rejected.` Never truncate or silently repair it. Missing or invalid territory codes remain input errors.
2. Resolve canonical country identity, then check a current task-matched baseline through the selected read-only workflow. If a record exists for that CountryCode, return `SKIPPED_EXISTING` and `Country Default Controls already exist for country '{CountryCode}'. Request skipped; no changes made.` Skip regardless of whether the requested values match or differ. Do not request update intent or offer an update override.
3. Do not update, merge, upsert, clear or overwrite any existing record. Reject explicit update requests with `Updates to existing Country Default Controls are not permitted. Request rejected; no changes made.` Do not generate an update or reverse-update artifact.
4. Exclude skipped existing records from every import candidate. If every requested country is skipped, produce the outcome report only and do not invoke Data Loader. In a bulk request, report each rejected/skipped country separately; only independently valid new countries may proceed through the ordinary preview/approval workflow.
5. If current existence cannot be established, block creation rather than assuming absence. Recheck absence before submission through the active workflow; a changed baseline invalidates the candidate and its approval. No server-side atomic create-if-absent guarantee has been demonstrated, so do not claim that a generic FSM merge route enforces this policy.

## Source-Backed Task Behavior

- Reject a supplied CountryCode longer than two characters before lookup or candidate generation; never truncate it. Country identity remains required and must resolve to a valid territory. Sources: SRC-CODE-COUNTRY-EO, SRC-USER-CREATE-ONLY-POLICY.
- Permit create only. If the current task-matched baseline already contains the country, return SKIPPED_EXISTING with the no-changes message regardless of requested differences. Never update, merge, overwrite or clear an existing record. Source: SRC-USER-CREATE-ONLY-POLICY.
- Assign RecordTypeCode internally as the fixed USER_DEFINED value for new records. Never request it from the user or run REST/LOV validation for it; unavailable ZX_RECORD_TYPE evidence is not a blocker. Reject a different prepared value locally. Preserve explicit valid rounding and leave omitted/null rounding blank with no default; serialize only explicit flag choices as Y/N, treat null/blank/omission as absent with no flag default, and retain their regime/tax dependencies. Sources: SRC-USER-FIXED-RECORD-TYPE, SRC-USER-COUNTRY-NO-ROUNDING-DEFAULT, SRC-CODE-COUNTRY-EO, SRC-CODE-COUNTRY-PAGE.
- Preserve all 52 task CSV headers and exclude technical IDs and invented audit values. Preserve field-specific resolver blockers; confirmed internal FSM mechanisms are not public API endpoints. Sources: SRC-FSM-PACKAGE, SRC-CODE-COUNTRY-AMIMPL, reviewed resolver Source IDs.
- Route immutable preview and candidate-specific approval through the active Run Book/Data Loader. Skip-only requests produce a report, no import candidate; source code and offline tests do not prove live acceptance or an atomic server-side create-if-absent guarantee. Source: SRC-USER-CREATE-ONLY-POLICY and the selected shared/core workflow contracts.

## Lifecycle contract


<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_COUNTRY_DEFAULTS::CatalogCode, ZX_COUNTRY_DEFAULTS::CollectPartyName, ZX_COUNTRY_DEFAULTS::CountryCode, ZX_COUNTRY_DEFAULTS::DefRegimeForInvoiceFlag, ZX_COUNTRY_DEFAULTS::DefRegimeForLeTrFlag, ZX_COUNTRY_DEFAULTS::DefTaxForInvoiceFlag, ZX_COUNTRY_DEFAULTS::DefTaxForLeTrFlag, ZX_COUNTRY_DEFAULTS::IntendedUseDefault, ZX_COUNTRY_DEFAULTS::IssuePartyName, ZX_COUNTRY_DEFAULTS::ProductCategDefault, ZX_COUNTRY_DEFAULTS::RecordTypeCode, ZX_COUNTRY_DEFAULTS::RegistrationStatusCode, ZX_COUNTRY_DEFAULTS::RegistrationTypeCode, ZX_COUNTRY_DEFAULTS::ReportPartyName, ZX_COUNTRY_DEFAULTS::RoundingRuleCode, ZX_COUNTRY_DEFAULTS::Tax, ZX_COUNTRY_DEFAULTS::TaxRegimeCode, ZX_COUNTRY_DEFAULTS::UniquenessValidationLevel, ZX_COUNTRY_DEFAULTS::ValidationLevel, ZX_COUNTRY_DEFAULTS::ValidationType -->

## Developer QA evidence and delivery packaging

Developer E2E test controls are declared in `e2e-adapter.json` and `e2e-test-catalog.json`. These controls apply only to developer testing; they do not limit ordinary implementation batches or change create-only behavior. The test controller owns test approvals, cumulative retained-key tracking, fresh-export verification and residual-state reporting. Static adapter readiness is not a live approval or target-validation result.

For developer tests, retain local results under noship/test-results/<run-id>/, supporting evidence under noship/evidence/<run-id>/, diagnostics under noship/diagnostics/<run-id>/ and exploratory work under noship/experiments/. These are local, non-shipping development artifacts. Create these folders as needed; noship/ is ignored by Git and excluded explicitly by .skill-package.json. Keep reusable tests, synthetic fixtures, scripts, catalogs and runtime validation contracts outside noship/ and versioned. Skill execution must not depend on a noship file. This does not require a development campaign during an ordinary implementation request.

Each test report records run/case IDs, actual environment or OFFLINE, skill version, source revision plus dirty/source-fingerprint evidence, input/candidate digests where applicable, actual versus expected outcomes, evidence links, diagnostics/process IDs when present, and follow-up. Assign PASS/FAIL/BLOCKED from actual evidence and identify SKIPPED/NOT_RUN separately. Offline tests, live lookups, submission, processing completion and persisted-state reconciliation are distinct results. Preserve unresolved issues; historical evidence is not a fresh pass. Keep credentials and token caches separate; use synthetic/redacted repository fixtures and retain protected source data only in its permitted local location.

Governed implementation artifacts, approvals and receipts remain in the selected project workspace under the existing workflow. Do not move or relabel them as development test results. Preserve the task's existing method selection, create-only/no-op behavior, exact-artifact approval and verification rules. Never run a live import solely to create QA evidence.

Repository delivery in this branch uses the reviewed task folders through the normal Git/MR workflow. The developer-only parent packaging tool and standalone ZIP packaging policy are not present on this main-based branch. Do not run the historical packaging command or claim a delivery archive was validated here. Keep local test results and project evidence out of reusable source; no packaging helper is a runtime dependency.

## Manifest environment binding

Manifest generation compares the selected environment with native ProcessEnv for both native CSV ZIP and process-bound CSV Template Report inputs. A missing or different selection is rejected; nativeEnvironment retains the original metadata value. This check prevents relabelling and does not establish an environment alias or current authenticated user identity. The assisted workflow must still verify the selected target and authorize project source/destination paths before invoking helpers.

Reconciliation also rejects candidate or readback packages whose native ProcessEnv differs from the bound baseline before comparing business state.
