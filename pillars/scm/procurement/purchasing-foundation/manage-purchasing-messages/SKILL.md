---
skill_id: "scm.procurement.purchasing-foundation.manage-purchasing-messages"
name: "Manage Purchasing Messages Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Purchasing Messages under the Purchasing Foundation functional area."
layer: "pillar"
pillar: "SCM"
offering: "Procurement"
functional_area: "Purchasing Foundation"
functional_area_code: "ORA_PO_PURCHASING_FOUNDATION"
task_code: "ORA_PO_MANAGE_PURCHASING_MESSAGES"
task_name: "Manage Purchasing Messages"
parent_skill_id: "scm.procurement.purchasing-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "advisory"
execution_mode: "advisory"
owner_team: "SCM procurement pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "approved_configuration_change"
  - "target_environment"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "manual_execution_guidance"
  - "manual_validation_checklist"
  - "manual_task_status"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.common.manual-tasks"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/purchasing-foundation/manage-purchasing-messages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/purchasing-foundation/manage-purchasing-messages/current/"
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
side_effects: []
required_privileges: []
---

# Manage Purchasing Messages

## Purpose

Provide Purchasing-specific routing to the common `FND_MANAGE_MESSAGES` task
through `shared.common.manual-tasks` for reviewing and editing application messages.

**Manual task — guidance only.** The implementer reviews and edits Purchasing
messages in Fusion. Do not open Fusion, operate a browser, call an API, generate
a Data Loader sample, or perform an import or export on the user’s behalf.

## Common Task Routing

Route `ORA_PO_MANAGE_PURCHASING_MESSAGES` to common
[Manage Messages](../../../../../shared/common/manual-tasks/manage-messages.md)
(`FND_MANAGE_MESSAGES`) through
[shared.common.manual-tasks](../../../../../shared/common/manual-tasks/SKILL.md).
The common task owns the standard manual navigation and execution guidance.

Pass `manual_task_name: Manage Messages`, `approved_configuration_change`,
and `target_environment`, reusing supplied values. Preserve the originating
SCM task name and code, `Procurement` offering, `Purchasing Foundation`
functional area, and active project context for scope and audit. Carry supplied
message names, language, and approved text without inventing application codes
or message identities. Resolve the exact Purchasing application and message in
the UI before editing; a similar name is not an exact match.

Return the common task’s `manual_execution_guidance`,
`manual_validation_checklist`, and `manual_task_status`. Clarify only ambiguous
task or change scope. The implementer obtains missing approved configuration
values from the administrator and enters them in Fusion. Do not collect
credentials or completion confirmation in chat.

## Manual Workflow

1. Have the implementer sign in to the target environment and open **Setup and Maintenance**.
2. Locate **Manage Purchasing Messages** under **Procurement → Purchasing Foundation**, or search for the exact task name. Apply the common Manage Messages manual guidance within this Purchasing scope. If access or the task is unavailable, refer the implementer to the setup/security administrator; do not substitute another task or execution route.
3. Review the existing message and apply only the approved change using the available controls. As implementation recommendations, preserve unrelated text, translations, and message tokens; refer unclear fields or token behavior to the administrator before saving.
4. Validate the intended business behavior with safe test data where applicable. Record the environment, implementer, exact message identity and language, approved change reference, and expected versus actual outcome in implementation evidence. Mark validation deferred when no safe scenario is available.

## Catalog and Execution Boundaries

- Task: `ORA_PO_MANAGE_PURCHASING_MESSAGES` — Manage Purchasing Messages.
- Functional area: `ORA_PO_PURCHASING_FOUNDATION` — Purchasing Foundation.
- Available: `Y`; export/import supported: `Y`; CSV export/import supported: `N`.
- Source: `knowledge/setup-task-catalog/effective/setupTasksAll.json`.

Catalog transfer flags and generated Data Loader metadata do not select an
execution route. This skill provides only the common manual task route. Do not
use its generated `REST` default or blank business-object value to generate a
sample or perform a live operation. Refer migration requests to the
administrator’s approved manual procedure; do not create or transfer migration
artifacts through this skill.

Stop on unavailable access, unresolved message identity, unsupported behavior,
or a missing manual procedure. Do not bypass blockers with REST, browser
automation, or a loader. Keep credentials, tokens, and sensitive message values
out of logs and reusable artifacts.

## Usage and Persistence

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Purchasing Messages` under `Purchasing Foundation`.
For export/import requests, explain the manual-only boundary above.

Use the parent functional-area skill for sequencing and scope. When an active
implementation workflow requests durable evidence, use the declared project
artifact locations, project-state services, and token-usage policy. Guidance
alone does not mean a change or validation has been completed.
