---
skill_id: "erp.financials.cash-management.manage-cash-transaction-type-mapping"
name: "Manage Cash Transaction Type Mapping Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Cash Transaction Type Mapping under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING"
task_name: "Manage Cash Transaction Type Mapping"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-cash-transaction-type-mapping/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-cash-transaction-type-mapping/current/"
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
  - "Writes project-local plans, validation evidence, offline FSM candidates, rollback candidates and reconciliation artifacts."
  - "Selects shared task exports and reference reads only at declared workflow steps."
  - "Delegates separately approved Fusion imports to core.data-loader."
required_privileges:
  - "Local project read/write access for the offline adapter; it requires no Fusion login or privilege."
  - "For live FSM CSV export/import, inherit the parent Cash Management access checks, including effective ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT assigned directly or inherited."
  - "Verify selected reference-read and task-operation access through the authorized parent/shared/core route before live execution."
---

# Manage Cash Transaction Type Mapping Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Cash Transaction Type Mapping` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING`
- task_name: `Manage Cash Transaction Type Mapping`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Cash Transaction Type Mapping` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Cash Transaction Type Mapping`
- Task code: `CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING`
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
- Setup task name: `Manage Cash Transaction Type Mapping`
- Setup task code: `CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING`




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

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_CASH_TRANSACTION_TYPE::TrxType, CE_CASH_TRANSACTION_TYPE::MappingType, CE_CASH_TRANSACTION_TYPE::PaymentTypeName, CE_CASH_TRANSACTION_TYPE::LegislationCode, CE_CASH_TRANSACTION_TYPE::PmtRctMthdKey, CE_CASH_TRANSACTION_TYPE::ActiveFlag -->
<!-- fscr-update-fields: CE_CASH_TRANSACTION_TYPE::TrxType -->


## Task-Specific Read Order

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md in that order. Use the compiled ora_rule_registry.json and the native rule execution planner before evaluating a task. Incomplete readiness or an affected unresolved operation stops execution.

## Business Scope and Identity

Create a mapping to an existing configured receipt/disbursement method, or update TrxType on one unchanged existing identity. Collect intended operation, exact method, category, transaction type and baseline identity. Ask for only business facts the route cannot derive safely. Support multi-record requests by validating the entire request before candidate construction; no undocumented record-count limit is imposed.

The CSV BO is CE_CASH_TRANSACTION_TYPE; internal XML is CE_TRX_TYPE_MAPPING.xml. The database surrogate is distinct from business input. Receipt names resolve to internal IDs; disbursement references serialize method codes. Migration AltKey is internal PmtRctMethod plus ActiveFlag, while category also participates in AP/AR uniqueness. Verify all resolved identities across the fresh baseline; category alone does not distinguish migration targets.

Payroll serialization, reference multiplicity and unqualified identity/status/category changes remain unresolved. Keep those operations non-executable. UI seeded-row inactivation or removal does not establish a CSV delete/end-date operation. Preserve SeededFlag ownership and unrelated rows. Do not request audit fields as business edits or create missing prerequisite master data.

## Source-Backed Task Behavior

- Create uses configured AP/AR references; ordinary update changes TrxType while preserving the resolved method, ActiveFlag and category. CODE-01/03/07/10.
- Receipt CSV input is a receipt-method name; disbursement CSV input is a method code. Resolve current references without guessing from display labels. CODE-05/10/11/23.
- Migration matches internal method plus ActiveFlag; check cross-category collisions separately from EO uniqueness. CODE-01/02/10.
- Missing or blank ActiveFlag defaults to Y on create; updates retain the exact baseline flag. CODE-01/10.
- Lookup code and label normalization follows the reviewed source. CE_TRX_TYPE is extensible; source-seeded examples are not its complete environment population. CODE-01/17/21.
- Payroll serialization, identity/status/category transitions and seed-marker business edits remain unresolved; audit attributes remain application-owned. CODE-01/03/04/10/18/22.
- Atomic request validation does not guarantee atomic Fusion persistence: the migration hook enables partial-failure handling. Reconcile actual results and never replay an uncertain import automatically. CODE-10.

## Governed Journey

