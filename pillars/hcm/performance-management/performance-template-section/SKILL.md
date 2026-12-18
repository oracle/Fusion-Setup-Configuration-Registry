---
skill_id: "hcm.performance-management.performance-template-section"
name: "Performance Template Section Implementation Guidance"
description: "Provides HCM Performance Management implementation guidance for the Performance Template Section functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Template Section"
functional_area_code: "ORA_PERFORMANCE_TEMPLATE_SECTION"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "performance_template_section_scope"
  - "performance_template_section_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template-section/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template-section/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template-section/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRA_MANAGE_SECTIONS"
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

# Performance Template Section Implementation Guidance

## Purpose

Provides HCM Performance Management implementation guidance for the Performance Template Section functional area.

## When to Use

Use this functional-area skill after Performance Management scope is confirmed and the project needs performance template section setup planning, baseline export, import sequencing, or validation checkpoints.

For every template section response that mentions an attribute, read and use the exact [Performance Template Section UI labels](performance-template-sections/references/ui-labels.md). This also applies to informational questions and plain-language prompts. Preserve Worker and Manager wording, and distinguish section settings, item-processing settings, and individual Content Items by their displayed context.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Performance Management` (`ORA_PERFORMANCE_MANAGEMENT`)
- Functional area / Setup Object: `Performance Template Section` (`ORA_PERFORMANCE_TEMPLATE_SECTION`)

## Setup Tasks

1. [Performance Template Sections](performance-template-sections/SKILL.md) (`HRA_MANAGE_SECTIONS`)

## Related skills — reference only

These additional references identify profile and rating setup owners, not new
execution dependencies. Supplied labels are not registered aliases. Only the
selected section design activates task-local readiness checks; listing an owner
does not require its setup for every section or authorize creation or changes.
Keep reference resolution separate from approved prerequisite creation and
configuration delegation through the owning task's existing workflow.

| Skill ID or supplied reference label (reference only) | Repository-local skill |
| --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) |
| `hcm-tool: profile-types-and-content-section-configuration` | [hcm.hcm-tool.profile-types-and-content-section-configuration](../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) |
| `hcm-tool: profile-rating-model-configuration` | [hcm.hcm-tool.profile-rating-model-configuration](../../hcm-tool/profile-rating-model-configuration/SKILL.md) |
| `hcm.hcm-tool.profile-management-data-load-migration-and-maintenance-skill` | [hcm.hcm-tool.profile-management-data-load-migration-and-maintenance](../../hcm-tool/profile-management-data-load-migration-and-maintenance/SKILL.md) |
| `hcm-tool: profile-management-content-library-configuration` | [hcm.hcm-tool.profile-management-content-library-configuration](../../hcm-tool/profile-management-content-library-configuration/SKILL.md) |

## Inputs

- `implementation_objective`
- `project_context`
- `performance_template_section_scope`
- `performance_template_section_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Template Sections]({restBaseUrl}/fscmUI/redwood/performance/performance-template-sections/template-sections-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
