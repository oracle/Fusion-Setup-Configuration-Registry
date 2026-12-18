---
skill_id: "erp.financials.transaction-tax.manage-tax-statuses"
name: "Manage Tax Statuses Setup Task Guidance"
description: "Guides users through preparing new Oracle Fusion Tax Status candidates, including automatic Business Unit EnterpriseId lookup for BU-specific status requests."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_TAX_STATUSES"
task_name: "Manage Tax Statuses"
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
version: "0.2.7"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "target_environment"
  - "target_origin"
  - "regime_effectivity_and_subscription_evidence"
  - "status_identity"
  - "setup_data_artifacts"
  - "business_unit_name"
  - "boss_oauth_configuration"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "resolved_business_unit_enterprise_id"
  - "tax_status_csv_candidate"
  - "validation_checkpoints"
  - "preflight_diagnostic"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-statuses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-statuses/current/"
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
side_effects:
  - "Performs read-only BOSS and Fusion REST lookups of tax regime, tax, regime subscription, status, and BU/first-party profile identity using the declared clients."
  - "Writes the status input and candidate CSV ZIP to the active project workspace."
required_privileges:
  - "Fusion privileges to read BOSS tax regime, transaction tax, regime subscription, and tax status views"
  - "Fusion REST read access to subscriptionBusinessUnits and partyTaxProfiles for BU/first-party organization cross-checks"
---

