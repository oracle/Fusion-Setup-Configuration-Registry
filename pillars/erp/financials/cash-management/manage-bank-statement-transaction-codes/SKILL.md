---
skill_id: "erp.financials.cash-management.manage-bank-statement-transaction-codes"
name: "Manage Bank Statement Transaction Codes Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Statement Transaction Codes under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES"
task_name: "Manage Bank Statement Transaction Codes"
parent_skill_id: "erp.financials.cash-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-transaction-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-transaction-codes/current/"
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

# Manage Bank Statement Transaction Codes Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bank Statement Transaction Codes` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES`
- task_name: `Manage Bank Statement Transaction Codes`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Statement Transaction Codes` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Bank Statement Transaction Codes`
- Task code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Bank Statement Transaction Codes`
- Setup task code: `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES`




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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

- Identity and scope: exact TrxCode is the portable matching key in the sole CE_BANK_TRANSACTION_CODE package entity; no bank, account, BU or reference-set selector is established. The internal ID/version are not business inputs.
- Required create inputs: TrxCode, TrxType and Description must be nonblank. Maximum lengths are 30 and 240 characters for code and description. Missing values require clarification before candidate generation.
- Defaults: apply only SeededFlag=N on create when omitted. Honor an explicit valid Y/N value; preserve the existing value on update.
- Operations: create and update are source-backed, including small or large bulk/mixed requests under the same rules. All six non-key business fields are update-exposed; reference uncertainty remains field-specific. No product maximum is established.
- Preservation: update exactly the requested fields; retain unrequested raw business values and unrelated rows. Existing repeated ISO tuples are not automatically rejected or repaired; check only newly introduced or changed complete tuples for collision.
- Prerequisites: use exact-task target/release/environment source evidence and exact TrxCode absence or unique match. Do not invent master-data prerequisites or create another task's setup implicitly.
- Lookup rules: distinguish CE lookup package codes from meanings. Four CE lookup domains are extensible/environment-dependent; YES_NO is Y/N. Preserve explicit codes and normalize only unambiguous source-backed labels.
- ISO verification: validate newly supplied nonblank Domain, Family and SubFamily against the pinned seed lists, without REST, SOAP or database calls. Normalize a listed code or unambiguous seed meaning to its package code. Stop values absent from this snapshot as unsupported by the snapshot; the Oracle lookup remains extensible. Preserve unrequested raw baseline values and existing blank-input behavior.
- Application validation: Fusion remains authoritative for environment membership and other unevidenced validations. Source messages and deterministic local checks do not guarantee import acceptance or permit bypassing a known invalid value.
- Unsupported operations: no FSM key rename, physical deletion, status/end-date/lifecycle operation, audit-field input or unrelated task operation is established by this package. UI/service deletion does not prove a CSV delete shape.
- Failure safety: import may partially persist. Require terminal success and fresh-export value/preservation reconciliation; after failure or an unknown outcome, preserve evidence and inspect fresh state before a new candidate. Never automatically retry or resubmit the old candidate.
- Cleanup limitations: this package provides no evidenced physical-removal path. A narrow reverse update can be prepared from fresh state with new design and approval; static construction does not establish successful live restoration.

## Task Business Contract

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_TRANSACTION_CODE::TrxCode, CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->
<!-- fscr-update-fields: CE_BANK_TRANSACTION_CODE::TrxType, CE_BANK_TRANSACTION_CODE::Domain, CE_BANK_TRANSACTION_CODE::Family, CE_BANK_TRANSACTION_CODE::SubFamily, CE_BANK_TRANSACTION_CODE::SeededFlag, CE_BANK_TRANSACTION_CODE::Description -->

Maintain the normalized bank statement transaction codes used to classify bank statement lines. The FSM package has one entity, CE_BANK_TRANSACTION_CODE, backed by CE_TRANSACTION_CODES. Its portable identity is exact TrxCode; there is no bank, account, business-unit or reference-set selector in this package. Do not introduce one.

Create requires TrxCode, TrxType and Description. TrxCode permits at most 30 characters and Description at most 240 characters. The only proven create default is SeededFlag=N when omitted. Optional ISO fields Domain, Family and SubFamily use the field-specific pinned seed lists for supplied nonblank values; missing snapshot membership stops the affected request. On update, require exactly one existing TrxCode and preserve every unrequested business value, including raw ISO values and SeededFlag. Do not infer a key rename from a changed selector.

Accept a realistic business prompt, selected rows from a business workbook, or a document/narrative through the active Run Book. Extract only this task's intent, show bounded follow-up questions for missing or ambiguous business facts, and present the complete normalized design. Support create, update, bulk create/update and mixed create/update under the same field rules; preflight every row before producing any candidate. No product maximum is evidenced. Do not expose audit fields, deletion, status/end-date, bank/account work or other task operations as supported inputs.

## Rule Read Order and Readiness

Read the task-node execution guide selected by the active validator, then the exact task entry in ora-resource/ora_rule_registry.json and its compiled plan. Load the reachable source rules in this order:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookups](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaulting](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling](ora-resource/ora_error_handling.md).

CE_DOMAIN (11 codes), CE_FAMILY (62 codes) and CE_SUBFAMILY (230 codes) use the pinned seed snapshot documented in ora_reference_lookups.md and bundled in e2e-adapter.json. Static membership replaces live ISO lookup verification; no external lookup service or readiness waiver is required for this policy. New or changed nonblank inputs must match their own field list. An extension absent from the snapshot needs an evidence-backed list update. Membership does not establish Domain/Family/SubFamily hierarchy, deployed enablement/date eligibility, import acceptance or full live qualification. The captured development seed revision is not claimed to be an exact 26.10 seed revision; prior 27.04 live results remain supplemental to 26.10 structural evidence.

The four CE lookup types are extensible/environment-dependent; seed absence alone does not prove a code invalid. YES_NO is the closed Y/N designation. Keep meanings distinct from package codes, and never normalize an unrequested existing value. Fusion is authoritative for application validation not independently established offline.

## Package Runtime and Handoff

The offline functional runtime is scripts/fsm_task_adapter.py with e2e-adapter.json. Its standard protocol is manifest, normalize, build, validate, determinism, rollback and reconcile. It performs no network calls or Fusion writes. Use fresh exact-task source packages from the target environment/release, preserve the exact template schema and metadata, emit only requested rows, and independently validate the immutable candidate and requested changes.

Run Book owns input, workflow and business-design confirmation. Core Data Loader owns FSM payload handling, preview, active Task Hook approval, submission, monitoring and verification. Leave Data Loader businessObject empty for this FSM task; the metadata ObjectShortName supplies the import task identity. Never invoke the internal ADF service as an alternative write route.

The import hook permits partial failure. Never claim atomic Fusion rollback from an atomic local preflight. After success require terminal import success, zero failed rows, no unresolved warnings, and a fresh exact-task export that reconciles each requested value and preserves unrequested business values/unrelated rows. After failure or unknown outcome, preserve the attempt and inspect a fresh export for partial persistence before correction. Never reuse or automatically resubmit a failed or uncertain candidate. Reverse updates require fresh state and new design/approval; this package establishes no physical-delete operation or guaranteed removal path.

## Evidence and Release Boundary

Authoring package structure is verified against matching release 11.13.26.10.0 template/current exports. Implementation evidence is the task-owned UI, VO, EO, import AM, FSM registration and lookup seeds in FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Source names in the resource tables trace to that review; source review does not prove live behavior on every release.

- [Oracle Help: bank statement transaction codes](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/overview-of-bank-statement-transaction-codes.html).
- [Extract PVO field reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oadsr/BankTransactionCodeExtractPVO.html).
- [CE_TRANSACTION_CODES persistence reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cetransactioncodes-11405.html).

The latest-public documentation reviewed was 26D; it corroborates the task and field model without relabeling documentation or a later environment as 26.10 live qualification. No environment-specific business values, credentials or setup exports belong in this reusable skill.
