---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.attribute-defaulting-rules"
name: "Attribute Defaulting Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Attribute Defaulting Rules under the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "ORA_ATTRIBUTE_DEFAULTING_RULES"
task_name: "Attribute Defaulting Rules"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObjects:
  - "attributeDerivationMappingSets"
  - "attributeDerivationRules"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/attribute-defaulting-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/attribute-defaulting-rules/current/"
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

# Attribute Defaulting Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Attribute Defaulting Rules` under `Accounting Transformation`.

## Setup Task Skill Contract

- task_code: `ORA_ATTRIBUTE_DEFAULTING_RULES`
- task_name: `Attribute Defaulting Rules`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObjects: `attributeDerivationMappingSets`, `attributeDerivationRules`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business objects.

1. Confirm that `attributeDerivationMappingSets`, `attributeDerivationRules` are the exact registered Data Loader business objects.
2. Generate the default editable XLSX samples through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "attributeDerivationMappingSets" \
     "attributeDerivationRules" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep each business object's generated workbook set together:
   - editable sample workbook
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbooks as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Attribute Defaulting Rules` under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Attribute Defaulting Rules`
- Task code: `ORA_ATTRIBUTE_DEFAULTING_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Objects: `attributeDerivationMappingSets`, `attributeDerivationRules`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using the applicable registered REST business objects below and its preparation, preview, and approval workflow.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Attribute Defaulting Rules`
- Setup task code: `ORA_ATTRIBUTE_DEFAULTING_RULES`

## Data Loader Business Objects

Both objects belong to this single task; their configured order does not require both to be loaded on every run.

| Business Object | Role | When Used |
|---|---|---|
| `attributeDerivationMappingSets` | ADM mapping-set inputs, flavors and values | Only within Attribute Defaulting Rules, when its mapping workflow requires a new set or missing-value additions; verify loader keys and append encoding before extending a set |
| `attributeDerivationRules` | Attribute defaulting rules | Create or update the rule after required mappings are persisted and verified |

For Mapping Set rules, inspect existing target rules, referenced sets, sources and values. Reuse compatible mappings and prepare only missing values. Different sources require a new set and rule at the next priority. Use `attributeDerivationMappingSets` for ADM set or value changes and `attributeDerivationRules` for the referencing rule.

Existing projects must refresh task context through the canonical Run Book generator before loading the newly declared object. Do not hand-edit project bindings or infer live registration from this manifest.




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

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Rule Discovery and Validation

Enter implementation execution through `router.implementation-router` and its selected project workflow. Read the [Data Loader task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md) and [the packaged registry](ora-resource/ora_rule_registry.json); select task code `ORA_ATTRIBUTE_DEFAULTING_RULES`.

For a task-routed load, require a ready task registry before evaluating rules. Before preview, match the Task Hook plan's business object, section and operation to the current target registration. Block the affected route on missing, incomplete or stale metadata. For reads, follow the guide's Fusion GET Routing section.

Registry compilation and graph validation belong to the repository contribution workflow, not runtime execution. Consume the published registry; do not compile or rebuild it during a task run.

Read the owning source tables before each reached node: [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependencies](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [errors and execution gate](ora-resource/ora_error_handling.md). Do not infer completed runtime checks from a ready registry.

Validate supplied business intent first; technical target/source codes and canonical values are lookup outputs. After the active workflow selects the read operation, use `core.fusion-api.rest-api-client` with `core.auth.fusion-oauth-authentication` for the named resources' advertised describe metadata and returned read links. If a required operation, parameter mapping or value representation cannot be established, stop that dependent operation with the concrete unresolved contract; do not guess a call or bypass the workflow.

The graph selects exactly one value branch: Copy (`ORA_COPY`), Constant (`ORA_CONSTANT`), or Mapping Set (`ORA_MAPPING_SET`). A Constant request does not run Mapping Set discovery. Condition-source resolution and applicable central/generic value checks still apply independently. For new/changed conditions, evaluate the complete declarative typed preflight before the advertised target validator. No missing helper script is assumed or invoked.

Runtime lookup results must distinguish **Not yet looked up**, **Resolved**, **Not found in complete scope**, **Ambiguous**, **Unsupported contract**, and **Failed/incomplete read**. Never label a requested display value invalid simply because discovery has not run. Pending sample/workbook evidence holds artifact preparation or mutation handoff, not declared metadata discovery.

Mutations remain owned by `core.data-loader` under the active project/Run Book binding and its exact preview/approval workflow. This graph performs checks and returns a handoff; it never issues direct POST/PATCH/DELETE, uploads or load initiation. A ready plan is not proof that values, serialization, privileges, artifacts or approval have passed. Report accepted load initiation separately from later process completion and semantic verification.
