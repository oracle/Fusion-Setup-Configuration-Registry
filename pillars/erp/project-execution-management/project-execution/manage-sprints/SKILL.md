---
skill_id: "erp.project-execution-management.project-execution.manage-sprints"
name: "Manage Sprints Setup Task Guidance"
description: "Creates one or more sprints in an FSM load, updates one sprint per load, verifies saved sprints, and exports native Manage Sprints CSV packages through FSCR."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJT_MANAGE_SPRINTS"
task_name: "Manage Sprints"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.6.1"
inputs:
  - "operation"
  - "target_context"
  - "sprint"
  - "sprints"
  - "project_context"
  - "data_load_request_reference"
outputs:
  - "sprint_task_result"
  - "import_preflight_artifact_reference"
  - "data_load_request_reference"
  - "export_artifact_reference"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
  - "core.data-loader.task-hook"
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
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-sprints/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-sprints/current/"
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
    - "Oracle Fusion Cloud Project Management 26D"
side_effects:
  - "Delegates authorized Sprint REST reads and starts the requested FSM export process through the owning workflow."
  - "Prepares and submits one native FSM archive per approved Data Loader request."
  - "Records plans and validation evidence through the selected project workflows."
required_privileges:
  - "Read access to the Sprints REST resource in the selected Fusion context."
  - "Export Import Functional Setups User and task-specific access for Manage Sprints FSM export and import."
  - "Access to the Data Loader operations and active project task context required by its workflow."
---

# Manage Sprints

## Purpose

Use this task to develop and verify sprint definitions in Project Execution
Management. A sprint is a named planning period for implementing project
requirements.

## Operations

| Operation | Result |
|---|---|
| `list` | Read the complete visible Sprint collection in the selected context. |
| `read` | Verify one saved sprint by Sprint ID or exact Sprint Name. |
| `plan_create` | Validate a proposed sprint and resolve any visible name match. |
| `plan_update` | Validate proposed date or Description changes against the verified saved sprint. |
| `create` | Save one or more sprints in one governed FSM import. A new name creates a sprint, and a verified exact saved name updates it. |
| `update` | Update the dates or Description of one verified sprint through the same FSM workflow. |
| `status` | Report the retained import's load status and verify each saved sprint after terminal success. |
| `export_template` | Export the native Manage Sprints CSV template. |
| `export_data` | Export visible current setup data when explicitly requested. |

Select `create` or `update` when the user requests a saved change. Select
`plan_create` or `plan_update` when the user requests a read-only plan.
Standalone imports and changes outside the listed scope use the task's
unsupported outcome. Use the requested `fusionEnv.properties` profile for
all delegated operations. For a new sprint, collect Name, Start Date and End
Date. Description is optional. A new sprint defaults to a blank description
when it is omitted. For an update, collect its current exact name or ID and
the fields to change. Preserve omitted optional fields on any existing sprint.
Set `Description` to `""` to clear it explicitly. Fusion validates Description
length at import. A Description-only update may preserve an existing equal
date pair. Creates and requests that supply a date require Start Date before
End Date.
Normalize unambiguous calendar dates such as
`5th Dec 2026` to `2026-12-05`, preserving names and descriptions literally.

## Read order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
3. [Reference lookups](ora-resource/ora_reference_lookups.md)
4. [Defaulting rules](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Outcomes and error handling](ora-resource/ora_error_handling.md)

## Task rule evaluation

