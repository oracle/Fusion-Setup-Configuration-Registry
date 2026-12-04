---
skill_id: "erp.project-financial-management.project-foundation.manage-labor-costing-overrides"
name: "Manage Labor Costing Overrides Setup Task Guidance"
description: "Prepare labor costing override Rate or Rate schedule creates, person/job/organization scope and explicit rate or bounded end-date updates from person identity, optional email and business choices, using native FSM through core.data-loader. Delete is unsupported."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_LABOR_COSTING_OVERRIDES"
task_name: "Manage Labor Costing Overrides"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.3.19"
inputs:
  - "person_name_or_number_or_email"
  - "customer_email_address_optional"
  - "currency_code_or_name_for_direct_rate"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "business_date_context_when_create_from_date_is_omitted"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-labor-costing-overrides/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-labor-costing-overrides/current/"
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
    - "26.10 maintenance"
side_effects:
  - "Reads authoritative Standard lookup PJF_EMP_RATE_OVERRIDE_TYPE through the existing Apps Common Lookups workflow and Core REST CLI, including complete codes/meanings in the selected UI language."
  - "When an omitted create or lookup eligibility needs current calendar context, reads only TimeZone and ServerTime from authenticated selfDetails through the existing Core REST client; supplied override dates remain unchanged."
  - "Resolves person identity and native primary email from independent references; verifies customer email when supplied and resolves person names through read-only Public Workers using the shared Core REST client."
  - "Optionally reads exact-name candidates' assignment children through the declared shared Core REST projection to present business choices, including for person-only scope; this does not certify profile visibility or select override scope."
  - "Reads the selected person's assignment child, jobsLov, departmentsLov and rateSchedules when the requested scope or schedule branch requires them, through the shared Core REST client."
  - "Reads currenciesLOV through the public Core REST CLI only when CurrencyName is supplied."
  - "Reads task-scoped populated exports through shared.setup-export.task-level-export."
  - "Prepares durable native FSM source archives and sanitized task evidence; the installed Core workflow owns protected upload and approval artifacts."
  - "Delegates separately approved controlled sandbox import to core.data-loader; preparation alone submits nothing."
required_privileges:
  - "Read access to Standard lookup PJF_EMP_RATE_OVERRIDE_TYPE and its complete lookupCodes collection in the selected UI language."
  - "Authenticated selfDetails read access when an omitted create date or current lookup eligibility calendar needs acquisition."
  - "Public Workers read access (ORA_PER_REST_SERVICE_ACCESS_PUBLIC_WORKERS_RO), constrained by the caller's Public Person Security Profile, when resolving a person display name."
  - "Read access to the applicable Public Workers assignment children for optional exact-name disambiguation, including person-only scope, and for requested job/organization scope."
  - "Read access to HCM jobsLov/departmentsLov for requested job/organization scope and Project Management rateSchedules for the schedule branch."
  - "Read access to currenciesLOV when resolving a supplied currency name."
  - "Target task-specific setup export privileges through the declared FSCR executor."
  - "Setup-data import privileges only for separately approved controlled sandbox execution."
---

# Manage Labor Costing Overrides Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Labor Costing Overrides` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_LABOR_COSTING_OVERRIDES`
- task_name: `Manage Labor Costing Overrides`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Labor Costing Overrides` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Labor Costing Overrides`
- Task code: `PJF_MANAGE_LABOR_COSTING_OVERRIDES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The execution boundary below is mandatory before following this routing list. Catalog support establishes eligibility; it does not certify accepted create rows or readback.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Labor Costing Overrides`
- Setup task code: `PJF_MANAGE_LABOR_COSTING_OVERRIDES`




## Inputs

