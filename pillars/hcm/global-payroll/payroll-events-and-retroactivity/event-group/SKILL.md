---
skill_id: "hcm.global-payroll.payroll-events-and-retroactivity.event-group"
name: "Event Group Setup Task Guidance"
description: "Provides task-specific setup guidance for Event Group under the Payroll Events and Retroactivity functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Events and Retroactivity"
functional_area_code: "ORA_PAYROLL_EVENTS_AND_RETROACTIVITY"
task_code: "CUSTOM_EVENT_GROUP"
task_name: "Event Group"
parent_skill_id: "hcm.global-payroll.payroll-events-and-retroactivity"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "Event Group"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-events-and-retroactivity/event-group/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-events-and-retroactivity/event-group/current/"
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
    - "11.13.27.01.0 or later"
side_effects: []
required_privileges: []
---

# Event Group Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Event Group` under `Payroll Events and Retroactivity`.

## Setup Task Skill Contract

- task_code: `CUSTOM_EVENT_GROUP`
- task_name: `Event Group`
- parent_skill_id: `hcm.global-payroll.payroll-events-and-retroactivity`
- pillar: `HCM`
- offering: `Global Payroll`
- functional_area: `Payroll Events and Retroactivity`
- functional_area_code: `ORA_PAYROLL_EVENTS_AND_RETROACTIVITY`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `Event Group`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including event and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute EVENT_GROUP.LOOKUP_RELEASE
and EVENT_GROUP.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at EVENT_GROUP.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Event Group` under `Payroll Events and Retroactivity`.

## Setup Task Metadata

- Task name: `Event Group`
- Task code: `CUSTOM_EVENT_GROUP`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `Event Group`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


Use the `Event Group` business object with the HDL import route. Confirm its registration and current attribute metadata before generating a load file; the routing metadata alone does not authorize a Fusion import.

## Monitored Entity Resolution

For each monitored entity supplied by name, run resolve_event_group_entity during
EVENT_GROUP.RESOLVE_REFERENCES after the release gate. Its authoritative live
lookup and selection rules are in
[ora-resource/ora_reference_lookups.md](ora-resource/ora_reference_lookups.md).
One returned entity proceeds without an additional entity confirmation; an
ambiguous result requires the user's choice. The Data Loader's final approval
still applies to every load.

The optional local helper
[scripts/resolve_event_entity.py](scripts/resolve_event_entity.py) builds the
supported lookup query with build_lookup_query and evaluates captured results.
It performs no HTTP calls. The host runs the declared GET through the core REST
client and passes complete response pages to the helper. From this skill folder,
run python3 -B scripts/resolve_event_entity.py --input-stdin and send one JSON
line with entityName and pages. Supply a 1-based selectedIndex only after the user
explicitly chooses from those same captured rows. Handle its resolved,
selection_required, not_found, or blocked status according to the resolver.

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

Use the parent functional-area skill `hcm.global-payroll.payroll-events-and-retroactivity` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
