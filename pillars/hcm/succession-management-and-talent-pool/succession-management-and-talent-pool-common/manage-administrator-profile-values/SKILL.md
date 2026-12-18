---
skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common.manage-administrator-profile-values"
name: "Manage Administrator Profile Values Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Administrator Profile Values under the Succession Management and Talent Pool Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Succession Management and Talent Pool"
functional_area: "Succession Management and Talent Pool Common"
functional_area_code: "ORA_SUCCESSION_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
task_name: "Manage Administrator Profile Values"
parent_skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM succession management and talent pool pillar team"
version: "0.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "profile_option_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-administrator-profile-values/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-administrator-profile-values/current/"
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
  - "Delegates profile-value reads and explicitly approved writes to Apps Common Profile Options when selected by the active project workflow."
  - "Delegates task export and approved FSM import to the existing shared export and Data Loader workflows."
  - "Persists safe blueprint, validation, execution references, skill-run, and token-usage artifacts in the selected project."
required_privileges:
  - "Privileges required by the selected task export and Data Loader workflows."
  - "Privileges required by Apps Common Profile Options for the selected read or write; FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV for profile-value create, update, or delete."
---

# Manage Administrator Profile Values Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Administrator Profile Values` under `Succession Management and Talent Pool Common`.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- task_name: `Manage Administrator Profile Values`
- parent_skill_id: `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common`
- pillar: `HCM`
- offering: `Succession Management and Talent Pool`
- functional_area: `Succession Management and Talent Pool Common`
- functional_area_code: `ORA_SUCCESSION_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Administrator Profile Values` under `Succession Management and Talent Pool Common`.

## Setup Task Metadata

- Task name: `Manage Administrator Profile Values`
- Task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Succession Management and Talent Pool`
- Functional area / Setup Object: `Succession Management and Talent Pool Common`
- Setup task name: `Manage Administrator Profile Values`
- Setup task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`

## Redwood Succession Profile Values

Apply these settings only when the corresponding feature is in scope. Use the **Manage Administrator Profile Values** task in Setup and Maintenance for these existing profile options:

| Feature | Profile option code | Guide value | Check before handoff |
|---|---|---|---|
| Succession organization chart | `ORA_HRM_ENABLE_SUCCESSION_ORG_CHART` | Site-level `Y` | Confirm users inherit the **Use REST Service – Succession Org Charts REST** aggregate privilege, regenerate data-role grants, and schedule the Succession Plan Incumbents process. |
| AI-suggested candidates | `ORA_HRM_ENABLE_AI_CANDIDATE_RECOMMENDATIONS` | `Y` | Confirm the prerequisites in the guide, including Enhanced Talent Profiles, model/person profiles, AI app activation, and data ingestion. |
| AI suggestion limit | `ORA_HRM_AI_CANDIDATE_RECOMMENDATIONS_LIMIT` | A number below `50`; default `5` | Record the chosen limit and confirm the displayed suggestion count. |

The organization-chart setting and its related access/process steps come from [Enable Succession Organization Charts](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/enable-succession-organization-charts.html). The AI settings and prerequisites come from [Set Up Suggested Successor](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/set-up-suggested-successor.html). Do not treat profile-value changes as authorization to run the process, activate the AI app, or change security roles; route those steps through their own workflows.




## Redwood Talent Pool Profile Values

The supplied Oracle guide **Implement talent pools for Redwood** (`G58510-01`,
2026), section **Overview of implementing talent pools for Redwood**, requires
Redwood Talent Pool pages and refers to **Set profile options for Redwood pages**.
Use Oracle's current [Set profile options for Redwood pages](https://docs.oracle.com/en/cloud/saas/human-resources/rwhcm/how-do-i-set-profile-options-for-redwood-pages.html)
for the global setting and Oracle Search prerequisite. That topic refers to
**HCM Redwood Pages with Profile Options** for release-specific page settings.

| Purpose | Existing profile option | Published enablement value |
|---|---|---|
| Global HCM Redwood experience | `ORA_HCM_VBCS_PWA_ENABLED` | `Y` |
| Redwood Talent Pool pages | `ORA_HRM_TALENT_POOL_REDWOOD_ENABLED` | `Yes` |

The Talent Pool code/value is published in Oracle's [Talent Pool Redwood enablement guidance](https://docs.oracle.com/en/cloud/saas/readiness/hcm/24a/tama-24a/24A-talent-mgmt-wn-f31158.htm).
This historical feature announcement establishes the published setting, not its
current default or editability. Before proposing a change, verify the target
release's current page-profile guidance, definition, allowed stored value,
enabled/updatable level, and existing/effective value. Do not assume that the
display value `Yes` is interchangeable with `Y`, or overwrite a setting that
already meets the requirement. If current release guidance or metadata cannot
be resolved, report the setting pending and stop before a write.

Confirm Oracle Search readiness as a prerequisite; profile-value configuration
does not authorize search setup or ingestion. Disclose that the global option
affects Redwood across HCM applications and include its wider impact in the
reviewed change preview.

For requested profile-value discovery, effective-value verification, or a live
value change, delegate to `core.fusion-api.apps-common.profile-options` at
[Apps Common Profile Options](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md)
only when the active project workflow selects that operation. Pass the confirmed
environment, exact option code, level, current/proposed value, and requested
operation. Preserve the existing FSM setup-data route above when an approved
export/import package is the requested operation; do not substitute REST for
that route. The common service owns its read-before-write checks, privilege
checks, immediate approval, and error handling.

Record the verified source/release, existing and proposed values, selected
level, change result, and any pending checks in this task's blueprint and
validation outputs. After a value change, tell the user to sign out and sign
back in, then verify the effective values and Redwood Talent Pool page in the
new session through the active workflow's declared verification route. If that
route is unavailable, leave page verification pending.

## Provider Preflight and Result Handling

For profile operations, pass `fusion_environment_context`, the confirmed
`profile_option_request`, and `execution_options` to the common profile-options
provider. Delegate preflight, failure classification, retry controls, and
diagnostics to the selected provider, preserving its approval boundaries.
Return its `execution_result`, `diagnostics`, and `audit_summary`; persist safe
execution references and unresolved checks through the existing blueprint,
validation, and skill-run outputs. Redact credentials, tokens, and sensitive
profile values according to the provider's rules.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `profile_option_request`
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `execution_result`
- `diagnostics`
- `audit_summary`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
