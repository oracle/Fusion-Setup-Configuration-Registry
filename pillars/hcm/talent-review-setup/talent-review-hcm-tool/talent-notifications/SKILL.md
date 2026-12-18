---
skill_id: "hcm.talent-review-setup.talent-review-hcm-tool.talent-notifications"
name: "Talent Review Notifications"
description: "Inspect or enable and disable delivered Talent Review notifications using a validated FSM export and ProductCode HRR, with approved import and independent readback."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review HCM Tool"
functional_area_code: "ORA_TALENT_REVIEW_HCM_TOOL"
task_code: "HRT_MANAGE_TALENT_NOTIFICATIONS"
task_name: "Talent Notifications"
parent_skill_id: "hcm.talent-review-setup.talent-review-hcm-tool"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM talent review setup pillar team"
version: "0.3.2"
inputs:
  - "request_mode"
  - "notification_scope_and_requested_states"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "notification_inventory_and_selection"
  - "immutable_fsm_notification_package"
  - "notification_import_and_readback_result"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
uses_core:
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/current/"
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
  - "Approved FSM export jobs for current-state and readback inspection"
  - "Approved FSM import of selected notification enabled states via core.data-loader"
required_privileges:
  - "Fusion-enforced access to Talent Notifications export; import privilege when changing settings"
oracle_supplied_guidance_files:
  - purpose: "Request and artifact validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Export and import prerequisites"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Authoritative HRR inventory and readback"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Scope and state defaults"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Minimal enabled-state changes"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approvals, execution and failure outcomes"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Authored from the existing FSM notification provider contract and the developer-specified HRR product scope; live HRR validation pending"
---

# Talent Review Notifications

## Purpose

Inspect existing delivered Talent Review notifications or change their enabled state. This task owns the `ProductCode=HRR` partition; it does not invoke or modify the Profile Management notification skill. The catalog task remains `HRT_MANAGE_TALENT_NOTIFICATIONS`, import mode `FSM`, and business object blank.

## Workflow

1. Select the active implementation project and classify intent: `guidance_only`, `inspect_current_settings`, `implementation`, or `continuation`. Guidance makes no external calls. A question about enabled/disabled state is inspection, not a change request.
2. Read [execution contract](references/execution-contract.md), the six declared `ora-resource` files and the release-supported [task rule registry execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md). Use the shipped `ora-resource/ora_rule_registry.json`; resolve its runtime rule plan through Core Data Loader's `resolve-task-rules` gate with the selected project's task-context, exact task name and positive task sequence. Require `taskValidationStatus=ready` and the persisted Talent Review skill selection, with no readiness override. Follow the declared nodes, prerequisites and outcome transitions. Missing or incomplete registry evidence or an ambiguous/wrong task binding blocks execution; do not compile or regenerate the registry at runtime.
3. Run the offline task-local preflight in [preflight.md](references/preflight.md) with project-owned workflow environment context to check the selected target, active Run Book/task binding and effective catalog. Keep OAuth configuration, trust validation and authentication with Core through the selected shared/core workflows; the executor must validate the same selected profile and target before dispatch. Local readiness cannot waive these checks. Fusion enforces permissions on the approved export/import; do not require advance role attestation or claim local checks prove access. Present the exact target and FSM export request and obtain approval immediately before dispatching an export job. Use [task-level-export](../../../../../shared/setup-export/task-level-export/SKILL.md), then [setup-data-validator](../../../../../shared/validation/setup-data-validator/SKILL.md). No direct REST/browser fallback.
4. Use the fresh validated `HRT_NOTIF_SETUP.csv` inventory, filtered exactly to `ProductCode=HRR`. Match explicit notification labels or keys exactly. A semantic or case/whitespace-normalized candidate needs user confirmation; zero or ambiguous matches stop with the reason. IDs, labels and states are never inferred from development samples or a fixed event list.
5. For inspection, use the offline `scripts/notification_state.py inspect` helper, report current state with target/export evidence, and stop without an import or requested-state default.
6. For implementation, use [selection review](references/selection-review.md) and `scripts/notification_review.py` to review every eligible row, normalize explicit chat/CSV choices, and prepare a minimal immutable ZIP. An exact current-state match needs no import. Only `NotifEnabled` may change; never create/delete notifications.
7. Invoke [core.data-loader](../../../../../core/data-loader/SKILL.md) for FSM validation, preview, its own authoritative upload/initiation approval, and status monitoring. Selection confirmation is not upload approval. On accepted initiation report `pending_readback`; continue monitoring the existing request, not resubmitting it.
8. After successful completion, obtain separate approval for an independent fresh FSM export, validate it, and run `scripts/notification_state.py verify-readback` against the recorded immutable review/selection digests and same provider keys. Claim `verified` only when every selected state matches.

## Persistence and boundaries

Follow the manifest's project artifact, run-state and token-usage policies. Record target, mode, source/review/selection/package fingerprints, approvals, export/import IDs, diagnostics and readback under the selected project; never record credentials or token contents. All local helpers are offline and do not grant approvals or implement external transport.

Continuation resumes the recorded request and readback gates. On missing authorization, unsupported workflow, catalog mismatch or failed artifact validation, stop and preserve diagnostics; do not substitute another product's notifications or replay a mutation. Profile Management, Goals, Performance, alert creation and delivery testing are outside this task.

## Error handling

Follow ora_error_handling.md and the selected shared/core failure policy. Persist classified, redacted diagnostics with stage, message, recommended action, artifact references and recorded process status. Never print or persist secrets, token contents or protected runtime material. Offline helper exit codes are 0 for a completed local operation and 2 for a validation/lookup/readback blocker; a local success does not imply Fusion execution. Stop on timeout or failed jobs and use recorded IDs to check status without replaying a mutation.

## Local notification preflight

Use `scripts/notification_preflight.py --project-root project/{project_id} --context <project-owned-context.json> --environment <selected-environment> --sequence <task-sequence> --dry-run` before the export approval gate. Follow [preflight.md](references/preflight.md) for the existing notification context pattern, including `environment_name` and the selected HTTPS `environment` origin. The helper reads only workflow context, catalogs and project evidence, emits redacted JSON, and never loads Core authentication modules, reads OAuth configuration/trust storage or tokens, authenticates, writes files, or calls Fusion. `ready_for_export` is local route readiness; configuration trust, authentication and authorization remain `not_tested`. The selected core/shared executor validates configuration and trust, binds the same profile/target and establishes authentication before dispatch; Fusion enforces operation privileges. Exit 0 means local readiness; exit 2 is a classified blocker.
