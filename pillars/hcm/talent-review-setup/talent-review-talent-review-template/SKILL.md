---
skill_id: "hcm.talent-review-setup.talent-review-talent-review-template"
name: "Talent Review Talent Review Template Implementation Guidance"
description: "Provides HCM Talent Review Setup implementation guidance for the Talent Review Talent Review Template functional area."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Talent Review Template"
functional_area_code: "ORA_TALENT_REVIEW_TALENT_REVIEW_TEMPLATE"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM talent review setup pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "talent_review_talent_review_template_scope"
  - "talent_review_talent_review_template_requirements"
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
  - "hcm.hcm-tool.profile-rating-model-configuration"
  - "hcm.hcm-tool.profile-management-content-library-configuration"
  - "hcm.hcm-tool.profile-types-and-content-section-configuration"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core/fusion-api/ess-job-submitter"
  - "hcm.hcm-tool.alert-foundation"
  - "hcm.hcm-tool.talent-profile-notifications-and-alerts-configuration"
  - "hcm.hcm-tool.person-notes-visibility"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-talent-review-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-talent-review-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-talent-review-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS"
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

# Talent Review Talent Review Template Implementation Guidance

## Purpose

Provides HCM Talent Review Setup implementation guidance for the Talent Review Talent Review Template functional area.

## When to Use

Use this functional-area skill after Talent Review Setup scope is confirmed and the project needs talent review talent review template setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Talent Review Setup` (`ORA_TALENT_REVIEW_SETUP`)
- Functional area / Setup Object: `Talent Review Talent Review Template` (`ORA_TALENT_REVIEW_TALENT_REVIEW_TEMPLATE`)

## Setup Tasks

1. [Configure Talent Review Dashboard Options](configure-talent-review-dashboard-options/SKILL.md) (`HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS`)

## Related skills — reference only

These supplied reference labels identify the repository-local owners below;
they are not registered aliases or additional execution dependencies. Existing
declared dependencies, task-local workflows and approval gates remain
authoritative. Reference resolution does not authorize configuration changes.
The Profile Management notification provider is separate from the local
Talent Review notification workflow and does not implement Talent Review notifications.

| Supplied reference label (reference only) | Repository-local skill |
| --- | --- |
| `core/fusion-api/apps-common/references/reference-data-sets` | No skill exists at the supplied path. Related local task: [Manage Reference Data Sets](../talent-review-common/manage-reference-data-sets/SKILL.md); equivalence is unconfirmed. The local task returns `PROVIDER_SKILL_UNAVAILABLE` for unsupported operations. |
| `hcm-tool: profile-rating-model-configuration` | [hcm.hcm-tool.profile-rating-model-configuration](../../hcm-tool/profile-rating-model-configuration/SKILL.md) |
| `hcm-tool: profile-types-and-content-section-configuration` | [hcm.hcm-tool.profile-types-and-content-section-configuration](../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) |
| `hcm-tool: talent-profile-notifications-and-alerts-configuration` | [hcm.hcm-tool.talent-profile-notifications-and-alerts-configuration](../../hcm-tool/talent-profile-notifications-and-alerts-configuration/SKILL.md) |

## Inputs

- `implementation_objective`
- `project_context`
- `talent_review_talent_review_template_scope`
- `talent_review_talent_review_template_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
