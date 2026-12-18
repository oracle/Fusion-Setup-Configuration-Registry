---
skill_id: "hcm.workforce-time-management.time-and-labor-additional.time-attestation-sets"
name: "Time Attestation Sets Setup Task Guidance"
description: "Searches and verifies existing Time Attestation Sets for reuse, or guides task-specific create and edit through FSM CSV under Time and Labor Additional."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "Time and Labor Additional"
functional_area_code: "ORA_TIME_AND_LABOR_ADDITIONAL"
task_code: "ORA_HWM_MANAGE_ATTESTATION_SETS"
task_name: "Time Attestation Sets"
parent_skill_id: "hcm.workforce-time-management.time-and-labor-additional"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.3.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "reference_verification"
  - "reuse_assessment"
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
depends_on:
  - "shared.setup-export.task-level-export"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-additional/time-attestation-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-additional/time-attestation-sets/current/"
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
  - "Reads existing eligible Questionnaires and Time Categories through the shared core REST client when selected by the active workflow."
  - "Writes sanitized project reference evidence and task-scoped package validation artifacts."
required_privileges:
  - "Read access to the selected eligible Questionnaire and Time Category collections."
  - "FSM export access and the separately approved Data Loader privileges for an import."
---

# Time Attestation Sets Setup Task Guidance

## Mandatory Restriction Gate

