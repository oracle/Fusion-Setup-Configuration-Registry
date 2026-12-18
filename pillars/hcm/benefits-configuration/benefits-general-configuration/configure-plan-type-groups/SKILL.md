---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.configure-plan-type-groups"
name: "Configure Plan Type Groups Setup Task Guidance"
description: "Configure Plan Type Groups through HDL benefitsPlanTypeGroupings with all metadata-defined children, Boolean normalization, translation defaults and exact language-name validation."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_PLAN_GROUPING"
task_name: "Configure Plan Type Groups"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "benefitsPlanTypeGroupings"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM benefits configuration pillar team"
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
uses_core:
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/configure-plan-type-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/configure-plan-type-groups/current/"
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
  - "Future routed runs perform declared read-only language lookups and delegate metadata regeneration, preview and approved loading to core.data-loader; authoring performs no Fusion operations."
required_privileges:
  - "Access to target Data Loader metadata and languagesLOV for validation."
  - "Data Loader UCM upload and load-initiation privileges only for a separately approved load."
---

# Configure Plan Type Groups Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Plan Type Groups` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_PLAN_GROUPING`
- task_name: `Configure Plan Type Groups`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `benefitsPlanTypeGroupings`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure Plan Type Groups` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Configure Plan Type Groups`
- Task code: `BEN_MANAGE_PLAN_GROUPING`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `benefitsPlanTypeGroupings`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.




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

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## HDL scope and resource ownership

Use [core.data-loader](../../../../../core/data-loader/SKILL.md) with the exact
registered object `benefitsPlanTypeGroupings` and mode `HDL`. Include the root
and **all child objects recursively**, including `translations`, as discovered
from current target-environment metadata. Preserve every supplied supported
child row and its parent relationship. Do not hardcode a translations-only
scope or synthesize missing child records. The supplied object name is not
proof of registration, a REST mutation path, a DAT discriminator or filename.
Block missing or ambiguous metadata instead of guessing those contracts.

The `translations` child is **update-only**. Follow the
[child operation contract](ora-resource/ora_input_validation.md#field-validation)
before defaulting, then apply the
[RestAction default](ora-resource/ora_defaulting_rules.md#standard-defaults).
Creation and deletion attempts are rejected; permitted translation rows are
prepared with `RestAction=PATCH`. Other sections retain their own metadata-defined
operations. This loader field does not authorize a direct REST mutation.

## Loader Boolean Values

Follow the [loader Boolean policy](ora-resource/ora_design_enforcement.md#design-rules)
for included attributes declared by current loader metadata as Boolean or Flag
in the root and all children. This is the same policy used by the other Benefits
General Configuration skills; the linked resource owns its conversion and
preservation rules. Retain this task's HDL route, input restrictions and required
defaults.

## Resource read order

Read the owning resources before evaluating their rules:

1. [Input validation](ora-resource/ora_input_validation.md) delegates generic schema checks entirely to Data Loader metadata.
2. [Design enforcement](ora-resource/ora_design_enforcement.md) owns Boolean or Flag conversion throughout the hierarchy.
3. [Defaulting](ora-resource/ora_defaulting_rules.md) owns translations `RestAction=PATCH` and `UsageCode=SS` without requesting input.
4. [Reference lookups](ora-resource/ora_reference_lookups.md) owns both exact language-name checks.
5. [Dependency readiness](ora-resource/ora_dependency_readiness.md) consumes completed validation evidence.
6. [Error handling](ora-resource/ora_error_handling.md) owns failures, retries and the final loader handoff.

Apply Boolean normalization and defaults during source preparation before
Data Loader source validation; Task Hook evaluation verifies the captured
values and cancels stale captures that need correction. Resource files own
each rule exactly once; the [registry](ora-resource/ora_rule_registry.json) is
compiled from them. Follow [Task Rule Registry Execution](../../../../../core/data-loader/references/task-rule-registry-execution.md)
through the selected Data Loader workflow. Require `resolve-task-rules`
to accept the exact task with readiness `ready` before evaluation.
Do not select a readiness override on the user's behalf.

## Execution and persistence boundary

Future implementation runs require the routed project, generated task context,
active Run Book binding, target identity and privileges. Data Loader discovers
each section's fields, keys, operations, dates and controls; do not maintain a
parallel generic schema or borrow operation mappings from adjacent tasks.
Metadata/sample retrieval can regenerate attributes through its advertised
finder; do not perform it as an exploratory read or automatically retry it.

Use core's persistent session, normal source validation, Task Hook, immutable
preview and authoritative approval workflow. A successful task graph returns
rule results only; it grants no upload or submission approval. Use
`REST-Framework-Version: 9` through shared clients for all Fusion requests.
Do not add a pillar loader, authentication path or direct mutation route.
Return the core accepted-initiation result immediately; status checking is a
separate user request. Never report accepted work as completed work.

Return task_code, task_name, status, stage, completed_checks, blocking_items,
failure_class, recommended_action, verified_side_effects and safe artifact_refs,
with row-level errors when applicable. Future implementation runs persist only
sanitized decisions and diagnostic summaries using the declared project
services, run records and token log. Keep protected source/capture, hashes,
preview/approval material, DAT and ZIP in loader session memory as core requires.
This developer generation creates reusable files only, without a project or
live Fusion calls. No Oracle documentation or live child inventory was used;
the complete section inventory is resolved by Data Loader at runtime.

Pillar Lead/Benefits SME and FSCR A-Team/core review are required before release.
Use the [synthetic scenarios](tests/golden-scenarios.md) for behavioral review;
offline graph checks do not establish Fusion runtime behavior.
