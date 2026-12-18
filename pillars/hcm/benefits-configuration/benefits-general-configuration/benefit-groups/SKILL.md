---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.benefit-groups"
name: "Benefit Groups Setup Task Guidance"
description: "Provides task-specific setup guidance for Benefit Groups under the Benefits General Configuration functional area."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_BENEFIT_GROUPS"
task_name: "Benefit Groups"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "benefitGroups"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM benefits configuration pillar team"
version: "0.1.1"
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
uses_core:
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/benefit-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/benefit-groups/current/"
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
  - "Reads the selected-environment legalEmployersLov when the active workflow authorizes reference validation."
  - "Reads selected-environment benefitGroups for advisory name uniqueness when the active workflow selects the name-check step."
required_privileges:
  - "Read access to the selected-environment legalEmployersLov for supplied LegalEmployer values."
  - "Read access to selected-environment benefitGroups for application name-uniqueness evidence; unavailable advisory evidence is disclosed for user decision."
---

# Benefit Groups Setup Task Guidance

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Benefit Groups` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_BENEFIT_GROUPS`
- task_name: `Benefit Groups`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `benefitGroups`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Benefit Groups` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Benefit Groups`
- Task code: `BEN_MANAGE_BENEFIT_GROUPS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `benefitGroups`

## HDL Business Object

Use `benefitGroups` as the HDL business object for this task. `Benefit Groups`
is the setup-task display name; use the current Fusion Data Loader sample to
confirm the DAT filename, section header, attributes, keys, and supported
operations before preparing an artifact.

When a `benefitGroups.LegalEmployer` value is supplied, validate it through
the read-only [legal employer lookup](ora-resource/ora_reference_lookups.md)
using `core.fusion-api.rest-api-client` only when the active project workflow
selects that lookup step. Query `legalEmployersLov` with `q=Name` and require
an exact `Name` match; preserve the supplied value. A 403 records
`unverified_forbidden` without failing field validation. It does not verify
the value, so resolve access or use another workflow-approved authoritative
check before a live load. If only `LegalEntityId` is supplied, do not infer a
`LegalEmployer` name or run this name lookup.

Read [input validation](ora-resource/ora_input_validation.md),
[reference lookups](ora-resource/ora_reference_lookups.md),
[dependency readiness](ora-resource/ora_dependency_readiness.md),
[defaulting](ora-resource/ora_defaulting_rules.md),
[design enforcement](ora-resource/ora_design_enforcement.md), and
[error handling](ora-resource/ora_error_handling.md) before preflight or live
activity. Keep DAT validation and loading on `core.data-loader`.

## Update and Delete User-Key Validation

For Update and Delete, validate whether the current record satisfies the supplied
user key under the current live HDL schema. Do not require a separate exact
record identity or BenefitGroupId when the user key is sufficient. Use
workflow-approved current-record evidence; stop if the key is missing, does not
match the current record, is ambiguous, or cannot be verified. For a rename,
validate the current record against the original user key before applying the
proposed name. Retain Core Data Loader schema validation and approval gates.

## Delete Intent Gate

Before preparing a delete artifact or previewing a supplied one, require explicit
destructive intent for the target identified by its validated user key, selected environment, and deletion
scope. A clear user request covering those facts satisfies this intent gate;
otherwise stop and ask the user to confirm the missing target or destructive
scope. Do not infer intent from a supplied DAT, action code, or validated user key.

Retain the intent evidence with the task validation record and recheck it when
the target, environment, or deletion scope changes. This gate adds no deletion
capability beyond current metadata and does not authorize execution. Preserve
`core.data-loader`'s approval for the exact immutable artifact immediately before
submission; do not add a duplicate execution-approval prompt.

## Name Uniqueness Recommendation

On Create, or an edit that explicitly changes `BenefitGroupName`, check name
uniqueness within the submitted input and against application records through
the workflow-selected `resolve_benefit_group_name` read-only lookup. Follow the
[design recommendation and presentation contract](ora-resource/ora_design_enforcement.md)
before Core Data Loader handoff. Show the exact supported proposal, state
No change has been made, and record Apply, Keep as configured, or Skip.
Do not invent naming patterns or business values.

Apply stages only the exact displayed selected name changes and revalidates
them, including input and application uniqueness. Keep as configured and Skip
retain submitted values. An explicit decision and acknowledgement of final
duplicate or unverified warnings permits continuation for this best practice.
On resume, show a fresh warning only when its final evidence has not already
been acknowledged. Regenerate and validate changed HDL artifacts before
`core.data-loader` preview; retain its separate approval for the exact final
artifact and environment. Recommendation decisions authorize no Fusion write.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.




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

## Loader Boolean Values

For an included attribute declared by current loader metadata as Boolean or Flag,
write true or Yes as `Y` and false or No as `N`; preserve `Y` or `N`; do not add an
omitted attribute or change REST read values. Apply this rule within the task's
declared Data Loader route, retaining task-specific input restrictions and
required defaults.

## Implementation Notes

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