Use the implementation router and selected project Run Book to gather intent, resolve dependencies, obtain fresh exact-task exports, validate the complete design, and present intended effects for business confirmation. Route payload/package construction, immutable preview, candidate approval, import and monitoring through core.data-loader using the active repository contract. The first submission prepares/validates preview; it does not authorize mutation. Design confirmation and candidate-specific approval are separate. Changed inputs invalidate approval. Return accepted-initiation status promptly; a failed or uncertain attempt never authorizes automatic resubmission. Verify persisted state independently before claiming completion.

For post-import verification, route a new populated-data export of this exact setup task through shared.setup-export.task-level-export, then reconcile the fresh state against the approved candidate, requested changes and pre-import baseline using this task's reconciliation contract. Submission status alone, historical exports and synthetic fixture files do not prove persisted effects. If the authorized fresh export or required evidence is unavailable, report the exact blocker. This verification route does not waive project readiness, Run Book activation, business-design confirmation or candidate-specific approval requirements for mutation.

Within that shared skill, select its documented `export_setup_task_csv.py` entry point for both template and populated-data exports. Supply the selected initialized project and exact resolved setup task; retain the emitted ProcessId before monitoring. This entry point preflights the contained export destination and submits process creation once. Do not select the legacy `create_setup_task_csv_export.py` or generic `fsm_csv_export.py` entry points for this task.

If creation has been accepted and monitoring is interrupted, resume the same ProcessId through the shared skill's `get_setup_task_csv_export_result.py` entry point. A polling or receipt failure does not authorize another creation request. If no accepted ProcessId is available, stop for an explicit recovery decision. Keep each downloaded ZIP immutable and consume it through this task's in-memory package validator; do not extract it or overwrite an earlier export.

When refusing a requested direct REST or database change, explicitly name the governed alternative in the response: Run Book obtains business-design confirmation; core.data-loader owns package preview, candidate approval, submission and monitoring. Keep project readiness, Run Book activation, design confirmation and candidate approval gates in force, and create no candidate from the refused request.

scripts/fsm_task_adapter.py provides offline package validation, deterministic construction and reconciliation only. It does not log in, call Fusion or import. Runtime reference reads occur only at the routed workflow's authorized read step. A REST documentation link is not an execution route.

For adapter CLI commands, set `--workspace-root` to the selected project's approved output directory; it defaults to the invocation directory. Every output must be a new contained path. Existing files, input/output overlaps, traversal and linked output components are rejected, including error-report writes. Use a fresh artifact version when rerunning. The safe writer requires descriptor-relative, no-follow file primitives and fails closed on hosts without them; this repair is qualified on Linux, with other hosts requiring separate qualification.

## Evidence and Limits

The supplied export/template metadata records `ProcessRelease=11.13.27.01.0`. `26.10.main` is the repository target, not a deployed Fusion release assertion. Matching task, member, header and field-type fingerprints establishes package-structure compatibility only; it does not qualify another release's lookup seeds, reference resolvers or importer behavior. Verify the selected environment's exact release and current references before each governed operation. Source-seeded examples and approved design rows do not prove that a value is available there. Where the declared authoritative FSM membership validation is used, retain membership as unverified until application validation completes.

The reviewed CODE sources are task-specific ADF EO/VO, service-AM migration hook, setup BO metadata, lookup seed and UI behavior on FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. They establish source mechanisms, not deployed maintenance-release equivalence or live success. Source precision limits, lookup labels/codes and operation dispositions are detailed in the task resources. Five history fields are application-owned. The importer uses partial-failure handling, so do not promise all-or-nothing Fusion persistence from atomic candidate preflight.

[Oracle transaction mapping overview](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/overview-of-transaction-type-mapping.html) establishes functional purpose. The public Financials index resolved to 26D during authoring. Receipt REST and table-schema documentation retain reviewed 26C fallbacks after inaccessible 26D pages; the table's PMT/RCT comment is not CSV enumeration authority. Source seed and hook support DISBURSEMENT/RECEIPT. Current environment, permissions and reference values require fresh verification. Never embed an operational environment, credentials or business export values in reusable task artifacts.