- PersonDisplayName, PersonNumber or EmailAddress identifies the requested person; customer EmailAddress is optional and must agree with independent facts when supplied.
- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `business_date_context_when_create_from_date_is_omitted` (reuse the selected workflow's confirmed timezone/provenance when present; needed only for omitted create starts)

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Execution Boundary

For direct rate, accept CostRateCurrencyCode or proposal-only CurrencyName. Preserve a supplied code literally; resolve an explicit name through resolve_override_currency and scripts/resolve_override_type.py. Both inputs must agree. Names require one exact native mapping in the selected language. Updates preserve the saved currency; a supplied name is only a constraint. CurrencyName is never a native CSV column. Currency eligibility remains with Fusion; no override-history lookup or default is introduced.

Customer email is optional. Resolve the person by exact Fusion name, supplied person number or supplied email through the declared independent reads. When email is omitted, derive current primary email from Workers after exact identity resolution. Verify every supplied identity constraint and retain missing/shared native-email holds. The terminated/future search controls remain outside scope; earlier reports retain their frozen versions and verdicts.

This assisted skill prepares single or bulk Rate and Rate schedule creates at person, person/job or person/job/organization specificity, plus explicit rate or bounded end-date updates on an exact existing identity. Accept the Fusion person name, a supplied person number or email as identity input; customer email is optional. Use scripts/resolve_email_person.py with fresh complete same-environment references. An initial person may be resolved from Workers and its complete current primary emails through the declared Core REST route; no existing override is required. Retain the complete native export for current-state checks; repeated history for one PersonNumber is one email match. A unique supplied email resolves internal PersonNumber without requiring a name. Without supplied email, resolve the exact person first, then acquire the current primary email from Workers. For multiple distinct people, ask for the exact Fusion PersonDisplayName and independently acquire name facts through the declared Public Workers read; intersect by PersonNumber, never choose the first row. The existing name-choice helper supports name-only intake and snapshot-bound choices. Preserve shared-email cardinality after name selection and hold live handoff if it remains shared. Resolve PersonId internally from complete Public Workers identity projection when job/organization association needs it; do not demand customer IDs. Directory WorkEmail is not native email authority. Follow the optional-email identity workflow in ora_reference_lookups.md. No manual comparison export may supply lookup answers, and no fuzzy matching is permitted.

Accept a single proposal or ordered collection. Default Operation to create and omitted business method to Rate, matching Add Row. Do not convert a duplicate create into an update. An explicit update may change only HourlyCostRate or a nonblank bounded EndDateActive, preserving all other native cells from a fresh exact target snapshot. Identity/type/scope changes, ambiguous or explicit-null clears, extension and unconfigured flexfields remain held; delete is unsupported. A rule alone does not select extension. All writes still use the same native FSM/Core route: no task REST write, HDL, FBDI, standalone ESS or UI fallback is added. Source-backed preparation support is distinct from a successful target import; require terminal results and independent saved-state verification for every newly exercised branch.

### Schedule currency boundary

Historical saved rows contain schedule currency; the standard Rate-to-schedule transition cleared rate and currency in fresh acceptance, so its claimed currency-retention defect was not reproduced. The inspected native FSM validator separately rejects populated rate or currency on that branch (PJF_LCO_RATE_CURR_NOT_ALLOWED). Recognize currency-bearing UI/export rows when resolving schedule branch codes, including conflicting-code checks; do not borrow their currency as a new input default. A create requesting schedule currency, or an update whose preserved schedule target contains currency, holds as native_schedule_currency_unsupported. Preserve customer intent and the full target; do not clear currency to make it importable. Route this UI/import contract disparity to the SME. Source review explains the boundary but does not prove the target runtime label or a fresh failed import. Clean schedule creates with rate/currency omitted retain their supported route.

RV13 contradictory master-reference dates are skill-only constraint validation: the task UI exposes override From/To dates, not editable person-reference effective dates. Report the exact UI comparison as Not executed with this applicability reason; never substitute an override-date test or a code correction for an unavailable UI input.

### Number Contract

Parse rate inputs as exact finite signed decimals, including zero. Retain values already representable at scale 5 exactly. When excess fractional precision requires normalization, use `scripts/normalize_rate.py`: convert the original decimal string to binary64 once, capture that value exactly as Decimal, then round to scale 5 with ROUND_HALF_UP using decimal arithmetic. Observed UI values 1.123445 → 1.12345 and 1.234565 → 1.23456 agree with this conversion model; decimal-string HALF_UP or HALF_EVEN alone cannot reproduce both. Do not perform floating-point rate arithmetic or special-case a particular amount. Retain the original request, exact converter value, conversion basis and normalized value as provenance, never CSV columns.

Require precision 22/scale 5 capacity before and after normalization (absolute value less than 10^17). If binary64 conversion produces anything other than the original decimal's adjacent scale-five values, hold the request as precision loss rather than silently changing significant digits. Reject nonfinite/overflow inputs and never round overflow into range. A normalized negative zero maps to 0. Exact native-capacity values already within scale 5 remain supported without binary conversion; high-magnitude UI equivalence is not certified by these fractional probes. Use the helper again for Core captured-row comparison. This model fixes the observed S4 preparation defect; fresh import/export/UI evidence is still required before upgrading a live parity verdict.

The source entity contains a greater-than-zero comparator, while fresh target UI saves zero and negative rates. Do not invent a positive-only customer-input policy from this conflicting evidence or bypass server validation. Pass UI-valid finite values unchanged after the declared normalization through native FSM; native acceptance remains authoritative. If the importer rejects them, stop with the exact capability gap and no-change evidence rather than alter the requested rate or automatically retry. Neither source review nor a prepared ZIP certifies nonpositive import acceptance.

### Defaults and business-date context

Omitted method defaults to Rate; schedule selection remains explicit. Omitted organization on a selected job defaults only from a uniquely resolved same-person/job assignment; explicit blank requests job-only scope. Do not invent rate, currency, schedule or flexfield defaults. Record default intent at LCO.DEFAULTS, then resolve reference-dependent defaults at LCO.REFERENCES before mapping; do not report an unresolved default as applied.

For an omitted create start, ask for From Date and offer today's application date, then wait for the user's choice. Follow [From Date Resolution](ora-resource/ora_defaulting_rules.md#from-date-resolution) and use `scripts/resolve_from_date.py`; only an explicit today choice permits `--use-today` or batch `use_today=True`. Reuse the confirmed workflow business timezone first; otherwise enable `--discover-context --project-id <selected-project>` through the declared Core GET. Resolve one calendar per confirmed batch, freeze the user choice and result, and explicitly serialize StartDateActive. Supplied dates always win; batch requests accept StartDateActive or from_date and reject conflicting dates. Blank/null is invalid. Updates preserve their start identity. Missing choice holds as `from_date_required`; failed calendar acquisition holds as `default_context_unresolved`. Keep choice/calendar provenance outside CSV columns. A past override start alone does not request historical-assignment verification: after current association and native-key resolution, preserve it and defer historical eligibility to Fusion. Never demand history or substitute a later date solely to proceed. Separately, lookup activity may acquire its current application calendar through the same declared Core GET; that read never supplies or replaces an override start.

This is client-side business-date defaulting, following the expenditure-category pattern, not reliance on an omitted native CSV date. The entity expression `Date.valueOf(new Date(DBTransaction.currentDbTime.time).toString())` remains relevant to exact UI-default parity. An agreed business timezone establishes a usable business default; it does not alone prove the same Fusion transaction calendar context. Record that distinction and require actual import/export/UI evidence before upgrading a parity verdict. No Core timezone/authentication change is required.

For UI acceptance scope, inspect actual configured fields before selecting positive cases. Generic Attribute columns or a review-document placeholder do not establish an enabled DFF context. An absent context/segment is Not executed with an applicability reason, excluded from positive parity coverage; retain completed standard-field subcases separately. Configuration fixture creation requires a separate explicit request and its owning workflow. For configured character-field creates, follow [Configured character flexfield creates](ora-resource/ora_reference_lookups.md#configured-character-flexfield-creates) and `scripts/resolve_dff.py`; require actual registered metadata, known value-set constraints, native import and saved-state comparison before claiming parity. Missing metadata remains a concrete acquisition blocker. DFF updates are unsupported.

When separate UI acceptance is requested, use a fresh draft per negative condition and bind observations to the active row's actual person, BU, scope and dates. Wait for dependent reference resolution, inspect all entered and derived values, and isolate the intended invalid condition before attempting Save. An empty/unresolved selector is control-prevention evidence: cancel that draft rather than saving cached valid references. Obtain a no-change export after each negative before reusing its scope or starting a conflicting write. If an unintended record appears, retain it, report the failed no-change check and stop dependent negatives for reconciliation. These are acceptance-test controls, not a new FSCR UI execution route or authorization for application writes.

### Native update preservation

The native alternate key is business unit, person, job, organization and StartDateActive. Rate and EndDateActive are non-key values. Resolve exactly one current row at that specificity and materialize its complete 37-column snapshot; replace only explicitly requested supported fields. Blank job SetCode clears native PersonJobId and blank Name2 clears OrganizationId in the service handler, so blank cells cannot stand for preserving omitted values. Keep joined reference-date cells exactly as exported on updates; leave them blank for new creates unless a separately established contract requires them. Reading an explicit update's own target for preservation is different from copying a manual comparison record to resolve a new reference. Existing-record overlap at a distinct start identity is context for Fusion, not a preparation blocker. Reject multiple updates to one identity in a package. Do not change identity or turn an update with no target into create. Native errors, usage warnings and partial effects require reconciliation, not automatic warning acceptance or retries.

## Required Read Order

Read this manifest and Runtime Rule Execution below, then the shipped registry and its reachable source headings in this order:

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_defaulting_rules.md
3. ora-resource/ora_dependency_readiness.md
4. ora-resource/ora_reference_lookups.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

## Native Package and Workflow

Read source provenance alongside its owning rules: ora_reference_lookups.md for reference/type encoding, ora_defaulting_rules.md for dates and numbers, ora_design_enforcement.md for execution limits, and ora_error_handling.md for native diagnostics. These source notes do not grant another execution route.

The observed source FSM format contains PJF_LABOR_COSTING_OVERRIDES.csv and ASM_SETUP_CSV_METADATA.xml, one override object and import sequence 0. The source observation declared package release 11.13.27.01.0; it is historical format evidence, not a required or validated 26.10 target release. Acquire a fresh same-task native template through shared.setup-export.task-level-export before assembling a runtime package, including for 26.10 backports. Preserve the target's exact metadata, header order, quoting and date/number dialect; never copy source-release ASM metadata or manufacture metadata from this header:

```csv
"PersonNumber","Name","JobCode","StartDateActive","EmailAddress","EffectiveStartDate","EffectiveEndDate","EffectiveStartDate1","EffectiveEndDate1","Name1","SetCode","Name2","EffectiveStartDate2","EffectiveEndDate2","CompRuleSetName","OverrideType","RateScheduleName","HourlyCostRate","CostRateCurrencyCode","EndDateActive","SetCode1","AttributeCategory","Attribute1","Attribute2","Attribute3","Attribute4","Attribute5","Attribute6","Attribute7","Attribute8","Attribute9","Attribute10","Attribute11","Attribute12","Attribute13","Attribute14","Attribute15"
```

Name is the business unit, Name1 the job display name, Name2 the organization name, SetCode the job set and SetCode1 the organization set. The three EffectiveStartDate/EffectiveEndDate pairs describe person, job and organization references; they are not override dates. Do not infer their writeability from export presence.

Begin with router.implementation-router and the active task-bound project. At LCO.REFERENCES resolve exact person identity, native email, job/organization labels and sets, selected type, conditional currency/schedule/rule and current state through the declared reads. Version 0.3.11 obtains the native type solely by matching the business meaning in authoritative PJF_EMP_RATE_OVERRIDE_TYPE through core.fusion-api.apps-common.lookups and the existing Core REST CLI. An empty override baseline is not a missing type reference. Existing override exports never define type mappings; they remain authority for identity/current state, exact-identity duplicate protection and update preservation. Execute `scripts/resolve_override_type.py` for branch encoding and conflict rejection, as described in [Native type conflict resolution](ora-resource/ora_reference_lookups.md#native-type-conflict-resolution), and repeat it when checking the final upload rows during the installed Task Hook before preview. Use one complete fresh lookup acquisition per batch, bound to selected environment/language/application calendar. No private framework imports, static native-code fallback or override-history inference is permitted. Use the independently acquired current-state baseline for exact-identity/update checks and never use a manual comparison record as lookup authority. Preserve original inputs, reference facts, defaults, normalization and all before/after native cells. Route one selected package through existing Core capture/approval; no task-specific receipt or additional approval envelope is needed.

### Calendar discovery request policy

Before using the optional date helper's discovery mode, resolve the REST framework version from the selected owning workflow's documented policy and pass `--framework-version <resolved-version>`. For batch preparation pass the same value as `framework_version=resolved_version` to the task-local date helper. Missing/invalid policy holds only discovery before any I/O. The helper forwards that value through the public Core CLI; it never imports framework functions or chooses a numeric default. Explicit dates, updates and confirmed-calendar paths require no discovery header and keep their existing behavior.

### Source ZIP preparation and Core handoff

Use the workflow-supplied `not_before` boundary defined in ora_reference_lookups.md for all reference helpers and final captured-row validation. Capture it before reference acquisition for this preparation; retain it in the selected project/task context, never a CSV column or Core configuration. Reference age alone does not expire evidence after five minutes. Changed target/request/reference facts or a new preparation require the owning workflow to reacquire affected evidence and revalidate before preview. Preserve the installed Core approved-artifact flow after approval; do not rerun reference checks merely because time has passed.

1. Acquire fresh same-environment template and populated exports through shared.setup-export.task-level-export. Retain independent lookup authority and matched reference facts for each business input. Exclude manual comparison records as reference authority. Freeze the selected rows, dates/timezone, defaults and source provenance.
2. Evaluate all six resources for every selected row. Resolve final person/job/organization specificity before rejecting repeated exact native identities. Different start identities may overlap without blocking preparation; Fusion owns overlap eligibility. Different person names that resolve to the same person and the same scope/start are the same identity; different specificity is not. Explicit updates preserve their exact own target; record overlap as deferred context. Report every affected row; never silently omit failures or split one selected request into individual imports. Correct failures or explicitly select a valid subset.
3. Prepare and save **one task-owned native source ZIP before starting Core validation**. This is an existing customer source artifact; The installed Core owner controls persistence and integrity of its protected upload, preview and approval artifacts. Preserve fresh template metadata bytes and exact header/dialect. Write selected create or explicit complete-snapshot update rows, one per identity in request order. Never copy manual comparison rows or unrelated baseline rows. There is no one/four-row limit. Retain one metadata and one CSV member; verify every mapped cell. Absent/blank rule maps blank on create; update omissions preserve snapshot values. No native default is implied by a blank cell.
4. Record sanitized business-to-native mapping, reference provenance, source member counts and source artifact path as ordinary task evidence. Hand the unchanged original ZIP, exact project/task/target context and sequence to the installed core/data-loader/SKILL.md workflow. That owner controls its final immutable upload artifact, Task Hook evidence, preview, single artifact-specific approval and protected artifact/envelope persistence. Do not create substitute approval evidence or require a retained process. Original source evidence does not constitute approval.
5. During the installed Loader's Task Hook, evaluate its exact final native upload artifact against these resources before preview, including every row and batch check, and return complete ordered ruleResults. Retain the original frozen business proposals and independently acquired lookup evidence. Bind each CSV member/row position to its proposal by comparing every prepared native cell, row count and request order with the task mapping. Evaluate the supplied identity and any optional EmailAddress against that bound proposal and independent identity evidence; a derived email must match the selected worker’s current primary email; only the native email belongs in the CSV. Hold any missing binding, extra/reordered row or differing value. Compare direct-rate currency to the unchanged supplied code, independently name-resolved code or preserved target using scripts/resolve_override_type.py and its conditional currency_evidence; use scripts/resolve_rule.py for exact rule identity. Currency validity, rule-date coverage, existing-record overlap and historical assignment eligibility remain deferred context, not Task Hook failures. No currency-history lookup is permitted. Do not rewrite the final artifact. Present the owner's prescribed approval report and use its single approval workflow. After approval, that owner verifies saved artifact integrity and target/Run Book context without rereading original sources, repeating lookups or rerunning task rules. Missing or changed protected state or changed business intent requires fresh validation and approval; a process restart alone does not invalidate intact persisted state.
6. Submit the selected rows together once. Retain returned submission and underlying execution identifiers with their types, terminal status, row results and sanitized errors using the owning executor's supported outputs. After stable terminal results, independently export the imported identities through shared.setup-export.task-level-export. Require all selected rows to match the intended business data and mapping, with no unrelated changes, before claiming import success. When UI acceptance testing is requested, reopen the records directly in Fusion using the available UI tools as a separate acceptance activity; do not route UI actions through FSCR or substitute UI writes for the FSM import. Missing UI readback blocks the UI-parity claim, not an otherwise verified native import result. Reconcile ambiguous or partial outcomes through supported reads; never blindly retry an import.

For the conditional Public Workers identity read, this task's already selected FSM Data Loader workflow owns the REST framework-version policy. Use the REST-Framework-Version policy documented in core.data-loader/SKILL.md, and forward that value through the standard Core REST client's REST-Framework-Version header after the offering compatibility preflight. Use the documented workflow/CLI contract; do not import internal framework functions or read internal constants. Consuming that contract does not initiate a data load or authorize submission. Missing or contradictory Core policy blocks the read; do not choose a pillar version or borrow the task-export service-default contract.

Preparation alone authorizes no submission. Import authority comes from the active customer request and the existing Core approval workflow. Retain actual execution receipts when returned; do not invent a pre-submission receipt requirement.

FSM requires a nonblank native email resolving to exactly one person; this is distinct from customer intake. Customer EmailAddress is optional. Resolve exact person identity first when it is omitted, then derive the current Workers primary email. Verify a supplied email against independent native facts. Name or PersonNumber does not bypass a missing/shared native email. Do not invent/substitute email, modify HR data or retry a known collision.

Apply the owning native-email execution gate to creates and updates: an independently evidenced blank native EmailAddress holds live handoff as `native_person_email_required`. Retain the blank; do not ask the consultant to supply a substitute. When the user requests an SME disparity package, source preparation may still produce a clearly labelled **diagnostic ZIP — not released for import** after all input, independent mapping, metadata, identity/scope, date-format/order, exact-identity duplicate and preservation checks pass. Keep preparation and execution results separate under [native email mapping](ora-resource/ora_reference_lookups.md#native-email-mapping-after-name-resolution). This is not a skill-mapping failure, a backend fix, a Core validation override or permission to submit/retry a known failing request. Any requested backend reproduction still needs a separately established supported diagnostic execution contract.

## Channel Assessment

| Channel | Import | Export | Runtime boundary |
|---|---|---|---|
| FSM | Single/bulk Rate and Rate schedule creates, independent job/organization scope, optional resolved rule; explicit rate/bounded-end updates with full preservation | Native template and populated export | shared.setup-export.task-level-export and core.data-loader; success requires terminal results/readback |
| CSV | Selected create/update rows in one source; exact operation retained outside CSV because identity matching is native | Native 37-column template | Transport inside FSM; no independent write route |
| ESS | Standalone job unverified | Supporting FSM export process only | Use only the declared FSM orchestration |
| REST | Task-specific writes unverified | Authoritative PJF_EMP_RATE_OVERRIDE_TYPE Standard lookup, Public Workers identity/assignment child, jobsLov, departmentsLov and rateSchedules reads; override state remains task-export based | Existing Apps Common Lookups/Core REST CLI workflows and selected framework/query preflight; no framework Python imports or inferred writes |
| FBDI | Unverified | Unverified | No task-specific template |
| HDL | Unverified | Unverified | HR dependencies do not establish an override loader |

## Simple Sandbox Happy Path

Acceptance status is execution-specific. Do not treat earlier preparation, a compiled registry or these instructions as proof of a live create, bulk import or saved-state parity.

> Create one person-level labor costing override in my sandbox for email worker@example.com, business unit Clinical BU, starting 2026-10-06 and ending 2026-10-31, using a direct hourly cost rate of 42.50 USD. Use documented defaults for optional fields.

These are synthetic examples. The author must replace the email and BU with eligible sandbox references and choose an unused interval through declared reads. The skill independently resolves the native person number and resolves native primary email and verifies any supplied email against independent Workers primary-email or task-export facts. Use the Fusion person name when it is the supplied selector or when email matches multiple people. Derive the exact direct-rate OverrideType code from certified target evidence; never guess it from its UI label. No job, organization, schedule, extension or flexfield is requested. Native importer defaulting is not certified: populate the start with a supplied date or the declared resolved business date, and confirm how optional blanks are represented before package approval. Expected success is one accepted row plus independently matching readback and no unintended rows. Keep fixtures, approval, receipt and actual observations private. Fix a concrete failure and rerun this same case only after reconciling possible prior submission.

## Runtime Rule Execution

Use this task's shipped `ora-resource/ora_rule_registry.json` and its owning
Markdown sources for assisted execution. Development compilation and generated
plan checks do not run during setup execution. A ready flag alone is not proof
of source consistency or permission to act.

1. Select exactly one schema-version 3.0 task matching this manifest's task
   code and name. Require task and node readiness `ready` with no blocking
   reasons. Incomplete contracts, TBDs and unresolved source findings hold the
   affected operation; do not use a readiness override or repair rules at runtime.
2. Before external calls, verify unique node IDs, a valid start node, supported
   action types (validate_input, resolve_dependency, reference_lookup,
   apply_default, design_enforcement, evaluate_result, execution_gate,
   error_handler and terminal), existing prerequisites and transition targets, terminal nodes
   with no outgoing transitions, and a graph with no cycles or unreachable rules.
3. Read every reachable source file and heading under this task's ora-resource.
   Compare its Rule ID, sequence, action type, execution route, applicability,
   prerequisites, failure policy and outcomes with the owning Task Nodes row.
   Require each named resolver's unique definition in ora_reference_lookups.md.
   A missing source, stale anchor, undefined resolver or mismatch stops execution.
4. Start at start_node. Require each prerequisite to have passed in this run;
   comma-separated prerequisites are an AND join, never alternatives. Then
   evaluate applicability, and apply only the owning source rule. Reference
   lookups use only their declared read through the selected Core capability,
   including pagination, matching and output mapping. Defaults require their
   documented condition and override policy. Never infer another lookup or write.
5. Record the observed declared outcome and follow exactly transitions[outcome].
   Unknown outcomes stop. End at the selected terminal. A validation terminal or
   execution gate does not grant approval, submit a mutation or prove persistence.
   The task-specific execution contract in this manifest remains the only permitted handoff.
6. Retain a sanitized task-local run record with exact task code/name, status,
   current/terminal node and action type, completed path and outcomes, request
   fingerprint, resolver/default evidence references, blockers, returned execution
   identifiers, verified effects and one safe next action plus resume context.
   Exclude credentials, tokens, raw payloads, protected responses, opaque links
   and ETags. On resume, compare request/target/baseline bindings, refresh
   time-sensitive evidence and reconcile uncertain mutations through reads.

Preserve all task-specific scope holds, preparation checks, exact preview and
approval gates, once-only execution and independent verification. This guidance
selects no new execution route and cannot turn an incomplete contract or an
unrun live case into supported production behavior.
