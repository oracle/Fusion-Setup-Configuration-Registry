---
skill_id: "hcm.global-human-resources.supplementary-organizations"
name: "Supplementary Organizations Implementation Guidance"
description: "Provides HCM Global Human Resources implementation guidance for the Supplementary Organizations functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Human Resources"
functional_area: "Supplementary Organizations"
functional_area_code: "ORA_SUPPLEMENTARY_ORGANIZATIONS"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global human resources pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "supplementary_organizations_scope"
  - "supplementary_organizations_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-human-resources/supplementary-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-human-resources/supplementary-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-human-resources/supplementary-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PER_MANAGE_DIVISION"
  - "PER_MANAGE_DISABILITY_ORGANIZATION"
  - "ORA_PER_MANAGE_WORKER_UNIONS"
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

# Supplementary Organizations Implementation Guidance

## Purpose

Provides HCM Global Human Resources implementation guidance for the Supplementary Organizations functional area.

## When to Use

Use this functional-area skill after Global Human Resources scope is confirmed and the project needs supplementary organizations setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Global Human Resources` (`ORA_GLOBAL_HUMAN_RESOURCES`)
- Functional area / Setup Object: `Supplementary Organizations` (`ORA_SUPPLEMENTARY_ORGANIZATIONS`)

## Setup Tasks

1. [Manage Divisions](manage-divisions/SKILL.md) (`PER_MANAGE_DIVISION`)
2. [Manage Disability Organizations](manage-disability-organizations/SKILL.md) (`PER_MANAGE_DISABILITY_ORGANIZATION`)
3. [Manage Worker Unions](manage-worker-unions/SKILL.md) (`ORA_PER_MANAGE_WORKER_UNIONS`)

## Inputs

- `implementation_objective`
- `project_context`
- `supplementary_organizations_scope`
- `supplementary_organizations_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Conditional Cross-Skill Coordination

For planning only, when the requested supplementary-organization outcome requires legal or legislative context, coordinate with [Legal and Legislative Organizations](../legal-and-legislative-organizations/SKILL.md). This is not a manifest dependency or an execution gate; resolve it only when the requested setup requires it.

## Intent-Based Task Routing

- If the user intent is to read, create, or modify a profile-option definition, you must invoke **Manage Profile Options** (`hcm.global-human-resources.global-human-resources-common.manage-profile-options`). If the intent is to read, set, update, or delete a profile-option value, you must invoke **Manage Administrator Profile Values** (`hcm.global-human-resources.global-human-resources-common.manage-administrator-profile-values`). Return the requested definition or value for reads, and the verified outcome for changes.

- If the user intent includes any common or standard lookup operation, you must invoke **Manage Common Lookups** (`hcm.global-human-resources.global-human-resources-common.manage-common-lookups`) or **Manage Standard Lookups** (`hcm.global-human-resources.global-human-resources-common.manage-standard-lookups`), respectively, and return the results.

- If the user intent includes any value-set operation, you must invoke **Manage Value Sets** (`hcm.global-human-resources.global-human-resources-common.manage-value-sets`) to perform the request and return the results.

- If the user intent includes any descriptive-flexfield operation, you must invoke **Manage Descriptive Flexfields** (`hcm.global-human-resources.global-human-resources-common.manage-descriptive-flexfields`) to perform the request and return the results.

Follow the selected skill's declared workflow and approval gates.

## Dependency Provider References

The routed setup tasks use the following dependency providers or resources. Invoke them only through the selected task's declared workflow and approval gates.

- `core.fusion-api.apps-common.profile-options`
- `core.fusion-api.apps-common.lookups`
- `core.fusion-api.apps-common.value-sets`
- `core.fusion-api.apps-common.descriptive-flexfields`
- `core/fusion-api/apps-common/references/reference-data-sets`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
