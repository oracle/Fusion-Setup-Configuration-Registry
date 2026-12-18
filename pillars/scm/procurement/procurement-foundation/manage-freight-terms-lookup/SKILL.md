---
skill_id: "scm.procurement.procurement-foundation.manage-freight-terms-lookup"
name: "Manage Freight Terms Lookup Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Freight Terms Lookup under the Procurement Foundation functional area."
layer: "pillar"
pillar: "SCM"
offering: "Procurement"
functional_area: "Procurement Foundation"
functional_area_code: "ORA_PO_PROC_FOUNDATION_FA"
task_code: "PO_MANAGE_FREIGHT_TERM_LOOKUP"
task_name: "Manage Freight Terms Lookup"
parent_skill_id: "scm.procurement.procurement-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM procurement pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "lookup_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/procurement-foundation/manage-freight-terms-lookup/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/procurement-foundation/manage-freight-terms-lookup/current/"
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
  - "Delegates lookup reads and explicitly approved lookup-code maintenance to core.fusion-api.apps-common.lookups."
required_privileges: []
---

# Manage Freight Terms Lookup Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Freight Terms Lookup` under `Procurement Foundation`.

## Setup Task Skill Contract

- task_code: `PO_MANAGE_FREIGHT_TERM_LOOKUP`
- task_name: `Manage Freight Terms Lookup`
- parent_skill_id: `scm.procurement.procurement-foundation`
- pillar: `SCM`
- offering: `Procurement`
- functional_area: `Procurement Foundation`
- functional_area_code: `ORA_PO_PROC_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Freight Terms Lookup` under `Procurement Foundation`.

## Setup Task Metadata

- Task name: `Manage Freight Terms Lookup`
- Task code: `PO_MANAGE_FREIGHT_TERM_LOOKUP`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Lookup Management Routing

Route lookup reads and approved lookup-code maintenance to
[Apps Common Lookups](../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
(`core.fusion-api.apps-common.lookups`). Always pass lookup type `FREIGHT TERMS` in
`lookup_request` as `LookupType: "FREIGHT TERMS"`; this task does not accept a different
lookup type.

Pass the active workflow target in `fusion_environment_context`, the requested
operation and any code identity or proposed values in `lookup_request`, and
only the execution options permitted by the file-handling gate below. Include
task code `PO_MANAGE_FREIGHT_TERM_LOOKUP` and the
active project context in the handoff. Do not infer missing code values or
create the lookup type itself.

Let the core skill identify the lookup view using its read-only discovery
order: Common, Standard, Generic, then Set-Enabled. Require an exact returned
`LookupType` of `FREIGHT TERMS` before proceeding; do not hardcode a lookup view, construct
a task-local REST request, or substitute another lookup on a failed match.

Before delegation, require an active routed project workflow, target environment,
requested operation, and applicable privileges. For a mutation, core must read
the current resource and present the exact environment, operation, and payload
for explicit approval immediately before execution. This skill does not itself
authorize a live request.

Return core `execution_result`, `diagnostics`, and `audit_summary` and persist
sanitized evidence under the declared project workspace. Stop on missing or
ambiguous identity, input validation, authorization, transport, or Fusion API
failure. Treat `401` and `403` as authentication or privilege failures rather
than evidence that `FREIGHT TERMS` is absent. Follow core error handling; do not retry a
mutation automatically or use a browser or another execution route as fallback.
Redact credentials, tokens, private keys, and sensitive lookup values from logs
and artifacts.

## Lookup File-Handling Gate

Apply this gate before delegating a lookup request, including every discovery,
pagination, retry, and approved mutation call. This task uses the existing
core client without changing its implementation.

1. Accept the resolved request body as an in-memory JSON object. Reject
   `--body-file`, `body_file`, `bodyFile`, `--output`, `output`, and equivalent
   request/response file-path overrides in the supplied execution options.
   Do not forward arbitrary CLI arguments or command strings. An unresolved
   file input must return to the invoking workflow for approved intake; do
   not open or pass it directly to the REST client.
2. Instruct Apps Common Lookups to use the standard client's supported inline
   `--body` option for a JSON write body and its default stdout response.
   Pass JSON as one literal argument through a structured process invocation,
   never shell-interpolated text. Reads omit the body. Keep responses in memory
   and sanitize them before presentation or persistence. Do not fall back to
   the core reference's file-based example. If the selected route cannot honor
   inline-body/stdout execution, stop before the external call and report the
   route as unsupported for this task.
3. Before saving sanitized lookup evidence, select a new destination under the
   active initialized project's `artifacts/` directory and invoke the existing
   [artifact path preflight](../../../../../core/project-mgmt/artifact-registry-manager/SKILL.md#artifact-path-preflight):

   ```text
   python3 core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py --project-root <active-project-root> --output <new-project-artifact-path>
   ```

   Require exit status zero and use the returned destination exactly. This
   read-only check rejects traversal, other projects, symlinked ancestors/final
   paths, uninitialized projects, and existing outputs. Revalidate immediately
   before persistence; create new files exclusively without following symlinks
   or overwriting existing files. A validation or persistence failure stops
   evidence writing; do not choose an unvalidated fallback destination.
4. Register saved evidence through the declared artifact registry service.
   Keep token caches and credentials outside project evidence. Preserve the
   original Fusion outcome if evidence persistence fails, and report an
   `artifact_persistence` failure without repeating the external operation.

This gate covers direct Freight Terms lookup request/response handling and its evidence.
Explicitly requested setup-data package exports/imports remain governed by
their separate shared/core workflows below and their own artifact checks.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

These are task setup-data package routes. For direct lookup reads or lookup-code
maintenance, use the Lookup Management Routing above with
`LookupType: "FREIGHT TERMS"`.

Use this task metadata when invoking those skills:

- Offering: `Procurement`
- Functional area / Setup Object: `Procurement Foundation`
- Setup task name: `Manage Freight Terms Lookup`
- Setup task code: `PO_MANAGE_FREIGHT_TERM_LOOKUP`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `lookup_request` (lookup type fixed to `FREIGHT TERMS`)
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `execution_result`
- `diagnostics`
- `audit_summary`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `scm.procurement.procurement-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
