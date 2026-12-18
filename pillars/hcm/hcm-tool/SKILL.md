---
skill_id: "hcm.hcm-tool"
name: "HCM Tool"
description: "Coordinates HCM Tool implementation guidance and routes work to existing functional-area skills."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
source_catalog: "knowledge/setup-task-catalog/effective/Offerings_catalog.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "HCM HCM Tool pillar team"
version: "0.1.2"
inputs:
  - "native_source_file"
  - "implementation_objective"
  - "project_context"
  - "hcm_scope"
  - "hcm_tool_requirements"
outputs:
  - "hcm_tool_scope"
  - "functional_area_skill_plan"
  - "hcm_tool_work_products"
  - "token_usage_record"
depends_on:
  - "shared.project-intake.scope-definition"
  - "shared.implementation-planning.offering-task-map-builder"
uses_core:
  - "core.project-mgmt.project-state-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.artifact-version-manager"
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
  - "scope"
  - "skill_path"
  - "setup_task_sequence"
  - "design_decisions"
  - "configuration_blueprints"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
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

# HCM Tool

## Supplied Native Data Loader Sources

Route supplied loader-ready profile sources through the [shared native-source policy](profile-management-data-load-migration-and-maintenance/references/native-server-source-route.md) before applying generator-only coverage limits. Use the exact task and its declared native validation branch. Preserve typed/guided generation checks and controlled certifications. Core owns live approval and execution; the pillar owns automatic status continuation.

## Purpose

Coordinates HCM HCM Tool implementation guidance across functional areas, setup tasks, and standard implementation activities.

## When to Use

Use this offering-level skill after HCM Tool is in scope and before routing to a specific functional-area skill.

## Catalog Identity

- Pillar: `HCM`
- Pillar slug: `hcm`
- Offering code: `CUSTOM_HCM_TOOL`
- Offering slug: `hcm-tool`
- Offering folder: `pillars/hcm/hcm-tool`
- Offering mapping source: `knowledge/setup-task-catalog/effective/pillars-offerings-mapping.json`
- Setup task catalog source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`

## Routing Responsibility

Select existing functional-area and setup-task skills that match the confirmed implementation scope and effective catalog under the catalog-backed path pattern:

```text
pillars/hcm/hcm-tool/{functional-area-slug}/
```

When a required skill is missing, disabled, ambiguous, or does not support the requested operation, use the setup catalog below to identify the matching functional area, report the workflow gap and required action by its HCM Tool owner, and stop the affected branch. Do not generate a child skill or substitute an undeclared execution route during implementation.

## Native Profile Management Data Loads

Route requests to create or maintain profiles from native Data Loader sources
(including Enhanced Talent Profile workbooks with child sheets) to
[Profile Management Data Load, Migration, and Maintenance](profile-management-data-load-migration-and-maintenance/SKILL.md).
That skill explicitly delegates support and mapping validation to the target's
live registered Data Loader metadata through Core's session. Do not reject a
new server-supported section because an old pillar adapter lacks its name, or
misroute profile master data into Profile Types setup configuration. Use the
complete source, declared task rules, final-preview approval and automatic
30-second monitoring for up to 1800 seconds with the user stop option.

## Inputs

- `implementation_objective`
- `project_context`
- `hcm_scope`
- `hcm_tool_requirements`

## Outputs

- `hcm_tool_scope`
- `functional_area_skill_plan`
- `hcm_tool_work_products`
- `token_usage_record`

## Functional Areas From Catalog

Source: `knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`
Offering code: `CUSTOM_HCM_TOOL`
Functional area count: `14`
Setup task count: `40`

- `CUSTOM_QUESTIONNAIRE`: Questionnaire
- `CUSTOM_APPROVAL_RULES`: Approval Rules
- `CUSTOM_APPROVAL_TASK`: Approval Task
- `CUSTOM_APPROVAL_OPTIONS`: Approval Options
- `CUSTOM_PERSON_NOTES`: Person Notes Visibility
- `CUSTOM_PROFILE_RATING_MODEL`: Profile Rating Model Configuration
- `CUSTOM_TALENT_PROFILE_CONTENT_LIBRARY`: Profile Management Content Library Configuration
- `CUSTOM_PROFILE_TYPES_AND_CONTENT_SECTION`: Profile Types and Content Section Configuration
- `CUSTOM_TALENT_PROFILE_NOTIFICATIONS_AND_ALERTS`: Talent Profile Notifications and Alerts Configuration
- `CUSTOM_ALERT_FOUNDATION`: Alert Foundation
- `CUSTOM_PULSE_SURVEY_FOUNDATION`: Pulse Survey Foundation
- `CUSTOM_TOUCHPOINTS_AGGREGATE_DATA_PROCESS`: Touchpoints Aggregate Data Process
- `CUSTOM_HCM_FILTERED_LISTS_FOUNDATION`: HCM Filtered Lists Foundation
- `CUSTOM_PROFILE_MANAGEMENT_DATA_LOAD_MIGRATION_AND_MAINTENANCE`: Profile Management Data Load, Migration, and Maintenance

## Implementation Notes

- Keep offering-level planning, scope decisions, sequencing, and cross-functional-area handoffs in this skill.
- Delegate functional-area-specific implementation guidance to existing child skills under this offering folder.
- Follow the selected child's declared prerequisites, execution route, approval gates, and verification requirements.
- Use the selected child's bundled `ora-resource/` guidance when available; report missing guidance required by its workflow to the owning team.
- Keep skill creation and repository authoring outside this implementation workflow.
