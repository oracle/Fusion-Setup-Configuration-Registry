---
skill_id: "hcm.learning-management.recommendations"
name: "Recommendations Implementation Guidance"
description: "Routes released recommendation profile creation and retains operation-specific readiness and withdrawal-planning gates."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Recommendations"
functional_area_code: "ORA_RECOMMENDATIONS"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "recommendations_scope"
  - "recommendations_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/recommendations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/recommendations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/recommendations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_MANAGE_RECOMMENDATION_PROFILES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "Persists sanitized requirements and operation-specific readiness gaps."
required_privileges: []
---

# Recommendations

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

## Purpose and availability

This entry point routes **Available** Recommendations scope under the
[delivery contract](../learning-management-common/references/delivery-coverage.md).
Select [Manage Recommendation Profiles](manage-recommendation-profiles/SKILL.md)
for supported creation. The child owns Core Data Loader execution and approval;
this parent does not execute imports or substitute generic REST/browser calls.

## Routed workflow

1. Reuse the selected implementation project and supplied requirements. If none
   is selected, return to the implementation router/project-intake workflow.
2. Capture the desired business outcome,
   affected objects and unresolved dependency owners using supplied evidence.
3. Record the scope and dependency gaps under the manifest's project locations,
   with an owner and next action. Do not manufacture current tenant facts.
4. Continue independent available work through Learning Management's existing
   offering route. For supported creation, select the child task and complete
   its checks and Core Data Loader approval workflow before any live operation.

The dependency table below supports planning and audit-name reconciliation.
Select providers only through the child task’s declared workflow and checks.

## Completion and error handling

Before handing execution to the child task, perform preflight checks for the
selected project, requested operation and declared provider contracts. The child
and Core own current environment identity, privileges, metadata, payload
validation and exact-load approval. Missing prerequisites block that operation;
this parent must not substitute another execution route.

Planning completion means requirements and gaps are recorded. Execution completion
follows the child task's common flow: validated and approved submission, verified
load status, normal processing/reconciliation, and supported REST readbacks of
the requested configuration and declared results. Preserve the shared Learning
monitoring intervals, wait budgets and resume behavior. Learner UI and deeper
Fusion behavior diagnostics are separately requested activities, not routine
creation-completion gates. Report their verification limits separately; do not
claim delivery or access behavior from successful configuration alone.
Missing input requires a focused clarification; missing provider contracts remain
blocked for the affected capability. Report artifact-persistence failures with
the intended path and next action. Never store credentials, tokens, learner
rosters or raw sensitive payloads. Track the selected run and estimated token
usage through the declared project services and persistence contract.
Redact credentials, secrets, tokens and sensitive learner values from summaries
and diagnostics; retain only safe references to private project evidence.

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not establish a supported Learning operation.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Profile definitions and values; only when the selected task requires them. |
| `core.fusion-api.apps-common.profile-options.lookup` | [core.fusion-api.apps-common.lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md) | Legacy audit name; lookups are a sibling of profile-options. |
| `hcm.hcm-tool.hcm-filtered-lists` | Unavailable provider | No matching skill exists in this repository. Filtered-list setup remains blocked pending its HCM Tool owner; do not substitute person lookup, security profiles or a generic REST call. |

## Setup Tasks

1. [Manage Recommendation Profiles](manage-recommendation-profiles/SKILL.md) (`CUSTOM_MANAGE_RECOMMENDATION_PROFILES`)


## Delivery boundary

Recommendations is available for the current release. Use the nested task for
supported profile creation through Core Data Loader. Current identity, privilege,
metadata, reference, payload and approval checks remain mandatory. Block only
unsupported or unqualified operations; individual withdrawal remains planning
until its protected-action contract is qualified. Release acceptance does not
authorize a particular environment change or waive Core approval.
