---
skill_id: "hcm.performance-management.performance-template"
name: "Performance Template Implementation Guidance"
description: "Provides HCM Performance Management implementation guidance for the Performance Template functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Template"
functional_area_code: "ORA_PERFORMANCE_TEMPLATE"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "performance_template_scope"
  - "performance_template_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRA_MANAGE_PERFORMANCE_TEMPLATES"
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

# Performance Template Implementation Guidance

## Purpose

Provides HCM Performance Management implementation guidance for the Performance Template functional area.

## When to Use

Use this functional-area skill after Performance Management scope is confirmed and the project needs performance template setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Performance Management` (`ORA_PERFORMANCE_MANAGEMENT`)
- Functional area / Setup Object: `Performance Template` (`ORA_PERFORMANCE_TEMPLATE`)

## Performance Template execution policy

Creation and updates use validated FSM import/export through `core.data-loader`.
Performance Template and related setup-resource REST adapters are read-only;
this applies to child resources and explicit REST requests as well. Follow the
nested task's execution policy. Unsupported FSM effects stop without a REST
mutation fallback.

## Setup Tasks

1. [Performance Templates](performance-templates/SKILL.md) (`HRA_MANAGE_PERFORMANCE_TEMPLATES`)

## Related skills — reference only

These additional references identify related setup owners; they are not new
execution dependencies or mandatory prerequisites for every template. Supplied
labels map to the repository-local skills below and are not registered aliases.
Task-local conditional readiness and declared dependencies remain authoritative.
Reference resolution does not authorize creation, profile-option checks do not
authorize enablement, and configuration changes require the owning task's
existing workflow and approval. No reference here introduces an execution route.

| Skill ID or supplied reference label (reference only) | Repository-local skill or unresolved reference |
| --- | --- |
| `core.fusion-api.apps-common.value-sets` | [core.fusion-api.apps-common.value-sets](../../../../core/fusion-api/apps-common/value-sets/SKILL.md) |
| `core.fusion-api.apps-common.profile-options.descriptive-flex` | [core.fusion-api.apps-common.descriptive-flexfields](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md) |
| `core/fusion-api/apps-common/references/reference-data-sets` | No skill exists at the supplied path. Related local task: [Manage Reference Data Sets](../performance-management-common/manage-reference-data-sets/SKILL.md); equivalence is unconfirmed. |
| `core/fusion-api/ess-job-submitter` | [core.fusion-api.ess-job-submitter](../../../../core/fusion-api/ess-job-submitter/SKILL.md) |
| `hcm.hcm-tool.approval-rules-skill` | [hcm.hcm-tool.approval-rules](../../hcm-tool/approval-rules/SKILL.md) |
| `hcm.hcm-tool.approval-task-skill` | [hcm.hcm-tool.approval-task](../../hcm-tool/approval-task/SKILL.md) |
| `hcm-tool: profile-types-and-content-section-configuration` | [hcm.hcm-tool.profile-types-and-content-section-configuration](../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) |
| `hcm-tool: profile-rating-model-configuration` | [hcm.hcm-tool.profile-rating-model-configuration](../../hcm-tool/profile-rating-model-configuration/SKILL.md) |
| `hcm.hcm-tool.profile-management-data-load-migration-and-maintenance-skill` | [hcm.hcm-tool.profile-management-data-load-migration-and-maintenance](../../hcm-tool/profile-management-data-load-migration-and-maintenance/SKILL.md) |
| `hcm-tool: profile-management-content-library-configuration` | [hcm.hcm-tool.profile-management-content-library-configuration](../../hcm-tool/profile-management-content-library-configuration/SKILL.md) |
| `hcm-tool: talent-profile-notifications-and-alerts-configuration` | [hcm.hcm-tool.talent-profile-notifications-and-alerts-configuration](../../hcm-tool/talent-profile-notifications-and-alerts-configuration/SKILL.md) |
| `hcm.hcm-tool.alert` | [hcm.hcm-tool.alert-foundation](../../hcm-tool/alert-foundation/SKILL.md) |
| `hcm.hcm-tool.questionnaire` | [hcm.hcm-tool.questionnaire](../../hcm-tool/questionnaire/SKILL.md) |

## Inputs

- `implementation_objective`
- `project_context`
- `performance_template_scope`
- `performance_template_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Apply the [Performance Management](../SKILL.md) Infer First Intake Policy when interpreting a business requirements document. Carry stated performance-template purpose, population, participants, rating, section, process, and eligibility intent into the plan; ask only for unresolved choices that materially change the requested outcome.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Templates]({restBaseUrl}/fscmUI/redwood/performance/performance-templates/template-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
