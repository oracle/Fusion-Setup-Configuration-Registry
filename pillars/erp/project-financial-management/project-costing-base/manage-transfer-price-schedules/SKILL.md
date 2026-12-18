---
skill_id: "erp.project-financial-management.project-costing-base.manage-transfer-price-schedules"
name: "Manage Transfer Price Schedules Setup Task Guidance"
description: "Prepares and validates create-only transfer price schedule headers and lines, resolves typed rules and references, and routes immutable native FSM packages through approved loading and independent verification."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJF_MANAGE_TRANSFER_PRICE_SCHEDULES"
task_name: "Manage Transfer Price Schedules"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.2"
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
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-transfer-price-schedules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-transfer-price-schedules/current/"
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
  - "Reads the selected sandbox's setup data and reference lists through declared FSCR services."
  - "Prepares native FSM packages; submits configuration changes only through core.data-loader after its immutable-artifact approval."
required_privileges:
  - "Privileges to export PJF_MANAGE_TRANSFER_PRICE_SCHEDULES and its required reference tasks."
  - "Privileges to read applicable lookup and organization lists."
  - "Approved FSM import privileges for the exact selected task and target."
---

# Manage Transfer Price Schedules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transfer Price Schedules` under `Project Costing Base`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_TRANSFER_PRICE_SCHEDULES`
- task_name: `Manage Transfer Price Schedules`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Transfer Price Schedules` under `Project Costing Base`.

## Setup Task Metadata

- Task name: `Manage Transfer Price Schedules`
- Task code: `PJF_MANAGE_TRANSFER_PRICE_SCHEDULES`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Manage Transfer Price Schedules`
- Setup task code: `PJF_MANAGE_TRANSFER_PRICE_SCHEDULES`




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

