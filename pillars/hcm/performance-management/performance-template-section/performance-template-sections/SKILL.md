---
skill_id: "hcm.performance-management.performance-template-section.performance-template-sections"
name: "Performance Template Sections Setup Task Guidance"
description: "Provides task-specific setup guidance for Performance Template Sections under the Performance Template Section functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Template Section"
functional_area_code: "ORA_PERFORMANCE_TEMPLATE_SECTION"
task_code: "HRA_MANAGE_SECTIONS"
task_name: "Performance Template Sections"
parent_skill_id: "hcm.performance-management.performance-template-section"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
  - "hcm.hcm-tool.profile-rating-model-configuration"
  - "hcm.hcm-tool.profile-types-and-content-section-configuration"
  - "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
  - "hcm.hcm-tool.profile-management-content-library-configuration.content-items"
  - "hcm.hcm-tool.profile-management-content-library-configuration.content-types"
  - "hcm.global-payroll.payroll-tools.fast-formulas"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template-section/performance-template-sections/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-template-section/performance-template-sections/current/"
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

# Performance Template Sections Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Performance Template Sections` under `Performance Template Section`.

## Setup Task Skill Contract

- task_code: `HRA_MANAGE_SECTIONS`
- task_name: `Performance Template Sections`
- parent_skill_id: `hcm.performance-management.performance-template-section`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Performance Template Section`
- functional_area_code: `ORA_PERFORMANCE_TEMPLATE_SECTION`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Performance Template Sections` under `Performance Template Section`.

Before answering any template section question that mentions an attribute, read the [Performance Template Section UI labels](references/ui-labels.md). Use those exact labels in explanations, clarification questions, plans, previews, validation findings, and results, whether the input is a prompt, document, or CSV. Keep native CSV headers, JSON keys, and code identifiers unchanged; pair an identifier with its verified UI label when explaining a technical mapping.

## Setup Task Metadata

- Task name: `Performance Template Sections`
- Task code: `HRA_MANAGE_SECTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

### Dependency ownership and handoffs

Use [conditional dependency planning](../../performance-guidance-dependencies.md)
for selected owner work. Rated and profile-content sections consume only their
selected models and sources. A reusable synchronized section does not itself
consume a document type, review period or goal plan: their matching and period
associations are checked by Performance Templates when the section is used.

Reference resolution is read-only. Resolve the existing rating model/level,
profile section, content type, or other applicable reference through
[Reference Lookups](ora-resource/ora_reference_lookups.md). Missing or ambiguous
results do not authorize creation, modification, or a similar-name substitute.
The following are conditional owner handoffs, not prerequisites to invoke for
every section and not new FSCR dependency schema types:

| Requested prerequisite work | Owning workflow | Consumer boundary |
|---|---|---|
| Resolve selected profiles or model-profile content; explicitly requested maintenance | [Profile Management Data Load, Migration and Maintenance](../../../hcm-tool/profile-management-data-load-migration-and-maintenance/SKILL.md) | Require exact selected profile/source identity, effective coverage and verified content under its parent. Use only the declared read contract or owner-verified evidence; no profile or worker update is implied by section selection. |
| Resolve or explicitly create selected competency content | [Content Items](../../../hcm-tool/profile-management-content-library-configuration/content-items/SKILL.md) and [Content Types](../../../hcm-tool/profile-management-content-library-configuration/content-types/SKILL.md) | Resolve the selected item under its exact supported content type and profile section. Seeded types are reference-only; requested supported item creation belongs to its owner. |
| Read or explicitly change an applicable feature profile | [PM Manage Administrator Profile Values](../../performance-management-common/manage-administrator-profile-values/SKILL.md) | Pass exact code, effective-read operation, target/session and project context. For a requested change also pass exact value and level/scope. The owner retains its core provider, preview, approval and re-login requirements. Re-read effective state before resuming; configured values alone are insufficient. |
| Create a new compatible rating model | [Profile Rating Model Configuration](../../../hcm-tool/profile-rating-model-configuration/SKILL.md) | Pass the reviewed rating purpose, Performance Management consumer, scale/level requirements, effective date, explicit selectors and project/environment context. Let the owner perform suitability/reuse checks and its approved creation workflow. It supports create/reuse, not update/delete. Consume creation_or_reuse_result, readback_comparison and consumer_handoffs only when verified; then resolve the exact model and levels for the section. |
| Create prerequisite competency or Skill profile sections with requested subscribers | [Profile Types and Content Section Configuration](../../../hcm-tool/profile-types-and-content-section-configuration/SKILL.md) | Pass the exact seeded profile type, content-section intent, required subscriber meanings, requested operation and project/environment context. The owner validates supported scope and approvals. Its current create-only contract does not permit adding subscribers to an existing section or updating/deleting existing configuration; report that gap rather than submitting an update. After verified supported creation, repeat the consumer lookup and same-section subscriber check. |
| Create a requested Performance Rating Calculation formula | [Fast Formulas](../../../global-payroll/payroll-tools/fast-formulas/SKILL.md) | Pass the explicit formula purpose, supplied calculation logic, effective context and source artifacts. The owner controls validation and its declared loader workflow. Generic task metadata alone does not prove a formula-specific creation or readback contract: if unsupported, return its blocker and retain the section blueprint. Do not invent formula code, a FastFormulaId, or a section-local formula write. |

Invoke a creation/configuration branch only for explicit prerequisite intent,
after the owner confirms its supported route. A request merely to use a named
reference remains reference-only. Do not put provider-owned setup rows in the
section archive or invent a combined load. Each owner retains its existing
approval workflow; do not reuse section approval or add duplicate loader
approval for the same artifact.

Resume only with a verified owner result matching the selected target,
requested identity and business scope. An accepted load, name-only match or
unverified ID is insufficient. Refresh applicable references and effective
profiles, rerun section rules and prepare a fresh section preview. Preserve
successful prerequisite work and report partial completion if the section
fails; do not replay or delete the prerequisite automatically.

Writing Assistant content, goal-plan setup, and downstream template activation
remain separately owned related work. The current section contract does not
declare an automated creator for those requirements. Record the missing owner
capability and hold only the affected readiness claim; do not invent a
spreadsheet uploader, goal-plan writer, or template update. A Questionnaire
section's scoring/weight settings do not themselves request questionnaire
creation or association.

Safe planning can retain unresolved owner work, but an affected import cannot
proceed until its required references and feature checks pass. No dependency
handoff overrides the existing section-type and dependent-field invariants.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Apply the offering-wide [CSV Import Guidance](../../csv_import_guidance.md)
when preparing an import archive.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Performance Template Section`
- Setup task name: `Performance Template Sections`
- Setup task code: `HRA_MANAGE_SECTIONS`

## CSV Export Result Summary

After a successful export, inspect every `*.csv` member in the downloaded ZIP
or extracted folder. Count data rows only, excluding the header row, and exclude
non-CSV files. Include this in the final response with comma-formatted counts:

The ZIP contains **<total> total data records** across its CSV files.

| File | Records |
| --- | ---: |
| `<CSV filename>` | `<data-row count>` |




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.performance-management.performance-template-section` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Template Sections]({restBaseUrl}/fscmUI/redwood/performance/performance-template-sections/template-sections-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