> **BOSS execution route:** Use the [existing common-core client procedure](../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

# Manage Tax Statuses Setup Task Guidance

Before lookup, candidate preparation or import, apply the parent's
[security and execution boundary](../SKILL.md#security-and-execution-boundary).
Pass the selected environment properties explicitly, keep candidate files in one
selected project, and follow Data Loader's own preview and approval contract.

Production and nonproduction targets are eligible for Create and the restricted
Update flow. Require an explicit environment classification and the same
target-identity, reference, candidate-validation, Run Book, and Data Loader
preview and approval gates for both.


## GCO, BU and Legal Entity ownership

Apply the shared [subscription owner mapping](../ora-resource/ora_tax_identity_and_duplicate_validation.md#subscription-owners-and-configurable-values).
GCO, BU/OU and LE/FIRST_PARTY are supported classes even without a historical
live test. Resolve each subscriber and parent by its own target identity; never
substitute a same-named BU for an LE. Use the current template's dedicated
LegalEntityIdentifier carriers for LE ownership and usage. Preserve supplied
subscription options, views, flags and dates; historical examples are not an
allowlist. Validate actual target identity, eligibility and fields; record
untested coverage separately from mapping/identity failures.

## Source values and defaults

Follow the functional-area rule in [`../SKILL.md#explicit-csv-values-and-validation-prompts`](../SKILL.md#explicit-csv-values-and-validation-prompts): documented or user-confirmed defaults fill blank or omitted cells only. Preserve a populated, supported source value even when it differs from a default; that difference alone is not an error, blocker, or reason to skip setup. If a specific validation or Fusion row error rejects a supplied value, identify the task, row, exact field, supplied value, evidence, and proposed replacement, then ask whether to override that field and continue. Do not silently change values or make skipping the object the default option. Preserve the system-controlled `RecordTypeCode=USER_DEFINED` exception and resolve target-owned identifiers only through the declared target lookup.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Tax Statuses` under `Transaction Tax`.

## Setup Task Skill Contract

- task_code: `ZX_MANAGE_TAX_STATUSES`
- task_name: `Manage Tax Statuses`
- parent_skill_id: `erp.financials.transaction-tax`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Transaction Tax`
- functional_area_code: `FIN_APPLICABILITY_ZX`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill whenever a user asks to create, prepare, validate, export, import, update, or troubleshoot a Tax Status under `Transaction Tax`, including requests phrased as a BU-specific or business-unit-owned status. Do not wait for the user to name this skill or provide an EnterpriseId. If the exact regime, tax, status code, and owner key already exists once, treat the request as an update and permit changes only to `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; preserve every other existing value, including the exact `TaxStatusName` from the matched row. Missing or blank existing name is a hard pre-ZIP blocker; never substitute the status code or an empty value on update. Zero exact matches routes to create; multiple or ambiguous matches block. When the requested owner is a business unit (OU), resolve its EnterpriseId automatically from the target Fusion environment before building the candidate.

UI editability does not expand the Data Loader update allowlist. Block requests to change any other existing-status field before candidate ZIP creation; do not infer import support from the edit form or widen the allowlist without source-backed importer evidence.

When this skill is invoked as part of a coordinated Tax → Status → Jurisdiction → Rate/Recovery Rate request, consume the parent workflow's supplied status inputs and sanitized same-run context. Do not request values already provided or pause for a conversational handoff. If a genuinely required value or this task's readiness gate is unresolved, return it as a blocker to the parent before any chain write.

After an accepted Status import in a coordinated chain, return its request identifiers to the parent workflow for background monitoring. Do not wait for the user to ask for status; the parent advances only after terminal success, row-error review, and target-state verification. Follow [the parent monitoring guidance](../SKILL.md#coordinated-import-monitoring).

When creating or updating a Run Book, keep `Manage Tax Statuses` at sequence 3 from the Transaction Tax fixed sequence. Do not renumber it when other transaction-tax tasks are omitted; follow the fixed sequence policy in the parent [Transaction Tax Implementation Guidance](../SKILL.md).

## Setup Task Metadata

- Task name: `Manage Tax Statuses`
- Task code: `ZX_MANAGE_TAX_STATUSES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Comments

- **BOSS views/objects:** Uses `taxRegimes/$views/taxRegimeDetail`, `taxRegimeSubscriptionDetails/$views/regimeSubscriptionDetail`, `transactionTaxes/$views/transactionTaxDetail`, and `taxStatuses/$views/taxStatusDetail` for regime, owner, parent Tax, and status checks.
- **Fusion REST APIs:** Uses `subscriptionBusinessUnits` and `partyTaxProfiles` for BU/first-party identity resolution through the approved shared clients.
- **Import route:** Uses FSM through `core.data-loader`; `businessObject` is blank in this task manifest. Resolve the task object and template through the selected Run Book/Data Loader workflow.
- **Additional details:** Existing-row updates are limited to `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`. Do not infer additional update support from UI editability.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. For Create, obtain only the same-task template/spec ZIP with `shared.setup-export.task-level-export` (no `--data`). For Update, obtain a current populated task export only after applying every supported exact-key filter required by this task; stop if the filter contract cannot isolate the intended row. Never use a populated export to prepare a create.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Transaction Tax`
- Setup task name: `Manage Tax Statuses`
- Setup task code: `ZX_MANAGE_TAX_STATUSES`

## Build a tax status CSV ZIP from user input

Collect `target_environment`, the exact HTTPS `target_origin`, `tax_regime_code`, `tax`, `tax_status_code`, `effective_from`, and `owner_type`. For a **create**, use only the same-task template/spec ZIP; if `tax_status_name` is omitted, set it to the exact `tax_status_code` and preserve an explicitly supplied name. For an **update**, never apply this create default: first obtain a current populated task export filtered by exact regime, Tax, Status code, owner, and effective row identity when needed. Require one exact 44-column row; preserve its `TaxStatusName` and every non-target value, cross-checking the name and identity against the same-run complete BOSS status lookup. If the export cannot apply all required filters or yields zero/multiple target rows, block before ZIP creation. Do not accept a requested name change. The owner is `GCO`, `OU`, or `LE`; OU requires the exact `bu_name` and its resolved `enterprise_id`, and LE requires `legal_entity_identifier`.

Honor the user-provided Tax code as entered. Before building any ZIP, use the existing common-core BOSS client with assisted instance-metadata interpretation in the parent [BOSS read procedure](../references/boss-read-workflow.md). Resolve the exact regime, regime subscription, parent Tax, and Tax Status resources and searchable identity fields from the active target's TaxSetup OpenAPI. Prefer `taxRegimeSubscriptionDetailsView` when its live schema supplies regime, first-party ID, parent ID, view/subscription option, and effective-date fields; never assume a root collection or saved view has the same fields. The agent must verify the GET path, exact-key filter, response mappings, approved HTTPS origin, and pagination controls. Keep every fresh read in the same workflow run; do not reuse historical receipts. Require one exact regime and its effective dates, then require the parent Tax to match the exact regime and owner. Search each exact Status code, paginate fully, then compare regime + Tax + code + owner locally. Zero exact composite matches routes to create. One exact match routes to update, restricted to `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; preserve every other existing value. Multiple matches, missing required fields, metadata mismatch, or incomplete pagination block before ZIP creation. Never print, pass as a command argument, or persist tokens; persist sanitized results and contract metadata only. [SRC-BOSS-TAX-REGIMES; SRC-BOSS-TAX-STATUSES]

### Instance-resolved BOSS contract for the identity chain

Use the existing common-core client call chain in the assisted metadata procedure for each regime, regime-subscription, parent-Tax, and Status lookup. The agent reads current resource metadata through the existing client and chooses only an advertised GET path. Do not hardcode a deployment, locale, or `$views` endpoint, and do not fall back to a direct request when contract discovery fails. Keep all required reads and pages in the same workflow run. Resolve these semantic resources and fields from live metadata:

| Check | Ordered resource candidates | Exact filter | Required response fields |
|---|---|---|---|
| Tax regime | `taxRegimes`, `taxRegimesView` | Exact `code` | `code`, `effectiveFrom`, `effectiveTo` |
| Regime subscription | `taxRegimeSubscriptionDetailsView`, `taxRegimeSubscriptionDetails` only when its live schema supports every needed field | Exact searchable regime code | Regime code, first-party organization ID, parent first-party organization ID, view/subscription option, `effectiveFrom`, `effectiveTo` |
| Parent Tax | `transactionTaxesView`, `transactionTaxes` | Exact user-supplied Tax | `tax`, `taxRegime.code`, `contentOwner.id`, `effectiveFrom`, `effectiveTo` |
| Tax Status | `taxStatusesView`, `taxStatuses` | Exact Status code | `code`, `taxRegimeCode`, `tax`, `contentOwnerId`, dates, and fields required for any permitted update |

A candidate resource is usable only when OpenAPI confirms all required fields and the exact filter field is searchable. Complete pagination before deciding create versus update. Persist sanitized row counts, contract metadata, and exact composite outcomes; never persist tokens or unrelated raw rows. For GCO, require `ContentOwnerPartyTypeCode=GCO`, parent-Tax owner ID `-99`, and one effective subscription row with first-party and parent first-party IDs both `-99`; leave BU and Party owner fields empty. Do not infer GCO eligibility from `viewOptionsCode=VFC` alone. A requested Status period must fit within both the fresh regime and subscription intervals.

For every BU/OU-owned request, resolve the exact user-provided BU name through `subscriptionBusinessUnits` and require exactly one exact-name match with a nonblank `EnterpriseId`. Populate the CSV `EnterpriseId` only from that response. Never substitute `BusinessUnitId`; verify any user-supplied EnterpriseId against the resolved value and stop on mismatch, zero/multiple matches, or missing data. [SRC-REST-SUBSCRIPTION-BU; SRC-CODE-STATUS-AMIMPL]

Execute the lookup through `core.auth.fusion-oauth-authentication` and the shared `fusion_auth.fusion_rest_json` helper, using a read-only GET to `/crmRestApi/resources/11.13.18.05/subscriptionBusinessUnits` with the exact-name `q=Name='<BU name>'` criterion. Request or retain `BusinessUnitId`, `Name`, `EnterpriseId`, and `FinancialsBusinessUnitId`; never print or persist credentials or access tokens. [SRC-REST-SUBSCRIPTION-BU]

Require the exact parent-Tax existence receipt after regime and subscription checks. Validate the full requested status effective period against both the matched regime effective dates and the matched regime-subscription effective dates. If either interval is missing, ambiguous, or does not contain the requested period, report which boundary failed and stop before ZIP creation.

For every owner type, include the instance-resolved regime-subscription contract read in the same BOSS read pass. Match the requested BU/LE through its own OU/FIRST_PARTY profile to `FIRST_PTY_ORG_ID` through the validated REST mapping; verify regime, subscription option and effective dates against target-pod-confirmed view fields. Apply these rules: Common Configuration permits GCO only; emit no BU name, BU ID, or Party owner fields for GCO. Common Configuration with Party Overrides permits GCO or the subscribed BU/Party; emit only the fields for the selected owner. Party-Specific Configuration permits only the subscribed BU/Party and rejects GCO. If the target view omits configuration type, the directly matched effective GCO root row with both first-party IDs set to `-99` is accepted as GCO eligibility, as verified by the live test; do not infer eligibility from `VFC` alone. OU/LE still require explicit configuration type and the matching first-party identity. Parent-first-party override modes are blocked unless separately mapped. Clearly report the regime, owner, option/date, or identity mismatch and stop before load. [User-provided Functional Overview PPT, slides 4–7; user-provided BOSS view contract; Manage Tax Statuses live test]

Resolve a BU name to its first-party organization ID with the supported REST chain in `ora-resource/ora_reference_lookups.md`: exact BU name to `subscriptionBusinessUnits.BusinessUnitId`, then query `partyTaxProfiles` by `PartyId=<BusinessUnitId>`. `PartyName` can be null for OU profiles, so do not use it. Require one `PartyTypeCode=OU` row whose `PartyId` equals the BU `BusinessUnitId` and whose `PartyTaxProfileId` equals the BOSS subscription's `FIRST_PTY_ORG_ID`. Keep `EnterpriseId` for the FSM owner field; it is not the tax profile ID. Confirm the mapping in the target pod and block ambiguous or mismatched IDs.

Use the resolved `EnterpriseId` together with the exact `bu_name` in the status candidate. If regime, subscription, status, or owner evidence is unavailable or unauthorized, clearly identify the failed check and do not build a candidate.

Place those values in a JSON object in the project workspace and run:

```text
python3 pillars/erp/financials/transaction-tax/manage-tax-statuses/scripts/build_status_zip.py \
  --template <exact-same-task-template.zip> \
  --input <noship-run-dir/status-input.json> \
  --preflight <noship-run-dir/status-preflight.json> \
  --output <noship-run-dir/status-candidate.zip> \
  --diagnostic-output <noship-run-dir/submission-result.json>
```

The builder accepts input files only from the active project workspace or this task's `noship/tests/manage-tax-statuses/runs/` tree. Persist the candidate ZIP and diagnostic only beneath an active project's `artifacts/`, `exports/`, `baselines/`, `decisions/`, or `blueprints/` directory, or beneath this task's `noship/tests/manage-tax-statuses/runs/<run-id>/` directory. It rejects traversal, symlinked path components, and existing output files, and publishes outputs with exclusive, no-follow creation.

For an update, `--existing-row` is required. It must contain the exact 44-column row from a current task-level data export filtered by the complete target key: regime, Tax, Status code, configuration owner, and effective row identity when necessary. Require the exporter to accept all filters and the result to contain one exact target row. The builder cross-checks composite identity, name, and dates against the same-run BOSS receipt, then changes only the permitted fields. Do not construct an update ZIP from the template alone, a broad export, or BOSS-only values. For create, omit `--existing-row` and perform no populated export.

The builder preserves all 32 template members and supports multiple create rows in one `ZX_TAX_STATUS.csv`, with the exact 44 exported columns; unrelated CSV members remain header-only. Single-record create/update input remains supported. Multi-record packages currently support creates only; submit updates as separate single-record candidates so each existing row's update restrictions and preservation evidence stay isolated. Batch input is `{"records":[<create request>, ...]}` and batch preflight is `{"records":[<matching sanitized receipt>, ...]}`; pair requests and receipts by array position. Every row requires fresh regime, subscription, parent-Tax, complete status-composite, and owner preflight. The status-search receipt must identify the same workflow run as the regime-subscription receipt. All rows must target the same Fusion environment. The builder rejects repeated regime/Tax/status/owner composite identities and overlapping default-status periods for the same regime, Tax, and owner within the package. It refuses an existing output or diagnostic file and emits sanitized diagnostics without tokens or raw BOSS payloads. Oracle documents CSV setup packages for bulk setup data and editing record rows ([Oracle CSV package guidance](https://docs.oracle.com/en/cloud/saas/applications-common/25d/oafsm/export-and-import-csv-file-packages.html)). The builder's batch support does not guarantee that Fusion will commit every valid row when another row fails; task-specific partial-success behavior remains unverified. Submit only through `core.data-loader`, then reconcile each row against the loader's row-level result and fresh Tax Status reads. [SRC-FSM-PACKAGE]

For example, the batch input is:

```json
{"records": [
  {"operation": "create", "tax_regime_code": "...", "tax": "...", "tax_status_code": "...", "effective_from": "YYYY-MM-DD", "owner_type": "GCO", "target_environment": "...", "target_origin": "https://..."},
  {"operation": "create", "tax_regime_code": "...", "tax": "...", "tax_status_code": "...", "effective_from": "YYYY-MM-DD", "owner_type": "OU", "bu_name": "...", "enterprise_id": "...", "target_environment": "...", "target_origin": "https://..."}
]}
```

The preflight file uses the same `records` array shape and order, with one complete receipt per candidate row. All receipts must come from the same BOSS read workflow run. Store both files, the candidate ZIP, and diagnostics in the run's `noship` directory.

For every row, the preflight receipt requires one exact regime match with effective dates; complete status-code pagination and composite identity fields; zero exact matches for create or one for update; regime-subscription evidence from this run's BOSS read set; and, for OU, one exact BU-name-to-EnterpriseId and first-party profile match. The same-run `tax_identity` receipt must prove exactly one matching parent Tax under regime and owner. Each candidate effective period must fit within regime and subscription effectivity. The required `regime_subscription` fields and configuration-to-owner rules are defined in `ora-resource/ora_reference_lookups.md`. Missing, stale, ambiguous, ineffective, disallowed, or mismatched evidence blocks the entire ZIP before creation. Credentials, bearer tokens, raw authorization headers, full BOSS responses, and unrelated customer records are prohibited from receipts. Preserve supplied values except `RecordTypeCode`, which is always overwritten with hard-coded `USER_DEFINED` on every serialized create or update row. Never honor a user, CSV, or exported value for that field. When omitted on create, default `TaxStatusName` to `TaxStatusCode`, `Language` and `SourceLang` to `US` when a translation row is requested, and `DefaultStatusFlag` to `N`. If either `language` or `source_lang` is supplied for a create, the builder writes one linked row to `ZX_TAX_STATUS_TRANSLATION.csv`, defaults the other language value to `US`, and uses the serialized `TaxStatusName`; for GCO, keep `PartyNumber` blank. Translation rows are currently supported only for GCO ownership. The exact task-template relationship columns are structural evidence; Data Loader validation and post-load target readback remain required to confirm Fusion acceptance. If the resolved `DefaultStatusFlag=Y`, preserve explicit default-flag dates and fill each omitted `DefaultFlgEffectiveFrom`/`DefaultFlgEffectiveTo` from the matching status `EffectiveFrom`/`EffectiveTo`; with `N`, leave omitted default-flag dates blank. For an exact existing status, update only the permitted business fields `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; always serialize the task-controlled `RecordTypeCode` as `USER_DEFINED`. Default-flag overlap against existing target records and Fusion import acceptance remain subject to governed validation; the candidate is not proof of acceptance. Keep successful candidate details, hashes, and command output internal for the Data Loader route; show only errors or blockers that need user input. For test runs, store inputs, receipts, candidate ZIPs, diagnostics, and reports only under `pillars/erp/financials/transaction-tax/noship/tests/manage-tax-statuses/runs/<run-id>/`. [User direction; same-task template metadata; SRC-CODE-STATUS-EO]

Before Data Loader validation or import, inspect the selected current Run Book and locate the `Manage Tax Statuses` task. Select an exact matching Data Loader task, using its task context bound to `ZX_MANAGE_TAX_STATUSES`; prefer an Open Data Loader task when one exists, otherwise use the exact Completed Data Loader task. A Completed task row is eligible and is not, by itself, a blocker. If a same-name Manual task is open while the exact Data Loader task is Completed, select the Data Loader task. Do not ask the user to create, reopen, or activate a task solely because its status is Completed. Stop if no matching Data Loader task exists, the task context is not bound to the required task code, or multiple matching Data Loader tasks make selection ambiguous. Do not substitute direct REST, browser actions, or one-off overrides. Once selected, run the rules in `ora-resource/` and hand the immutable candidate to `core.data-loader` using the selected Run Book binding. Data Loader owns the internal preview, import, status monitoring, and reconciliation. Follow core.data-loader's current session approval contract: a create/update request authorizes validation; present its required preview and obtain approval bound to that preview before submission, unless that contract accepts an explicit same-request bypass phrase. Do not add a second pillar-level approval after Data Loader approval. The `TaxStatusServiceAMImpl.importData` path resolves the owner and uses alternate-key matching. Per user direction, an exact existing status can update only `EffectiveTo`, `DefaultStatusFlag`, `DefaultFlgEffectiveFrom`, and `DefaultFlgEffectiveTo`; the separate Rapid Implementation PL/SQL path does not broaden this allowlist. Field behavior still marked TBD in these resources remains unresolved until controlled same-task evidence is available. [TC-010 historical successful load using a Completed Data Loader task; SRC-CODE-STATUS-AMIMPL; SRC-CODE-RI]




## Explicit CSV values and validation prompts

Treat every populated business-data cell in a user-provided CSV as an explicit user value for that field. Preserve it in the matching task column, including codes, names, subscription options, flags, view rows, effective dates/end dates, language, precision, percentages, and other supplied business fields. Do not replace it with a screenshot value, task default, target default, recommendation, or value inferred from another field. Resolve target-owned identifiers and required serialization mappings only through this task's declared workflow; those lookups validate or map identity and do not authorize changing supplied business data. Apply a documented default only to a blank or omitted cell. `RecordTypeCode` is a hard-coded exception: always serialize `USER_DEFINED`, overwriting any prompt, CSV, export, or other source value on every applicable create or update row.

Ask the user about a supplied value only when a specific validation finds it missing where required, malformed, unsupported, ambiguous, conflicting, or incompatible with a documented task rule. State the file/row/column, supplied value, failed rule, and evidence, then ask only for the needed correction or disposition. Do not ask the user to reconfirm a valid CSV value because it differs from a default or target profile. Never silently coerce, discard, or substitute a supplied value. If a task permits a user-authorized validation override, preserve the value and record the override; otherwise block that field until corrected. Questions about adding a separate parent/setup object are scope decisions: when the requested CSV/operation already includes that object, do not ask again whether to include it or ask the user to repeat its values.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `target_environment`
- `target_origin`
- `regime_effectivity_and_subscription_evidence`
- `status_identity`
- `setup_data_artifacts`
- `business_unit_name` when the owner is OU
- `boss_oauth_configuration` with a configured `boss_scope`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `resolved_business_unit_enterprise_id` when applicable
- `tax_status_csv_candidate`
- `validation_checkpoints`
- `preflight_diagnostic`
- `skill_run_record`
- `token_usage_record`


For Tax and Status FSM packages, logical `LE` ownership serializes as
`ContentOwnerPartyTypeCode=FIRST_PARTY`, not `LE`; retain the resolved
`LegalEntityIdentifier`. See the shared
[FSM owner wire mapping](../ora-resource/ora_tax_identity_and_duplicate_validation.md#fsm-legal-entity-owner-encoding).
Keep preflight owner class `LE` and verify its FIRST_PARTY profile and subscription.

## Required identity and duplicate checks

If `TaxStatusCode` is missing and the confirmed Tax/Regime context plus requested status meaning support a readable proposal, propose a status code and corresponding name and ask the user to confirm or edit them. Continue independent owner, template, and date preparation while awaiting confirmation; hold only status-code-dependent lookups and candidate generation. Once the code is confirmed, an omitted name continues to default to the exact code. Do not invent the tax status meaning or required effectivity dates.

Before constructing any create candidate, follow the ordered prerequisite chain and complete-key duplicate checks in [Transaction Tax Identity and Duplicate Validation](../ora-resource/ora_tax_identity_and_duplicate_validation.md). This policy replaces any older instruction in this task skill to skip Tax existence validation or rely solely on import-time duplicate rejection. For Tax, validate regime and subscription; for Status, also validate the parent Tax; for Jurisdiction, also validate the parent Tax and geography; for Rate/Recovery Rate, also validate the parent Tax and Status. Do not require a Tax Jurisdiction existence lookup for Rate/Recovery Rate. Block creation when an exact unique-key match already exists; updates require their own supported update contract.

## Implementation Notes

For the required user-facing outcome after any Status import, follow
[Transaction Tax post-load result reporting](../ora-resource/ora_transaction_tax_result_reporting.md).

Use the parent functional-area skill `erp.financials.transaction-tax` for functional-area sequencing and scope decisions. Classify failures with distinct status codes: `INPUT_VALIDATION`, `CATALOG_MISMATCH`, `AUTHENTICATION`, `TRANSPORT_ENVIRONMENT`, `FUSION_API_ERROR`, `PROCESS_TIMEOUT`, `PROCESS_FAILED`, `ARTIFACT_PERSISTENCE`, and `APPROVAL_BLOCKER`. Persist sanitized diagnostics with status, stage, failure class, message, recommended action, environment, artifact references, and external IDs under the active project workspace. Update the artifact index and token-usage log for project changes. Never include credentials, tokens, authorization headers, or customer payloads. Track token usage for any generated project artifact or skill-run record using the manifest policy.
