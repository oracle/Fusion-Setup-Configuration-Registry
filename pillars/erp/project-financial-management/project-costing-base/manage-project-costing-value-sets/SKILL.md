---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-costing-value-sets"
name: "Manage Project Costing Value Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Costing Value Sets under the Project Costing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "ORA_PJC_MANAGE_VALUE_SETS"
task_name: "Manage Project Costing Value Sets"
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
  - "core.fusion-api.apps-common.value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-value-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-value-sets/current/"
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

# Manage Project Costing Value Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Costing Value Sets` under `Project Costing Base`.

## Setup Task Skill Contract

- task_code: `ORA_PJC_MANAGE_VALUE_SETS`
- task_name: `Manage Project Costing Value Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Costing Value Sets` under `Project Costing Base`.

## Setup Task Metadata

- Task name: `Manage Project Costing Value Sets`
- Task code: `ORA_PJC_MANAGE_VALUE_SETS`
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
- Setup task name: `Manage Project Costing Value Sets`
- Setup task code: `ORA_PJC_MANAGE_VALUE_SETS`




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

## PJC Task Contract

Interpret customer documents and requests for this task; prepare new value-set
definitions, supported definition changes and existing-choice requests. Support
customers starting from a blank native task template. A populated customer export
is not required. Do not borrow COA defaults or manufacture unspecified settings.

Before task validation or preparation, load the
[task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md),
then [the registry](ora-resource/ora_rule_registry.json) and its referenced
resource tables. Require a current, successful execution plan; never interpret
a compiled registry alone as execution readiness.

| Request | Owning capability |
|---|---|
| Review an existing set or maintain supported existing choices | core.fusion-api.apps-common.value-sets |
| Prepare a new definition or a supported definition change | PJC resource rules, followed by core.data-loader in FSM mode |
| Validate and import a supplied native task package | PJC task validation, then core.data-loader in FSM mode |
| Export task data or a blank template | shared.setup-export.task-level-export |

These are handoffs, not alternative technical implementations. Load the selected
capability's own contract before invocation. Its validation, approval and result
rules remain authoritative. For native imports, hand the reviewed package,
exact task and target, requested changes, validation findings and supporting
evidence to `core.data-loader`. Use its documented workflow. Data Loader owns
source validation, preview, approval, artifact integrity, submission and status.
When it requests task validation, evaluate the supplied task data and return
findings only. Do not replace the supplied data, invoke another load or perform
a write. A corrected request must return through preparation and Data Loader.

The resource graph validates and prepares handoff information; it does not itself
execute Fusion writes. Return the proposal, exact task and target, requested
delta, source/artifact references, unresolved items and selected capability.
After handoff, report only the owning capability's actual result. An accepted
import submission is not proof that a definition exists; a subsequent child-value
operation requires verified creation. Do not poll Data Loader automatically.

This task does not assign value sets to fields, deploy flexfields, configure
transaction defaults or delete root definitions. It does not claim an automatic
DFF impact scan. Relevant flexfield tasks own assignment and deployment.

## Authoring and Test Status

The native export/template inspection establishes structure, not create-required
fields, identifier/audit treatment, clearing semantics or every supported update.
Unresolved execution facts remain blocking fields in the resource tables. For a
new TABLE definition with an explicit API Name, use the
[controlled native qualification](ora-resource/ora_input_validation.md#explicit-api-name-on-a-new-table-validated-definition)
and require the independent native export comparison before reporting success.
Do not ask a customer to supply internal IDs or invent technical rules.

Use the synthetic scenarios in
[input validation](ora-resource/ora_input_validation.md#review-scenarios) for review.
Compilation and structural tests are not live functional acceptance. Verified
native creation now covers Independent Character with Text, Translated text,
Numeric digits only, HH:MM and HH:MM:SS at the recorded fixture settings; see
[verified create evidence](ora-resource/ora_input_validation.md#verified-native-create-evidence).
Native invalid-FROM rejection is also verified. The Number/Date/Date-time
correction passed import and complete readback of three definitions/nine choices.
Stage B also verified 33 definitions/58 choices: seven Format-only profiles,
eight same-profile Dependent and eight Subset cases, one Table configuration,
and Independent/Text creates in the nine additional reviewed PJC modules.
All ten reviewed modules now have Independent/Text evidence; this is not the
full module/type cross-product. Stage C verified description-only updates on
five existing definitions, one per validation type, with returned identities,
other exposed settings, choices and TABLE configuration preserved. Later
evidence-qualified update, clear and relationship contracts are documented in
the task-local resources. Require a current successful execution plan before
each handoff. A ready plan is not proof of live acceptance for every variant.
Required reviewers: PJC Pillar Lead/SME, FSCR A-Team/core reviewer and QA.

## Offline Test Location

The authoritative offline suite and sanitized fixtures are in
[offering-owned noship tests](../../noship/tests/project-costing-base/manage-project-costing-value-sets/README.md).
The task-local [regression entry point](noship/tests/test_regressions.py)
delegates to that suite through the existing offering test helper. The entry
point selects local unittest coverage only; it does not execute Fusion tests,
functional YAML, login, imports or test-workflow guidance changes.
