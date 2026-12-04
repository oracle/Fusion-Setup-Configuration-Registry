---
skill_id: "cx.help-desk.productivity-tools"
name: "Productivity Tools Implementation Guidance"
description: "Provides CX Help Desk implementation guidance for the Productivity Tools functional area."
layer: "pillar"
pillar: "CX"
offering: "Help Desk"
functional_area: "Productivity Tools"
functional_area_code: "ORA_SVC_PRODUCTIVITY"
type: "planning"
execution_mode: "assisted"
owner_team: "CX help desk pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "productivity_tools_scope"
  - "productivity_tools_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "cx.service.productivity-tools"
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/cx/help-desk/productivity-tools/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/cx/help-desk/productivity-tools/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/help-desk/productivity-tools/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS"
  - "ORA_SVC_MANAGE_TAGS"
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

# Productivity Tools Implementation Guidance

## Purpose

Provides CX Help Desk implementation guidance for the Productivity Tools functional area.

## When to Use

Use this functional-area skill after Help Desk scope is confirmed and the project needs productivity tools setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `CX`
- Offering: `Help Desk` (`ORA_SVC_HELP_DESK`)
- Functional area / Setup Object: `Productivity Tools` (`ORA_SVC_PRODUCTIVITY`)

## Setup Tasks

1. [Manage Service Request Dynamic Links](manage-service-request-dynamic-links.md) (`ORA_SVC_MANAGE_SERVICE_REQUEST_DYNAMIC_LINKS`)
2. [Manage Tags](manage-tags.md) (`ORA_SVC_MANAGE_TAGS`)

## Inputs

- `implementation_objective`
- `project_context`
- `productivity_tools_scope`
- `productivity_tools_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated setup-task metadata files for task-level planning and sequencing. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Standalone Help Desk Dynamic Links Read

For an explicit fetch, delegate to `cx.service.productivity-tools`, exact
`manage-service-request-dynamic-links.md` use case `view_help_desk_dynamic_links`.
The Service skill owns the Help Desk-specific discovery, scope checks, pagination,
error handling and core REST transport. Pass the original Help Desk offering,
functional area, task/sequence, environment, optional project and Run Book binding
unchanged; select neither the native CRM branch nor an independent HTTP route.
Return transient results when no Help Desk project is selected. Requested
persistence uses the existing selected Help Desk workspace only.

## Assisted Task Handoff and Mutation Boundary

Tags remain assisted guidance/readiness only. For Dynamic Links operations other
than the named read, load the exact inherited task and five Service resources for
assisted applicability review while preserving Help Desk identity; incompatible
CRM scope blocks rather than rewriting source context.

This overlay has no local ora-resource directory. Core canonical task validation
therefore remains skipped, not passed. The explicitly delegated Service read
workflow does not use that result as validation or execution authority.

All create, update, delete, export/import, profile changes and load-source preparation
remain blocked until an independently supported Help Desk contract, task-validation
path and owning workflow are selected. Do not substitute REST/browser/importer
writes, reuse old approval or request duplicate load approval. Successful reads
prove no write readiness. Preserve Tag intent/default rules in its task guidance.
