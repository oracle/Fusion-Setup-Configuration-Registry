---
skill_id: "erp.project-financial-management.project-foundation.manage-project-note-type"
name: "Manage Project Note Type Setup Task Guidance"
description: "Reviews project note type codes and prepares native FSM packages for customer code creation and guarded updates."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_PROJECT_NOTE_TYPE"
task_name: "Manage Project Note Type"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_environment"
  - "operation_and_lookup_codes"
  - "customer_ownership_evidence_for_updates"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "task_rule_result"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-note-type/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-note-type/current/"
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
  - "Prepares local validation findings and candidate FSM packages."
  - "Delegates authorized task exports and eligible writes to their owning workflows."
required_privileges:
  - "Task-level export access in the selected target."
  - "Read access to the exact secured Notes lookup and its complete code collection when using a header-only export."
  - "Data Loader FSM privileges and an active Run Book for an approved import."
---

# Manage Project Note Type Setup Task Guidance

## Purpose

Review the standard lookup `ZMM_NOTE_TYPE` and maintain eligible customer-defined codes under the existing Extension-level Notes parent. Create codes with optional child Description, Enabled, Display Sequence, Tag and effective dates. Guarded updates accept these fields and Meaning. See [local preparation](#local-preparation) for field restrictions and how to clear values. Object-specific availability belongs to Manage Project Note Type Mapping after saved-state verification.

## Workflow

1. Confirm the operation, target environment and exact Project Financial Management assignment. Read the [task rules](ora-resource/ora_rule_registry.json) and apply the [input contract](ora-resource/ora_input_validation.md). Collect all actionable findings and mark dependent checks not assessed when evidence is unavailable.
2. Use the populated-data workflow of `shared.setup-export.task-level-export` for the exact Projects task. Keep exports under the current project's exports directory. If the completed export has both expected CSV headers and zero data rows, use it as schema for a create or its readback through [the header-only export workflow](#header-only-exports). The [reference contract](ora-resource/ora_reference_lookups.md) defines the baseline, scope and ownership checks.
3. Run the [preparation CLI](#local-preparation) against the current export. Handle matching or conflicting codes as described in [existing codes on create](#existing-codes-on-create).
4. For an eligible load, confirm the active Run Book and exact task in the selected environment through `core.runbook`. Delegate the native task ZIP and original request evidence to `core.data-loader` in FSM mode with that task, environment and Run Book context. Data Loader owns final artifact validation, Task Hook, preview, approval and submission. Check current business state before approval through the selected baseline workflow and invalidate a stale preview. Before requesting approval, explain that Data Loader's compatibility retry can submit the same approved ZIP without the Run Book fields, so an accepted initiation can leave Run Book task association unverified. Use Data Loader's exact artifact and context checks at approved submission.
5. When status or verification is requested, reconcile the original request through Data Loader status and diagnostics. After terminal processing, acquire new saved-state evidence using the selected baseline workflow and compare the expected rows, unchanged parent and unrelated rows. Report the request ID, terminal outcome, saved values, preservation status and any corrective action. When Run Book association is requested, use the owning Run Book task-detail workflow. Mark association verified only when its evidence links the same request to the exact task. A matching data set name or status alone leaves association unverified. For an uncertain submission, reconcile the original request before considering another load.

If a project was planned before this skill became available, use the Project
Workspace Initializer's planning-artifact refresh to resolve the task to this
skill. Verify that the existing Run Book binding is active for this environment
and that Task Hook resolves this exact skill and the ready rule registry before
requesting load approval.

## Native FSM package

Use the completed setup-data export from Task-Level Export for Manage Project
Note Type in Project Financial Management. Bind it to the selected target and
Projects assignment. A populated export is the source for normal preparation.
For a header-only data export, resolve saved state independently as described
below. A template-only request, an incomplete export and an export from another
task cannot establish saved state.

### Local preparation

In the project workspace, create a request JSON with `environment` and
`operation` (review, create or update). Use the selected pod's native environment
code for `environment`. Resolve it from the selected target through the owning
workflow before writing the request if the target was supplied as a URL or alias.
Supply `LookupType` only for an explicit
scope choice, which must be `ZMM_NOTE_TYPE`. For targeted operations supply
`records`, an array of objects with the exact `LookupCode` and supplied
supported child fields `Meaning`, `Description`, `EnabledFlag`, `StartDateActive`,
`EndDateActive`, `DisplaySequence` and `Tag`. An update can include
`expected_current` for asserted saved business values. A whole-lookup review
omits `records`.

The native ZIP uses YYYY/MM/DD for dates. Follow the
[input contract](ora-resource/ora_input_validation.md) for date and child
Description clears, Tag, Display Sequence and unsupported fields. Carry
omitted update fields forward unchanged. Preserve the parent Description.

The trusted invoking workflow provides an evidence JSON with `environment`,
`offering_code` (PJF_PROJ_MNG), `functional_area_code`
(ORA_PJF_PROJECT_FOUNDATION_FA), `task_code` (PJF_MANAGE_PROJECT_NOTE_TYPE),
`export_sha256`, and `complete` set to true only after verifying complete
saved-state visibility through the selected workflow. Use the populated export to verify the
parent, code absence and Meaning uniqueness for a new code, including when
the export contains only delivered codes. For updates, include
`customer_ownership` with corroborating references for the exact saved codes.
Resolve these from verified target records or creation evidence and compare
with the delivered baseline. An audit username alone is insufficient. Bind
ownership references to this target and export. Use the same ownership
criteria when assessing eligibility to update a code found on create.

Use the active project workspace as the project root. Store the request and
evidence under its artifacts directory and the baseline under exports. Use a
new artifacts path for the optional candidate. Run the task-local CLI from the
repository root. Use regular directories and single-link files. On macOS and
Linux the CLI uses POSIX directory-relative file access. On native Windows use
a project on a local fixed drive with access controls and ordinary directories
owned by the Windows user running Python. Keep write access limited to that
user, Administrators, and SYSTEM. Reparse points, including junctions and
symbolic links, are rejected. For the examples below, use your installed
Python 3 interpreter and put the arguments on one line in PowerShell.

```sh
python3 pillars/erp/project-financial-management/project-foundation/manage-project-note-type/scripts/prepare_note_types.py \
  --project-root <active-project-path> \
  --request artifacts/request.json --evidence artifacts/evidence.json \
  --baseline exports/export.zip --output artifacts/new-candidate.zip
```

Review and already-matching requests produce no ZIP. Before an eligible load,
show the selected rows, business changes, target, preservation expectations
and archive checksum.

### Header-only exports

For a create, use the completed same-pod data export as schema when both expected
CSV files have only headers. Delegate a read of the exact secured, Extension-level
`ZMM_NOTE_TYPE` parent and all pages of its unfiltered code collection to
`core.fusion-api.apps-common.lookups`. Follow the exact returned child link and
use the configured origin and profile for the selected environment. Retain the
parent response and ordered pages through `hasMore=false`, including inactive
and future codes. An authenticated page with zero items can establish an empty
collection. A denied or incomplete read leaves absence and uniqueness unassessed.

In the evidence file include `lookup_snapshot` with the native `environment`,
the export's `release`, the configured HTTPS `origin`, and `capture_ref` for
the recorded acquisition in this project's authorized profile. Put the raw
parent collection under `parent` and raw code collection pages under `pages`.
Use REST Framework Version 9 for this read contract. Bind `export_sha256` to
the unchanged schema ZIP. The CLI verifies the snapshot's parent and page links,
then uses the saved parent values and the existing code and Meaning checks to
prepare the candidate. The secured Standard Lookup profile has blank BOSS
extension cells. A missing parent, missing required field, unverified scope, or
nonblank BOSS field blocks this route. This route supports create and readback.
Updates use the populated export and corroborated ownership.

### Existing codes on create

For each entry in `existing_create_records`, identify the code and present
`saved_values` with human-readable field labels. Include blank values and show
Enabled as Yes or No. An `ALREADY_MATCHES` entry means the supplied fields match
and the existing code is ready to use. Matching rows require no import approval.

For `CREATE_CONFLICT`, present `differences` as saved versus requested and relay
the supplied `confirmation_question` when present. Stop the create batch at
this decision. For protected codes or unverified customer ownership, show the
ownership blocker.

An affirmative answer selects a separate update request. Refresh the export,
recheck ownership and current values, and carry the reviewed saved values into
`expected_current` for the intended update. Use the immutable preview and
approval workflow before import. For matching and conflicting creates, use
saved values from the verified populated export or, for a header-only export,
the verified Apps Common lookup snapshot.

### Members and verification

| Member | Contract |
|---|---|
| FND_APP_STANDARD_LOOKUP.csv | For a populated export, copy the native header and parent bytes unchanged. For a header-only export, carry the one independently verified parent in the same native field order. |
| ORA_FND_APP_STANDARD_LOOKUP_CODE.csv | Use the exact UTF-8 header and CSV quoting. Include only the affected child rows, with the fixed parent key. For an update, copy the saved row and apply only approved deltas. |
| ASM_SETUP_CSV_METADATA.xml | Each scope row must contain exactly one nonblank attribute ID and value. Identical complete scope rows may repeat. All lookupType rows must specify ZMM_NOTE_TYPE, and all mode rows must specify edit. Copy the validated metadata bytes and preserve native member order. |

### Task Hook handoff

After Data Loader prepares its immutable final ZIP and Task Hook resolves the
task plan, run the task-local CLI for the `PJF.PNT.DESIGN` decision. Use the
original request, preparation export and evidence to reconstruct the expected
ZIP. With a populated baseline, supply a separately acquired populated export
and target-bound evidence. Verify ownership again for updates. With a
header-only baseline, use the original schema ZIP for both baseline arguments
and supply a separately acquired Apps Common snapshot with the same origin,
target and release and a different acquisition reference. In either case verify
that the parent and saved rows still match before checking the final ZIP bytes.

```sh
python3 pillars/erp/project-financial-management/project-foundation/manage-project-note-type/scripts/prepare_note_types.py \
  --project-root <active-project-path> \
  --request artifacts/request.json --evidence artifacts/evidence.json \
  --baseline exports/export.zip --final-archive artifacts/final-candidate.zip \
  --current-baseline exports/current-export.zip --current-evidence artifacts/current-evidence.json
```

Only `HANDOFF_READY` makes this decision eligible. Use its `archive_sha256` as
Task Hook's `finalData.archiveSha256` after the remaining applicable rules pass.
Any other result stops before preview. Return the recorded rule failure and
reason. A change in relevant saved state, scope, target, Run Book or candidate
invalidates the preview. Apply
Data Loader's retained-artifact checks at approved submission.

After terminal processing, request a fresh populated export for the native
baseline route. For the header-only route, obtain an independent fresh Apps
Common snapshot and run the local CLI with `operation: review`, the schema ZIP
and its new target-bound lookup evidence. Compare the
verified parent row, every unrequested child row, and every requested child's
identity and business fields. Verify clears as blank cells, sequence numerically
including zero, and Tag against the expected value. Allow system-populated audit
values on new rows. For updates, preserve creation identity and omitted
business fields. Last-update audit values can change on a
successful write. Check changed and unchanged rows after an error or uncertain
response, and report discrepancies by code.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_PROJECT_NOTE_TYPE`
- task_name: `Manage Project Note Type`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Note Type` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Project Note Type`
- Task code: `PJF_MANAGE_PROJECT_NOTE_TYPE`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Project Note Type`
- Setup task code: `PJF_MANAGE_PROJECT_NOTE_TYPE`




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

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
