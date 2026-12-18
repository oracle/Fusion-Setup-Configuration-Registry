---
skill_id: "hcm.performance-management.check-in-template"
name: "Check-in Template Implementation Guidance"
description: "Provides HCM Performance Management implementation guidance for the Check-in Template functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Check-in Template"
functional_area_code: "ORA_CHECK_IN_TEMPLATE"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.2.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "check_in_template_scope"
  - "check_in_template_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "hcm.hcm-tool.questionnaire"
  - "hcm.benefits-configuration.benefits-eligibility.eligibility-profiles"
  - "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/check-in-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/check-in-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/check-in-template/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_MANAGE_CHECK_IN_TEMPLATES"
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

# Check-in Template Implementation Guidance

## Purpose

Provides HCM Performance Management implementation guidance for the Check-in Template functional area.

## When to Use

Use this functional-area skill after Performance Management scope is confirmed and the project needs check-in template setup planning, baseline export, import sequencing, or validation checkpoints.

For a request to create a questionnaire, use the existing
[HCM Tool Questionnaire workflow](../../hcm-tool/questionnaire/SKILL.md).
That workflow owns questionnaire preparation, validation, approval, and loading.
A questionnaire-only request does not enter Check-In template validation or
import. If the user also requests a template association, resume the nested
Check-In task after the Questionnaire workflow supplies its result; keep
association readiness separate from questionnaire creation.

Likewise, an explicit eligibility-profile creation request delegates to
[Eligibility Profiles](../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md).
Profile-value requests delegate to
[Manage Administrator Profile Values](../performance-management-common/manage-administrator-profile-values/SKILL.md).
Dependency-only requests do not require a template name, template validation,
or a Check-In import. For combined requests, the nested Check-In task consumes
the owning workflow's verified result before resuming the affected association
or feature. A missing reference alone never authorizes creation or enablement.

Accept requirements from the user's prompt, the conversation, or a supplied
document. A BRD label or attachment is not required. The agent records source
references, such as conversation:user-message, without asking the user for
technical trace identifiers.

Use the exact [Check-In Template UI labels](check-in-templates/references/ui-labels.md)
in all user-facing attribute references, including **Worker** and **Manager**.
Retain the displayed role or section when a label appears more than once.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Performance Management` (`ORA_PERFORMANCE_MANAGEMENT`)
- Functional area / Setup Object: `Check-in Template` (`ORA_CHECK_IN_TEMPLATE`)

## Setup Tasks

1. [Check-In Templates](check-in-templates/SKILL.md) (`ORA_MANAGE_CHECK_IN_TEMPLATES`)

## Related skills — reference only

These references and repository-local links are informational, not new
execution dependencies. Listing a skill here does not invoke it, make it a
Check-In prerequisite, or authorize configuration changes. Existing declared
dependencies, conditional workflows, and approval gates remain unchanged.
Apps Common links use canonical repository IDs. Supplied reference labels are
retained where they differ, including the legacy descriptive-flex label; these
labels are not registered aliases. Reference coverage does not establish
implementation readiness.

| Skill ID or supplied reference label (reference only) | Repository-local skill or unresolved reference |
| --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) |
| `core.fusion-api.apps-common.lookups` | [core.fusion-api.apps-common.lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md) |
| `core.fusion-api.apps-common.value-sets` | [core.fusion-api.apps-common.value-sets](../../../../core/fusion-api/apps-common/value-sets/SKILL.md) |
| `core.fusion-api.apps-common.descriptive-flexfields` (supplied label: `core.fusion-api.apps-common.profile-options.descriptive-flex`) | [core.fusion-api.apps-common.descriptive-flexfields](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md) |
| `core/fusion-api/apps-common/references/reference-data-sets` | No skill exists at the supplied path. Related local task: [Manage Reference Data Sets](../performance-management-common/manage-reference-data-sets/SKILL.md); equivalence is unconfirmed. |
| `core/fusion-api/ess-job-submitter` | [core.fusion-api.ess-job-submitter](../../../../core/fusion-api/ess-job-submitter/SKILL.md) |
| `hcm-tool: profile-rating-model-configuration` | [hcm.hcm-tool.profile-rating-model-configuration](../../hcm-tool/profile-rating-model-configuration/SKILL.md) |
| `hcm-tool: profile-management-content-library-configuration` | [hcm.hcm-tool.profile-management-content-library-configuration](../../hcm-tool/profile-management-content-library-configuration/SKILL.md) |
| `hcm-tool: profile-types-and-content-section-configuration` | [hcm.hcm-tool.profile-types-and-content-section-configuration](../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) |
| `hcm.hcm-tool.alert` | [hcm.hcm-tool.alert-foundation](../../hcm-tool/alert-foundation/SKILL.md) |

## Inputs

- `implementation_objective`
- `project_context`
- `check_in_template_scope`
- `check_in_template_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For requirements covering several templates, retain global requirements and
per-template exceptions separately. Apply a stated global calendar, discussion,
or questionnaire requirement to every applicable template; differing populations
or create permissions do not remove a shared requirement. Preserve user names
and participants. When names are absent, propose names that identify population
and purpose, such as "People Team Goal Check-In" and "Organization 1:1
Check-In", and disclose them as suggestions.

The nested task owns the requirements-to-field mapping, semantic validator, and
local import gate. Its gate wraps the existing core preview and approval APIs;
Check-In business validation is not registered in shared or core code. Load the
nested manifest and its direct `ora-resource/` paths for offline planning. Its
local capability metadata does not replace the active central catalog: if that
catalog cannot resolve the task, preserve the blueprint and report the missing
route before any affected external operation.
It also routes conditional feature/calendar profile setup, Office365 agent
readiness, requested questionnaire and eligibility-profile creation, and the
same Skill section's subscriber prerequisite.
Complete safe planning while a dependency is unresolved; report its owner and
the exact import or functional-readiness gate that remains.

Every preview, including a standalone sample and a create or update approval,
must follow the nested task's
[Approval preview](check-in-templates/references/approval-preview.md).
Present the proposed configuration or changes directly in the response using
clear lists or Markdown tables, with exact UI labels and role/section context.
For updates, show current and proposed values for every changed field, including
clears and dependent resets; summarize relevant unchanged settings concisely.
Use ordinary value descriptions instead of recreating UI controls or layout.
Do not generate an HTML preview file unless explicitly requested. Present actual
confirmations as part of the existing loader approval before any template
mutation; clearly label sample-only previews.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Check-in Templates]({restBaseUrl}/fscmUI/redwood/performance/checkin-templates/checkin-templates-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
