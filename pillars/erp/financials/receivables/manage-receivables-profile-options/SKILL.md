---
skill_id: "erp.financials.receivables.manage-receivables-profile-options"
name: "Manage Receivables Profile Options"
description: "Creates missing configured values for eligible Receivables profile options through Apps Common Profile Options."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_RECEIVABLES_PROFILE_OPTIONS"
task_name: "Manage Receivables Profile Options"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "fusion_environment_context"
  - "profile_option_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "profile_option_result"
  - "setup_export_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.fusion-api.apps-common.profile-options"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-profile-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-profile-options/current/"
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
  - "Reads the exact configuration and may export current setup for duplicate detection."
  - "Delegates approved creation of a missing configured profile value to Apps Common Profile Options."
required_privileges:
  - "FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for configured-value creation."
---

# Manage Receivables Profile Options

## Purpose

Create a configured value under an existing profile definition in Financials → Receivables. The task searches and selects definitions in the upper grid. Its New action adds a row in the lower Profile Values grid. For a request to create a code, display name, or level definition, direct the user to the separate Manage Profile Options task. This skill creates individual configured values. [Oracle Create and Edit Profile Options](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/create-and-edit-profile-options.html)

## Setup Task Skill Contract

- task_code: `AR_MANAGE_RECEIVABLES_PROFILE_OPTIONS`
- task_name: `Manage Receivables Profile Options`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Intake and validation

1. Resolve the implementation project, Receivables task, selected Fusion environment and acting account through the normal implementation entry point. For a create request, collect Profile Option Code, Profile Level, Profile Value, and the product or username required by that level. Apply the [input rules](ora-resource/ora_input_validation.md) and [defaults](ora-resource/ora_defaulting_rules.md).
2. Load [Apps Common Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) and its [REST contract](../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md). Core owns metadata, resource keys, user GUIDs, body, privilege handling, approval, transport and readback. Bind every read and the eventual Core handoff to the same selected environment and acting account. The User assignment can target a different account.
3. Traverse the ready entry for this task in the [compiled registry](ora-resource/ora_rule_registry.json), starting at `ARPROF.INPUT`. Confirm each prerequisite, use only the declared outcomes, and follow the transitions through one terminal. Consult the [reference rules](ora-resource/ora_reference_lookups.md) for provider eligibility and FSM fallback. Record ambiguous, filtered, denied and incomplete results as unresolved.
4. Apply the [dependency checks](ora-resource/ora_dependency_readiness.md) and [create-only rules](ora-resource/ora_design_enforcement.md). Confirm the exact current scoped child is absent in Core before preparing its create operation. Stop on a duplicate, including an existing blank value or an existing value equal to the proposal.

## Core handoff and verification

The ready terminal hands Core one explicitly scoped create request plus its validated evidence. For a preview request, present the resolved inputs and current state. For an execution request, Core presents the exact target, verified account, profile, level, scope, proposed value and request through its single approval flow. Submit the approved child create once through the shared client. Preserve create-only intent and the approved target through submission. Avoid User upsert and mutation replay. The [Core transport](../../../../../core/fusion-api/rest-api-client/SKILL.md) limits credential-refresh retries to reads. After any read-session refresh, re-establish the acting account through the approved Core identity path before using that read as evidence.

Re-read the exact configured child after a create. Compare its key and stored value with the approved request and apply the [recovery rules](ora-resource/ora_error_handling.md). Follow Core's next-session guidance for effective values. Keep an effective-session observation distinct from proof of the saved assignment.

Use [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md) for an explicit export or duplicate fallback. The catalog flags describe FSM support. Individual value creation uses the Core REST path and the export supplies evidence for that path. Persist sanitized outcomes, artifact references, and token usage through project services.
