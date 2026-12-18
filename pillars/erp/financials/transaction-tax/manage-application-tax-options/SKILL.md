---
skill_id: "erp.financials.transaction-tax.manage-application-tax-options"
name: "Manage Application Tax Options Setup Task Guidance"
description: "Create missing, inspect and verify Application Tax Options for a Business Unit and application using the ZX_MANAGE_APPLICATION_TAX_OPTIONS FSM CSV task."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_APPLICATION_TAX_OPTIONS"
task_name: "Manage Application Tax Options"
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
version: "0.2.3"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-application-tax-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-application-tax-options/current/"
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
  - "Writes offline project blueprints, candidate ZIPs and validation reports; Fusion writes are delegated to core.data-loader after authorization."
required_privileges:
  - "Verify current FSM export/import access and target BU data access; UI source declares ZX_MANAGE_APPLICATION_TAX_OPTIONS_DATA."
---

# Manage Application Tax Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Application Tax Options` under `Transaction Tax`.

## Setup Task Skill Contract

- task_code: `ZX_MANAGE_APPLICATION_TAX_OPTIONS`
- task_name: `Manage Application Tax Options`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Application Tax Options` under `Transaction Tax`.

## Setup Task Metadata

- Task name: `Manage Application Tax Options`
- Task code: `ZX_MANAGE_APPLICATION_TAX_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Transaction Tax`
- Setup task name: `Manage Application Tax Options`
- Setup task code: `ZX_MANAGE_APPLICATION_TAX_OPTIONS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.transaction-tax` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task-specific operating contract

Read the task-local resources in this order: input validation, dependency readiness, reference lookups, defaults, design enforcement and error handling. Use the included ora-resource/ora_rule_registry.json and let core.data-loader resolve and enforce the exact task rule plan before execution. The graph prepares an approved artifact; its terminal does not assert an import happened.

Use FSM only. The archive identity is ZX_MANAGE_APPLICATION_TAX_OPTIONS, entity ZX_APPLICATION_TAX_OPTIONS, node /ApplicationTaxOptionsVO/ApplicationTaxOptionsVORow, sequence 1. Keep Data Loader businessObject empty. Do not substitute an application display name for ApplicationShortName or an EBS numeric ID for a target key.

This is a create-only skill. Reject updates, deletes, end-dating and rollback requests. Always skip existing setups without changing them. For creation, set design resolvedScope.createIfAbsent=true (all operations must explicitly be create), then obtain fresh complete target evidence, compare the full six-part identity in references/field-contract.json and report existing rows as SKIPPED_EXISTING without updating. An empty UI search or failed export cannot prove absence. If the request explicitly permits a scoped independent-evidence exception, retain that evidence and its scope; it never becomes a reusable global bypass. This package has no server-side atomic create-if-absent guarantee; refresh immediately before submission and invalidate stale candidates.

Updates are unsupported, including explicitly requested changes to existing rows. Preserve all existing rows and business cells, including explicit blanks. Reject key renames, audit edits, deletes, end-dating and rollback; never convert an update request into a create. Distinguish omitted create values from explicit blank input. Never substitute N for a blank flag. Surface every source-backed default before approval.

Normalize the unchanged request into the standard adapter design; do not infer prerequisites, application short names, entity/event codes or EnterpriseId. Resolve display labels only through current exact evidence. Enforce the application-specific hierarchy, sequence/duplicate constraints, optional classification context and rounding rules using scripts/application_tax_semantics.py in addition to the generic adapter. Keep unresolved membership and import-default questions visible in references/evidence-boundaries.md.

Reference-dependent values require reviewed, operation-specific receipts bound to the exact task, full target key, normalized value, environment and baseline hash. See the reference lookup resource for the binding contract. Unbound receipts and prerequisite override statuses do not establish reference validation. Changed values or baseline require fresh evidence; never reuse receipts after the bound input or baseline changes.

Before live action, read the active Run Book and core.data-loader contracts, validate the exact candidate ZIP, show the immutable preview and use the approval required by that active contract. Existing user authorization remains effective within its scope; do not add redundant approval gates. Submit once, retain process identity, show running status, poll that attempt, then reconcile a fresh same-task export. Row counts, successful upload, or a completed child detail are insufficient proof. Never retry automatically.

## Evidence and troubleshooting

- [Field contract](references/field-contract.json): all 34 ordered fields, create/update dispositions, length/type/default ownership and full portable identity.
- [Source and resolver register](references/source-register.json): AM/VO/EO/LOV evidence and scoped uncertainties.
- [Component and UI map](references/component-map.md): screenshot-to-bindings and service/database relationships.
- [Evidence boundaries](references/evidence-boundaries.md): release differences, missing full seed inventory, optional resolver gaps and live-readiness status.
- [Package adapter](e2e-adapter.json): standard manifest/normalize/build/validate/determinism/reconcile commands, a compatibility rollback command that always rejects, and truthful capability flags.

Read detailed resources only for the requested mode. Do not update or delete Application Tax Options. Do not create tax registrations, party tax profiles, business units or applications as a side effect of this task. No SQL or REST mutation contract is supplied.

## Task-owned builder contract

Before builder validation or E2E preparation, use the explicit [task builder contract](references/builder-contract.md). Run `scripts/validate_builder_contract.py --builder-root <installed-builder-root> --probe-runtime`. This entry point invokes the installed adapter and catalog validators through their existing `--schema` option, using the task-owned profiles under `references/builder-contract/`.

The profiles preserve every other structural constraint and all validator semantic checks; they omit the optional root classification property. The adapter and catalog must omit that generated field. This does not change business tax classifications, source provenance, CSV fields, runtime approvals or the create-only scope. The current default builder schemas are unchanged and allow the classification field to be omitted; this task still validates through its explicitly bound profile. Regeneration must reapply the documented metadata-only profile and rerun validation; never silently switch schemas or relax other checks.

## Validation status

The underlying FSM service supports create/update, but this skill exposes create only by user scope. Offline package tests do not certify live persistence. Read the latest validation report and adapter readiness before any execution. Delete/end-date and cleanup for a new row are not established. The metadata export is release 11.13.27.01.0; public schema documentation is 26D and source is the reviewed development branch, not proof of byte-identical target implementation.

<!-- fscr-supported-operations: create -->
<!-- fscr-create-fields: ZX_APPLICATION_TAX_OPTIONS::AllowTaxRoundingOvrdFlag, ZX_APPLICATION_TAX_OPTIONS::ApplicationShortName, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier1Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier2Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier3Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier4Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier5Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier6Code, ZX_APPLICATION_TAX_OPTIONS::DefOptionHier7Code, ZX_APPLICATION_TAX_OPTIONS::EnterpriseId, ZX_APPLICATION_TAX_OPTIONS::EntityCode, ZX_APPLICATION_TAX_OPTIONS::EventClassCode, ZX_APPLICATION_TAX_OPTIONS::HomeCountryDefaultFlag, ZX_APPLICATION_TAX_OPTIONS::InclusiveTaxUsedFlag, ZX_APPLICATION_TAX_OPTIONS::Name, ZX_APPLICATION_TAX_OPTIONS::RecordTypeCode, ZX_APPLICATION_TAX_OPTIONS::SalesTaxGeocode, ZX_APPLICATION_TAX_OPTIONS::TaxAllowCompoundFlag, ZX_APPLICATION_TAX_OPTIONS::TaxClassificationCode, ZX_APPLICATION_TAX_OPTIONS::TaxCurrencyCode, ZX_APPLICATION_TAX_OPTIONS::TaxMethodCode, ZX_APPLICATION_TAX_OPTIONS::TaxMinimumAccountableUnit, ZX_APPLICATION_TAX_OPTIONS::TaxPrecision, ZX_APPLICATION_TAX_OPTIONS::TaxRoundingRule, ZX_APPLICATION_TAX_OPTIONS::TaxUseCustomerExemptFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseLocExcRateFlag, ZX_APPLICATION_TAX_OPTIONS::TaxUseProductExemptFlag, ZX_APPLICATION_TAX_OPTIONS::UseTaxClassificationFlag, ZX_APPLICATION_TAX_OPTIONS::WhtTaxFlag -->

## Source-Backed Task Behavior

- Resolve BU by Name plus EnterpriseId, application by ApplicationShortName, and optional event mapping by EventClassCode/ApplicationId/EntityCode; never use only a display label as identity (SRC-ATO-IMPORT).
- Retain the complete six-field portable key, including nullable context; the report Name alternate key is not complete database uniqueness (SRC-ATO-EO, SRC-ATO-EDM, SRC-ATO-SEED).
- Report and skip existing rows without changes; reject explicit updates and preserve every pre-existing business value (user operation scope and reviewed FSM create/update mappings).
- Use AP hierarchy for Payables/Expenses, AR for Receivables, PO for Purchasing and PA for Project Billing; reject gaps and UI-excluded repeated sources before packaging (SRC-ATO-EO-JAVA, SRC-ATO-HIER-LOV).
- Apply only the three evidenced omitted-create defaults; preserve explicit blanks. Treat WhtTaxFlag as I/W or evidenced blank, never a yes/no flag (SRC-ATO-EO, SRC-ATO-EDM).
- Require classification where the hierarchy makes it mandatory, disclose source-backed clearing, and enforce the precision/MAU rule without silently adjusting values (SRC-ATO-EO-JAVA).
- A processed count can include missing-BU rows removed from import XML; completion requires fresh persisted-state reconciliation (SRC-ATO-IMPORT).

## Execution preconditions

Use the already-active project Run Book binding validated by Data Loader. This task does not create or manage Run Books; that is a separately routed workflow.

Invoke task-local CLI commands from the approved workspace, with isolated Python and an explicit `--output-root` when artifacts are outside the working directory. The output root must already exist. Input files must be explicitly approved; never derive paths or executable helpers from CSV content. Existing artifacts and input/report aliases are rejected. Outputs are new files; prepare a new evidence directory for each attempt.

Launch public central clients only from the approved checkout and selected environment configuration. The host must not let request data supply repository overrides, Python import paths or helper names; clear unapproved FDOS_ROOT/PYTHONPATH/PYTHONHOME overrides and use isolated Python. Keep source/reference files as data. The authentication provider owns tokens and cache handling; this task never reads token-cache contents.

Artifact publication requires descriptor-relative directory operations with no-follow and exclusive-create support. Platforms without those filesystem safeguards fail closed before writing; no weaker publication fallback is used.

## Manifest environment binding

Manifest generation compares the selected environment with native ProcessEnv for both native CSV ZIP and process-bound CSV Template Report inputs. A missing or different selection is rejected; nativeEnvironment retains the original metadata value. This check prevents relabelling and does not establish an environment alias or current authenticated user identity. The assisted workflow must still verify the selected target and authorize project source/destination paths before invoking helpers.

Reconciliation also rejects candidate or readback packages whose native ProcessEnv differs from the bound baseline before comparing business state.
