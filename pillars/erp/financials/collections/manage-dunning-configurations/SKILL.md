---
skill_id: "erp.financials.collections.manage-dunning-configurations"
name: "Manage Dunning Configurations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Dunning Configurations under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_DUNNING_CONFIGURATIONS"
task_name: "Manage Dunning Configurations"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.1"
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
  - "erp.financials.collections"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-dunning-configurations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-dunning-configurations/current/"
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
    - "Unverified — source-backed planning guidance only"
side_effects:
  - "Reads explicitly selected local Dunning packages using the existing Core Data Loader bounded readers."
  - "Creates fresh inspection reports through the Collections guarded project-output workflow."
required_privileges: []
---

# Manage Dunning Configurations Setup Task Guidance


## Execution-blocked setup guidance

This skill provides source-backed setup guidance and a Dunning-only inspector.
Existing public Data Loader readers own bounded ZIP and CSV processing; this
task checks its three entity identities, headers, metadata and portable keys.
There is no generic normalization, candidate, validation, determinism,
reconciliation or rollback engine in this package. Those preparation commands
remain blocked even if descriptor flags are edited. No live import executor is supplied.

The user-designated 26.10 source scope and bounded historical 27A observations
do not establish general deployed-release or cross-release execution compatibility.

All per-field create/update contracts remain unresolved. All six dependency
contracts and the compiled execution gate remain blocked.
Do not build or submit an import while those holds remain.
Compiler readiness is separate from
execution readiness and never clears these holds.

Source-backed portable export identity guidance is retained.
Root identity is exact Name; translation identity is parent Name
plus Language; detail identity is parent Name, StageNumber, BucketName, SetCode
and BucketSequenceNum. Source-backed typed blank components are preserved exactly.
Missing/None, duplicate keys and key/audit edits remain invalid. These identities
never authorize renaming, reparenting, reference edits or field clearing/defaults.

Descriptor edits, test sidecars, approval envelopes and compiler-ready status
cannot clear qualification holds or the blocked-only execution transition.
The prior bounded Description evidence does not enable general field edits.

MigratorHelper and the exact ApplCore set resolver remain trusted dependencies.
Do not execute correspondence. Any future qualified import must follow the active
Run Book and Data Loader design, validation, approval and verification workflow.
Customer guidance does not require developer fixtures or test policy.

## Purpose

Provides static setup planning, dependency evidence requirements and source-backed validation guidance for Manage Dunning Configurations under Collections.

Catalog export/import support describes the Fusion setup task, not qualified execution by this skill.

## Setup Task Skill Contract

- task_code: `IEX_MANAGE_DUNNING_CONFIGURATIONS`
- task_name: `Manage Dunning Configurations`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to plan or review Dunning setup requests and identify unresolved evidence. Do not use it to build candidates or execute imports while the recorded holds remain.

## Setup Task Metadata

- Task name: `Manage Dunning Configurations`
- Task code: `IEX_MANAGE_DUNNING_CONFIGURATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

For separately selected evidence collection, the active implementation workflow may route approved task exports and validation to the shared skills below. This task supplies routing guidance, not an execution client or authorization.

1. If the route is selected and its identity, privilege and applicable approval checks pass, export setup task data with `shared.setup-export.task-level-export`.
2. If the route is selected and its identity, privilege and applicable approval checks pass, validate setup task data with `shared.validation.setup-data-validator`.
3. If the route is selected and its identity, privilege and applicable approval checks pass, validate reference data with `shared.validation.reference-data-validator`.
4. Route a future qualified import to `core.data-loader` only after the static-authoring blockers and its normal design, preview, approval and verification gates are satisfied. This draft does not authorize an import.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Dunning Configurations`
- Setup task code: `IEX_MANAGE_DUNNING_CONFIGURATIONS`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Required Collections consumer boundary

The Collections parent supplies the task-bound consumer helpers in
`../scripts/consumer_security.py` and `../scripts/consumer_security_support/`.
Ship/install that declared parent dependency with this task; missing or linked
helpers stop the workflow. This is consumer policy, not an authentication,
transport, package-processing or approval service.

For the selected existing project, use `scripts/guarded_fsm_adapter.py
--project-id <project_id> -- <normal offline adapter arguments>` for manifest,
normalize, build, validate, determinism, rollback and reconcile. The underlying
`fsm_task_adapter.py` supplies Dunning inspection and explicit preparation stops,
not the workflow entry point. It requires the declared Collections parent and
the existing public `core.data-loader` bounded readers. No Core source change
or local parsing-engine fallback is provided. Explicit source files may be external but must be
canonical single-link regular files. Outputs stay in fresh pinned directories
under that project's artifacts/exports; retain the returned guarded artifact
paths. Unsupported safe-directory platforms stop without fallback.

After the normal router/Run Book selection and approvals, use
`scripts/guarded_task_export.py --task-code IEX_MANAGE_DUNNING_CONFIGURATIONS --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code IEX_MANAGE_DUNNING_CONFIGURATIONS --project-id <project_id>
--expected-username <selected-account> <native-command> -- <native arguments>`.
The native commands are validate_data_load_file, upload_and_initiate and
get_data_load_info. No tokens are accepted on the CLI. Every in-memory token,
including refreshes, must resolve through the public Core identity boundary to
the selected account before protected business calls. Native preflight and
Task Hook approval still bind the exact artifact, task, actor and target.
Do not call the unrestricted exporter/loader as a fallback.

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
