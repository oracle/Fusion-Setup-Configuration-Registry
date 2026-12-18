---
skill_id: "hcm.learning-management.external-providers"
name: "External Providers Implementation Guidance"
description: "Captures External Providers requirements and dependency gaps using pod eligibility from the Learning REST/release map; provides no live execution route."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "External Providers"
functional_area_code: "ORA_EXTERNAL_PROVIDERS"
type: "advisory"
execution_mode: "advisory"
owner_team: "HCM learning management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "external_providers_scope"
  - "external_providers_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/external-providers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/external-providers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/external-providers/current/"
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
    - "27.04 or newer"
side_effects:
  - "Persists sanitized requirement and dependency-gap notes in the selected project; performs no provider-configuration operations."
required_privileges:
  - "Fusion Common Environment Information read access for pod-specific release guidance; none for offline intake."
---

# External Providers

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **27.04 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

## Purpose and availability

This catalog-backed entry point records explicitly requested External Providers requirements.
Derive REST compatibility from `learningProviderConfigurations` in the canonical
[REST/release map](../learning-management-common/references/rest-release-map.json)
and the current pod release. This owner remains advisory because its live operation
contract is not implemented. Do not describe a compatible REST API as unavailable
merely because that executor is missing. The shared release check is the only live
lookup selected here; no provider configuration import or mutation is selected.

## Advisory workflow

1. Reuse the selected implementation project and supplied requirements. If none
   is selected, return to the implementation router/project-intake workflow.
2. Explain pod release eligibility and the separate operation-contract gap; capture the desired business outcome,
   affected objects and unresolved dependency owners using supplied evidence.
3. Record the scope and dependency gaps under the manifest's project locations,
   with an owner and next action. Do not manufacture current tenant facts.
4. Continue independent available work through Learning Management's existing
   offering route. Live provider setup requires
   a qualified task contract before any configuration operation.

The dependency table below supports planning and audit-name reconciliation. It
does not authorize executing these providers from this advisory skill.

## Completion and error handling

Completion means requirements and gaps are recorded, not that setup is complete.
Missing input requires a focused clarification; missing provider contracts remain
blocked for the affected capability. Report artifact-persistence failures with
the intended path and next action. Never store credentials, tokens, learner
rosters or raw sensitive payloads. Track the advisory run and estimated token
usage through the declared project services and persistence contract.

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not establish a supported Learning operation.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Profile definitions and values; only when the selected task requires them. |