1. Resolve the task and operation. Use the delegated workflows from the
   same FSCR checkout as this task. Use `sprint` for a single record or a
   `read` selector. For bulk create use `sprints` with one object per
   proposed sprint in the requested order. Apply the
   [field mapping](#native-field-mapping) and retain each supplied field's
   presence.
2. Select the exact `PJT_MANAGE_SPRINTS` task from the compiled
   [rule registry](ora-resource/ora_rule_registry.json). Require a ready
   graph whose node sources, applicability, rules, prerequisites and
   transitions agree with the task resources. Report missing or stale
   guidance before using a resolver.
3. Start at the registry's start node. Evaluate each applicable node when its
   prerequisites hold, perform only the declared action, and follow the
   recorded outcome to its declared successor. Delegate Sprint GETs to
   `core.fusion-api.rest-api-client` using the selected Fusion profile
   and the declared relative paths. Apply the target and connection checks in
   [Dependency readiness](ora-resource/ora_dependency_readiness.md).
   For a create or update, supply the export evidence below to the design
   node before it qualifies the native key. On an unresolved result, stop
   the dependent path and record the owner and next action.
4. Return the declared terminal outcome. Dates and other field comparisons
   apply only to the proposed request and the verified target baseline.
   Plans and scoped no-match results cannot establish saved setup or a
   downstream assignment dependency.

## FSM create and update

1. Evaluate the original request through [task rule evaluation](#task-rule-evaluation).
   After REST and date checks, use the active project workflow's retained
   context as described by [Dependency readiness](ora-resource/ora_dependency_readiness.md)
   and the local `resolve_sprint_import_context` lookup. Use the exact task
   and sequence from the generated task context. This task uses that context
   for its handoff without a separate live Run Book lookup. Obtain
   explicit authorization for a current setup-data export unless the user has
   already requested it for this preflight. Delegate a fresh, unfiltered
   populated export through [FSM export](#fsm-export) and pass the verified
   package to [Design enforcement](ora-resource/ora_design_enforcement.md).
   Apply the native identity check before returning a candidate or
   `ALREADY_MATCHES`. Stop on any issue. Read-only lists, reads and plans
   use their scoped REST evidence.
2. For a create or update candidate, use a verified native template export for
   the same task, environment and revision. Acquire it with
   [FSM export](#fsm-export) when no suitable template exists. Retain the
   populated export reference with the normalized request and REST evidence.
   Retain the independently verified saved baseline for every existing sprint,
   including exact saved matches in a create request.
   Preflight new artifact paths through the Artifact Registry
   workflow. Use [the local archive contract](#prepare-and-verify-the-archive)
   to prepare one ZIP under the task's project artifacts, with one parent
   row per requested sprint in request order.
3. Use [Data Loader's task-routed preflight and Task Hook](../../../../../core/data-loader/SKILL.md#task-hook-routing)
   for the exact archive. Pass the active project, selected Fusion profile,
   and the same Run Book configuration throughout. Use the public
   `--run-config` option when an explicit project Run Book configuration is
   needed. Require a retained Data Loader preflight for FSM with task routing
   and mapping complete.
   Require its Run Book ID and host to match the retained project context and
   selected Fusion profile. Use the owning upload command's `--task-routed` and
   `--preflight-envelope-output` options for this read-only stage.
   Resolve the exact Manage Sprints task through its Task Hook. Read its
   returned execution guide and evaluate all applicable nodes against the
   original request and exact final archive. Reapply the native identity
   check using the retained populated export and current REST evidence.
   If either source is stale, inconsistent, or no longer supports any row,
   stop and obtain fresh evidence through its owning workflow before
   preparing a new candidate. Use the verified final ZIP and digest at
   `PJT.SPRINT.VALIDATE_CREATE_ARCHIVE` or `PJT.SPRINT.VALIDATE_UPDATE_ARCHIVE`.
4. When the graph returns `READY_FOR_LOADER`, show the intended action and
   effective values for every row. Show the saved identity and field changes
   for each existing sprint, including those in a create request.
   Retain the preflight baselines alongside the preview for the exact archive.
   FSM matches by Sprint Name. A request that requires an atomic insert-only
   guarantee cannot use this route. Apply the
   [approval and attribution rules](ora-resource/ora_error_handling.md).
   Present Data Loader's approval preview and follow its approval, archive
   verification and submission workflow with this caller-side check before
   handing off for upload:

   - After approval and archive verification, recheck every approved row
     immediately before the Data Loader submission handoff. Apply this check
     to same-prompt approvals as well. Use the same authorized Fusion profile
     and account and delegate the reads through the existing
     [Sprint collection and item lookups](ora-resource/ora_reference_lookups.md#live-lookups).
   - For each row approved as existing, require the exact import name to
     resolve uniquely to the approved `SprintId`. Independently read that item
     and compare `SprintId`, literal `SprintName`, `StartDate`, `EndDate`, and
     nullable `Description` directly with the retained `savedSprint` or
     `savedSprints` baseline. Compare all five saved values, including any
     fields supplied in the request. For each row approved as new, require
     continued scoped absence of an exact or possible name match.
   - If an identity or saved value changed, a new name now has a possible
     match, or any lookup is unavailable, incomplete or ambiguous, return
     `BLOCKED` for the entire load before upload. Record the affected rows
     and reasons.
     Invalidate the prior approval for submission. If a change is still
     required, rerun preflight with fresh evidence, present the new preview
     and obtain fresh approval.
   - When all rows pass, hand off the original approved archive as one load
     using the retained preflight and the Task Hook's verified
     `taskValidationEnvelope` unchanged. Preserve the approved target,
     operation and selected task context. An edit after the final read can
     still race with Fusion's asynchronous import.
5. Record the retained request and returned load identifiers. Report
   accepted initiation as in progress. For results, use the
   [Data Loader status workflow](../../../../../core/data-loader/SKILL.md#inspect-data-load-status-or-information)
   with that request. After terminal success and row-error review, resolve
   each exact name and independently read its Sprint ID through the same
   authorized connection. Compare Name, both dates and Description for every
   approved row, including the preserved update values. Verify a clear as a
   null or empty saved Description. Require the original Sprint ID for each
   existing sprint. Report `VERIFIED` only when all checks agree.

## Native FSM package

| Native member | Expected header or content |
|---|---|
| `PT_PROJECT_SPRINT.csv` | `"SprintName","EndDate","SprintDesc","StartDate"` |
| `PT_PROJECT_SPRINT_TRANSLATION.csv` | `"PT_PROJECT_SPRINT.SprintName","Language","SourceLang","SprintDesc","SprintName"` |
| `ASM_SETUP_CSV_METADATA.xml` | Original template metadata for this task and target revision. |

Retain the template member paths, member order and headers. Use UTF-8 without a
BOM and comma-separated records with LF line endings in the parent CSV. Write
one parent data row per approved sprint. Keep the translation CSV header-only
and retain byte-identical metadata.

## Native field mapping

| Business field | Request and REST field | Parent CSV column | Value rule |
|---|---|---|---|
| Name | `SprintName` | `SprintName` | Literal import key, including punctuation and spacing. Use the verified saved name for every existing sprint, including an exact match in a create request. |
| Start Date | `StartDate` | `StartDate` | Normalize to `YYYY-MM-DD` and write `YYYY/MM/DD` in the CSV. |
| End Date (Finish Date) | `EndDate` | `EndDate` | Use the same date formats as Start Date. |
| Description | `Description` | `SprintDesc` | Write supplied text literally. An explicit blank requests a clear. For a new sprint, omission writes an empty cell. For an existing sprint, omission copies the saved Description into the full import row, with an empty cell for saved null. |
| Sprint ID | `SprintId` | None | Fusion assigns the ID after save. Use it as an optional update selector and for REST identity checks before submission and during readback. |

In populated exports, the translation CSV's `PT_PROJECT_SPRINT.SprintName`
references the parent import key. Its final `SprintName` column holds the
localized name, and `SprintDesc` holds the localized description. `Language`
identifies the translation language and `SourceLang` identifies the source
language. The import archive carries only the native translation header.

## Prepare and verify the archive

Retain a UTF-8 JSON object with `operation` and either `sprint` for one
sprint or a non-empty `sprints` array for bulk create. Each object contains
the normalized fields with their original presence. Add `savedSprint` for a
single existing sprint, or `savedSprints` as a list containing only the existing
sprints matched in a bulk create. Each baseline contains the five independently
read REST fields, including the exact `SprintId` and nullable `Description`, and
must be qualified by the native export. Match bulk baselines by literal name.
Keep the original request and baselines in the selected project's task artifacts.

Run the task-local helper from the repository root. Use the actual paths
selected by the project workflows and the verified FSM environment code.

```sh
python3 pillars/erp/project-execution-management/project-execution/manage-sprints/scripts/sprint_fsm.py \
  prepare --project-root PROJECT --environment ENV --template TEMPLATE_ZIP \
  --request REQUEST_JSON --archive PROPOSED_ZIP
python3 pillars/erp/project-execution-management/project-execution/manage-sprints/scripts/sprint_fsm.py \
  verify --project-root PROJECT --environment ENV --template TEMPLATE_ZIP \
  --request REQUEST_JSON --archive CORE_FINAL_ZIP --sha256 CORE_VERIFIED_SHA256
```

The helper creates or checks local ZIP bytes. The delegated workflows establish
the target, lookup evidence, template provenance, approval and submission.
The helper uses directory-relative, no-follow file access for project artifacts
and requires a host that supports it. Use regular single-link inputs and a new
archive path for preparation.
Require three expected regular members, each present once, and compare the
complete ordered list of decoded parent rows with the effective request.
Match the digest from preparation to the digest verified by Data Loader.
Task Hook checks the final archive against the verified preapproval baseline.
The post-approval check in step 4 compares live Sprint state with that retained
baseline before submission.

## FSM export

1. Delegate to `shared.setup-export.task-level-export` with the selected
   project and Fusion environment, offering **Project Execution Management**,
   functional area **Project Execution**, and task code `PJT_MANAGE_SPRINTS`.
   Verify the resolved task name is **Manage Sprints**. Use template mode by
   default. Select populated export only on an explicit current setup-data
   request, including authorized native identity preflight. The exporter owns
   authentication, authorization, task eligibility, process status, package
   retrieval and project export placement.
2. Use the exporter's result and package verification. Verify a successful
   process, readable ZIP and task metadata for this exact task against the
   [native FSM package](#native-fsm-package) contract. Confirm headers only in
   both CSV members for a template. For native identity preflight, require a
   data-mode export covering the unfiltered task scope from the current
   preflight. Read the expected members directly from the ZIP. Verify exact
   native headers and parse all rows with matching column counts. Require
   unique, nonblank parent SprintName keys and a nonblank translated name
   linked to one parent for each translation row. A completed data-mode export
   can have zero rows. Preserve the original ZIP and its metadata.

3. Return `EXPORT_COMPLETED` after verifying the requested mode, task and
   package and resolving any warnings. If polling times out or the response is
   lost, retain the known ProcessId and use the export workflow to reconcile
   it. Return the safe artifact or process log reference.

See [Oracle's FSM CSV package guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html) and [setup data update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html).

## Result and evidence

Return `sprint_task_result` with the task code, operation, status, safe target
and lookup scope, completed node path when applicable, proposed or verified
values, issues with their failure class, and next action. For an update plan,
show the saved date used for an omitted input date and the preserved
Description when applicable.
For import preflight, record the populated export process and artifact reference,
native identity result, verified template, final validation artifact, lookup
scope, selected project task context and summary of the proposed changes.
For submission and status, retain the post-approval check outcome, the Data
Loader request, business verification evidence and any confirmed Run Book
association.
For exports, record the delegated process and artifact references.

Keep project records through the declared artifact and state workflows.
Record validation, export and saved-state evidence according to the operation.
Track token usage under the manifest policy. Redact credentials, tokens and
protected payload values from diagnostic output. Use project-local artifact
references and sanitized summaries for export and lookup failures.