Before task processing, read [Mandatory Restrictions](ora-resource/ora_design_enforcement.md) and its Restriction Sources. Apply that pre-execution gate to every requested update, field clear and deletion, including direct invocation, prepared-artifact handoff and resumed work. Recheck before preparation and execution when intent, target or evidence changes. Keep the existing graph, release-first order, declared evidence reads and provider approval ownership; passing this gate grants no additional operation or route. Follow its blocked-request disclosure without silently omitting any requested change.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Time Attestation Sets` under `Time and Labor Additional`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_ATTESTATION_SETS`
- task_name: `Time Attestation Sets`
- parent_skill_id: `hcm.workforce-time-management.time-and-labor-additional`
- pillar: `HCM`
- offering: `Workforce Time Management`
- functional_area: `Time and Labor Additional`
- functional_area_code: `ORA_TIME_AND_LABOR_ADDITIONAL`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Time Attestation Sets` under `Time and Labor Additional`.

## Catalog and Route Gate

The effective catalog marks export/import and CSV export/import support as `Y` for this task. Route setup data through the FSM CSV workflow. A fresh, same-task FSM export remains authoritative for the package shape, object CSV layout, fields, keys, and allowed values. If that export cannot be obtained or validated, stop and record the evidence gap; do not infer a REST, HCM Data Loader, or other import route.

## Supported Operations and Data Contract

Read-only search and reuse are supported through the existing same-task export workflow. Reuse returns a verified saved set without preparing a package, changing the set, or importing data. Create and edit retain the FSM CSV contract below.

Supported operations are create and edit of Time Attestation Set records through an approved, task-scoped FSM CSV package only after the route gate passes. The validated reference export confirms the parent member `ORA_HWM_ATTESTATION_SET.csv` with `ItrSetName`, `ItrSetId`, `ViewInstanceName`, `GroupingKey`, `ItrSetDescription`, and `ModuleId`; and the line member `ORA_HWM_ATTESTATION_SET_LNS.csv` with `ORA_HWM_ATTESTATION_SET.ItrSetName`, `ItrSetName`, `ProcessingOrder`, `ItrSetLnId`, `ViewInstanceName`, `GroupingKey`, `QstnrVersionNum`, `QuestionnaireCode`, `TriggerEventCs`, `DisplayLevel`, `QuestionnaireName`, `TcatName`, `ItrSetId`, `QuestionnaireId`, and `TimeCategoryId`. Preserve the exported parent-to-line linkage and grouping-key pattern. An Attestation Set may have no line rows; when a line row exists, `ProcessingOrder` is mandatory and numeric in the prepared package, but the user does not have to provide it. The skill computes sequences from row order under [Processing Sequence Computation](ora-resource/ora_defaulting_rules.md#processing-sequence-computation), starting at 1 for a new set and preserving unchanged saved sequences on edit.

## Search and Reuse Before Creation

Load the [compiled task registry](ora-resource/ora_rule_registry.json) and follow its declared transitions. For a new-set or lookup/reuse request, first use [candidate search and reuse verification](ora-resource/ora_reference_lookups.md#search-and-reuse-scope) and the [reuse-or-create decision](ora-resource/ora_design_enforcement.md#reuse-or-create-decision). Search using the supplied business requirements without requiring create-only fields or applying creation defaults. Show saved configurations, match reasons, differences, and unknowns, then ask whether to **Reuse existing** or **Create new**.

Verify a specifically selected set against the intended behavior before returning its saved name and business configuration. Reuse completes without a ZIP, Data Loader handoff, or import approval. It does not associate the set with a profile or perform another downstream task. Preserve unchanged choices on continuation; explicit edits proceed to the existing validation path. Failures and incomplete evidence follow [error handling](ora-resource/ora_error_handling.md).

Return `reuse_assessment` with the supplied criteria, candidate business configurations, reasons, differences, unknowns, selected saved identity, suitability result, user decision and export evidence references. Keep technical identity internal. Persist it through the existing configuration blueprint and skill-run outputs, bound to the target environment and requirements; do not introduce a separate workspace store. The read-only export dependency is [task-level export](../../../../../shared/setup-export/task-level-export/SKILL.md).

## WTM-owned reference verification

This task owns read-only selection and eligibility verification of existing
questionnaires and time categories. Follow
[reference verification](references/reference-verification.md) at
`TAS_VALIDATE_LOVS`, using the unchanged core REST client and the optional offline
`scripts/attestation_reference_resolver.py` matcher. Record `reference_verification`
with current-target provenance, complete pagination, exact cardinality and selected
business identity. Similar-name suggestions require explicit selection and exact
revalidation; no suggestion changes the create operation or grants import approval.

Questionnaire creation/correction, template work and reusable-question changes
remain separate handoffs to the unchanged Questionnaire functional-area skill.
Missing external support is a dependency blocker; do not edit another offering or
perform Questionnaire mutations here. The WTM lookup does not require any added
HCM Tool verification mode. The earlier out-of-scope additions were removed under explicit authorization; see
the [cleanup record](references/out-of-scope-cleanup.md).

## Display Level value mappings

Map explicit selections case-insensitively: Day to `DAY`, Detail to `DETAIL`,
and Time Card/TimeCard to `TIMECARD`, after whitespace normalization. Show Day,
Detail, or Time Card in the business summary. These authored mappings do not
require export examples. Require one choice; do not default omitted values or
change unrelated saved rows. Other fresh-export, reference, package-validation
and Core Data Loader approval gates remain in force. See the
[value mapping contract](references/reference-verification.md#display-level-and-events).

## FSM CSV Create or Edit Flow

1. After Create new is chosen, or for an explicit edit, validate task-specific inputs, dependencies, supported operation, and the current operation rules. Preserve the selected operation; a matching saved set must not silently turn creation into reuse or edit. Require a distinct confirmed name for creation when the proposed name already exists.
2. Obtain a fresh export for `ORA_HWM_MANAGE_ATTESTATION_SETS` from the same target environment.
3. Populate only the approved task-specific change; retain all unrelated exported values exactly as exported.
4. Validate that the ZIP retains exact-case `ASM_SETUP_CSV_METADATA.xml`, the task-scoped object CSV, valid keys, approved row scope, and no unsupported member changes.
5. Generate the Complete Business Summary and Defaults Applied from verified structured values after validation, lookup resolution, and defaulting.
6. Complete Core Data Loader validation, persist task-local validation evidence for the exact ZIP (not an executable approval envelope), and complete Task Hook validation for the exact validated ZIP.
7. Display one direct link to the exact validated ZIP immediately after the Complete Business Summary and Defaults Applied.
8. Request one approval immediately before upload and import, after every validation gate passes; `core.data-loader` owns that approval and one FSM submission.
9. Reconcile the result through the task's documented read or fresh-export path, using the export-confirmed selectors.

## Time Profile Usage Before Updates

For every edit, resolve the saved set from the fresh same-task export, then run [the update-only Time Profile usage lookup](ora-resource/ora_reference_lookups.md#lookup-execution-rules) through the shared REST client. Filter on the persisted attestation set name, with the current date in the user's active timezone formatted as `YYYY-MM-DD`. Complete all matching pages; missing or incomplete evidence blocks the update.

Follow [the update usage review](ora-resource/ora_design_enforcement.md#existing-set-update-usage-review): display all consuming Time Profiles, current and proposed changes and shared impact before Core Data Loader's one final approval. An unchanged approved import continuation does not bypass this check. Changed date or review inputs require refreshed usage and approval. This read-only check does not change the FSM import route, create behavior, read-only reuse or Questionnaire routing.

## Safety and Refusal Rules

- Do not change unrelated exported values, convert the FSM package to an HCM Data Loader archive, or make direct Fusion REST mutations.
- Do not reuse stale exports, validated ZIPs, or Core Data Loader approval evidence.
- Do not automatically retry a failed, partial, timed-out, or uncertain import.
- Stop if a fresh same-task export cannot be obtained or validated, FSM evidence does not prove the expected import route, or approval is missing or stale.
- On a failed, partial, timed-out, or uncertain import, preserve redacted diagnostics, reconcile current state, and stop.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `reuse_assessment`
- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-time-management.time-and-labor-additional` for functional-area sequencing and scope decisions. The task-local `ora-resource` files own input validation, design gates, and failure behavior. Track token usage for any generated project artifact or skill-run record using the manifest policy.