Use the parent functional-area skill `erp.project-financial-management.project-costing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Create-Only Operating Contract

Reviewers: ERP PPM pillar lead, product SME and FSCR QA.

The common migration helper's matching, raw field-presence and replay semantics remain unverified. The approved authoring boundary permits resolved new-record values only; it does not establish exhaustive shared-source closure. Broader operations require fresh source evidence and a separately reviewed contract. Live create/import/readback testing remains outstanding.

Create new schedule headers and new lines through one task-bound native FSM package. Refuse any existing name or parent-qualified line, including an identical fixture: this skill does not update or replay. Rename, changes to existing dates, deletion, DFF values and assignments to projects, tasks or contract plans need separate reviewed scope. Do not accept customer raw files to experiment with omission, blank, null or matching behavior.

Read the task-node execution guide returned by the planner before the registry and source anchors. Load the task's resources in this order: input validation, new-record defaults, reference lookups, dependency readiness, design enforcement, error handling. Compile a fresh registry and plan it without a readiness override. The task graph validates and returns a handoff; it does not itself import data.

Use `core.runbook` for durable task context and normal Task Hook evaluation, and `core.data-loader` for every import. Before submission, confirm exact task identity and current CSV eligibility, fresh absence, typed rules, enabled amount codes, applicable organization context, native schema and all design checks. Present the exact target, create operation, full header/line values, supplied/defaulted distinctions, preserved baseline and immutable package SHA-256. Obtain the Loader's artifact-specific runtime approval. A design decision or this skill's generation never approves an upload or import.

Resolve required references through `ora-resource/ora_reference_lookups.md`. Never pick a first ambiguous name, assume a failed read means absence, create prerequisites automatically or replace the selected route. Organization-specific lines are held if their native technical reference context is not established. New-record natural-language defaults are materialized explicitly; they never authorize resetting an existing record.

Use the installed `core/data-loader/SKILL.md` with the native archive and exact
project/environment/task context. Evaluate task rules on its final immutable
upload artifact before preview; let the Loader persist and verify its artifact,
preflight envelope and Task Hook evidence. Use its single artifact-specific
approval without a duplicate task approval or retained-process requirement.
After approval, follow its saved-artifact verification without rereading the
original source, repeating lookups or rerunning task rules. Missing or changed
protected artifacts or context require fresh validation and approval.

## Native Package

Use the selected target's exact template with unmodified `ASM_SETUP_CSV_METADATA.xml`. Retain the actual member names and header order:

```csv
TpScheduleName,Description,EndDateActive,StartDateActive
```

```csv
TpScheduleName,SortOrder,StartDateActive,ProviderOrganization,DefaultFlag,EndDateActive,NlPercentageApplied,TpAmtTypeCode,LaborTransferPriceRule,NonLaborTransferPriceRule,EffectiveStartDate,EffectiveEndDate,ReceiverOrganization,EffectiveStartDate1,EffectiveEndDate1,Attribute1,Attribute13,AttributeCategory,Attribute2,Attribute10,Attribute11,Attribute12,Attribute14,Attribute15,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,LaborPercentageApplied,SysEffectiveDate
```

The members are `PJF_TRANSFER_PRICE_SCHEDULE.csv` and `PJF_TRANSFER_PRICE_SCHEDULE_LINE.csv`. The header has four columns and the line has 33 in this contract; a different current target schema requires reconciliation before preview. Keep UTF-8 CSV quoting and complete rows. Accept customer dates as YYYY-MM-DD and serialize using the native route's confirmed date format; do not infer import acceptance solely from exported dates. Generated schedule and line IDs are not portable customer inputs. Organization effective dates and SysEffectiveDate are technical context, distinct from line validity; do not invent sentinel dates or update joined organization fields. Leave DFF values excluded.

For one new default labor line, disclose `SortOrder=1`, `DefaultFlag=Y`, a verified Labor rule, an explicit line start equal to the header start, line percentage 100 and verified `COST_TRANSFER`. Omitted DefaultFlag normally becomes N; Y is an explicit fallback choice. The existing rule's calculation percentage is separate from the schedule line percentage. Keep optional no-value fields explicit in the preview and use the selected native representation for the new record.

## Result and Recovery

Persist the exact operation receipt and returned ProcessId before polling. Inspect terminal status, process logs and row diagnostics, then independently export the task and compare every intended header and line, the referenced rules and the complete preservation baseline. Report created, partial, failed or unknown with exact business identities and intended versus observed values. A submitted request or successful load count alone does not prove business completion.

A header may commit before its lines; invalid reference lines may be rejected while other rows persist. Do not promise whole-package rollback, automatically delete a persisted header, replay an uncertain operation or silently retry a state-changing request. Reconcile the same ProcessId and target state. A corrective change needs a new reviewed artifact and approval.

Specific provider/receiver selection and hierarchy fallback take precedence over a default line; line numbers do not override that selection logic. No eligible fallback can fail processing. This skill creates the schedule only: downstream processing, assignments and adjustments belong to their owning tasks. Pass a schedule onward only after independent verification.

## Simple Sandbox Happy Path

> Create a new schedule named DEMO_TRANSFER_SCHEDULE in the selected sandbox, effective 2026-10-13, with one default labor line numbered 1 using an existing verified Labor rule. Use line percentage 100 and the documented Cost Transfer default, no end date, no organization-specific lines and no DFF values.

Replace the synthetic name and rule with an absent disposable name and a current eligible reference. Run the ordinary preview, approval, native import and independent header/line readback. Keep edge, mixed-error, update, replay and field-presence experiments separate from this first case. A prepared fixture, registry plan or native package is not a passed create test. Retention or cleanup follows its agreed disposition; no automatic deletion is authorized.

## Public Guidance

Test preparation: [unit case matrix](../../noship/tests/project-costing-base/manage-transfer-price-schedules-unit-cases.md) and [offline registry tests](../../noship/tests/test_transfer_pricing_registry.py). Offline checks establish planning integrity only; live business cases remain unrun.

- [Oracle Transfer Price Schedules](https://docs.oracle.com/en/cloud/saas/project-management/26b/oapfm/transfer-price-schedules.html)
- [Standard Lookups REST](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/api-standard-lookups.html)
- [Current Project Management REST endpoints](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/rest-endpoints.html)
