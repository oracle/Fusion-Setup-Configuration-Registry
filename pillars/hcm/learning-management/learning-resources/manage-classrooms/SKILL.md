---
skill_id: "hcm.learning-management.learning-resources.manage-classrooms"
name: "Manage Classrooms Setup Task Guidance"
description: "Creates Learning classrooms through Data Loader and maintains existing classrooms through a separate approval-bound update workflow."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Resources"
functional_area_code: "ORA_LEARNING_RESOURCES"
task_code: "CUSTOM_MANAGE_CLASSROOMS"
task_name: "Manage Classrooms"
parent_skill_id: "hcm.learning-management.learning-resources"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningClassrooms"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "0.5.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "data_loader_source_format"
  - "classroom_values"
  - "classroom_maintenance_request"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "classroom_data_loader_artifact"
  - "classroom_creation_result"
  - "classroom_maintenance_result"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.global-human-resources.locations.manage-locations"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-security.hcm-data-role"
uses_core:
  - "core.project-mgmt.project-workspace-initializer"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-classrooms/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-classrooms/current/"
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
    - "26.10 or newer"
side_effects:
  - "May route an approved one-row or multi-row Excel or DAT artifact through core.data-loader for upload and initiation."
  - "May update an existing classroom through an approved PATCH-only loader artifact and separately approved scoped material operations."
required_privileges:
  - "Fusion privileges to read locations and classroom duplicate-check finders."
  - "Fusion Data Loader metadata, UCM upload, and initiation privileges for learningClassrooms."
---

# Manage Classrooms Setup Task Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

## Purpose

Creates and validates one or more Learning classrooms under `Learning Resources` through the registered `learningClassrooms` Data Loader business object with Excel or DAT input.

## Setup Task Skill Contract

- task_code: `CUSTOM_MANAGE_CLASSROOMS`
- task_name: `Manage Classrooms`
- parent_skill_id: `hcm.learning-management.learning-resources`
- pillar: `HCM`
- offering: `Learning Management`
- functional_area: `Learning Resources`
- functional_area_code: `ORA_LEARNING_RESOURCES`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `learningClassrooms`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

At the initial Set-filtering check, follow the shared
[no-access recovery workflow](../references/resource-set-filtering.md#required-no-access-workflow-for-all-three-resources).
Enabled filtering with no accessible Sets blocks creation and prompts for
privilege-checked Set assignment; if unavailable, offer separately approved
Learning filtering deactivation or an administrator handoff. Preserve intake.

For multiple existing classrooms, route to the parent
[Bulk Update workflow](../references/bulk-update-workflow.md) and its packaged
coordinator. Preserve this task's booking restrictions, foundations and
individual live approval; never pass multiple rows to the single-resource adapter.

For inactivation, use the shared
[10-per-page selection dialogue](../references/interactive-intake.md#inactivation-selection-for-all-learning-resources).
Offer List Classrooms, Search by name or number, and Cancel when the target is
missing; retain a supplied classroom number. This takes precedence over the
general list-all workbook rule below, while explicit Excel/bulk requests retain it.

For "list all classrooms" in a general update flow, follow the parent intake rule and
deliver a populated Excel update template. Users edit supported current values
in one or more rows and upload the same file; unchanged rows mean Keep. Do not
add a separate selection workbook or Yes/No step. Otherwise ask for the specific
classroom name/number and missing change, preserving supplied details and showing
current values first. Honor an explicit Excel or guided-chat choice.

Use `../scripts/bulk_update_workflow.py export-directory --resource classroom`
for requested list-all workbooks, then `initialize-upload` and
`collect-foundations` for uploaded changes. Use the parent reference's complete
arguments and private-runtime contract; no local helper script edits are needed.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Classrooms` under `Learning Resources`.

## Data Loader Creation Contract

For update/edit/maintain requests, first read
[Classroom maintenance](../references/classroom-maintenance.md) and use
`../scripts/classroom_maintenance.py`. This operation-specific extension takes
precedence over the create-only rules below and in the task resources. Keep the
creation runner unchanged. Status-only inactivation follows
[guarded inactivation](../references/resource-inactivation.md): live capability checks,
an explicit warning when dependency impact is unverified, exact approval and readback.
Verified unsupported booking, DFF-update and clear contracts
remain explicit blockers; never silently omit changes or switch to POST.

Apply the shared [current-value display contract](../references/update-current-values.md)
before update intake: show the selected classroom's current editable values and
repeat the relevant current value in each replacement question, including
supported related-material edits.

- Use `core.data-loader` for every classroom create request, including a single classroom.
- Do not ask how many classrooms the customer wants to create to select an execution path. Do not present REST versus Data Loader as a choice.
- Accept the business-friendly `.xlsx`, an existing technical `.xlsx`, `.dat`, or validated ZIP containing DAT. When a template is needed, generate the pillar-local friendly XLSX; generate DAT only when the customer explicitly requests DAT.
- One populated classroom root row and multiple populated classroom root rows follow the same validation, immutable-artifact approval, upload, and initiation workflow.
- Use REST only for the read-only reference, duplicate, and verification lookups declared in `ora-resource/ora_reference_lookups.md`. Never issue a classroom create POST.

## Setup Task Metadata

- Task name: `Manage Classrooms`
- Task code: `CUSTOM_MANAGE_CLASSROOMS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `learningClassrooms`

The catalog value `dataloader_import_mode: REST` identifies how the registered Data Loader integration is exposed. It does not authorize direct REST creation through the `learningClassrooms` business resource.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Generate the customer business-input spreadsheet

Use this workflow when the customer needs a spreadsheet to enter classroom business values.

1. Confirm from live Data Loader metadata that `learningClassrooms` is the exact registered FSCR Data Loader business object.
2. Generate the validated business-friendly XLSX through the parent pillar processor:

   ```bash
   python3 pillars/hcm/learning-management/learning-resources/scripts/learning_resource_template.py \
     generate-template --resource classroom \
     --output-dir "<project-artifact-directory>"
   ```

3. Present only `Learning_Classrooms_Input.xlsx`. It contains Title, Description, Location, Capacity, Contact, Training Supplier and only evidenced applicable Set/DFF labels.
4. Do not expose generic editable, attribute-details or key-fields workbooks. They are internal technical artifacts, not customer intake.
5. Parse the completed friendly workbook, resolve retained references, and build the registered technical loader source internally before the existing Data Loader approval workflow. Generate DAT only when explicitly requested.



## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `data_loader_source_format`
- `classroom_values`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `classroom_data_loader_artifact`
- `classroom_creation_result`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.learning-management.learning-resources` for functional-area sequencing and scope decisions.

## Oracle Resource Read Order

Read `ora-resource/ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_defaulting_rules.md`, `ora_design_enforcement.md`, and `ora_error_handling.md` before preparing a proposal. Stop if the compiled registry or execution plan reports a reachable `TBD` lookup contract; never invent an endpoint or assume one country's address rules apply to another.

Use the [shared two-profile Set contract](../references/resource-set-filtering.md) for enabled/disabled decisions and accessible Set listing.

## Functional Workflow

First enforce [Mandatory prerequisites](../references/mandatory-prerequisites.md),
including Excel-template delivery, even for complete inline input.

First read the parent [intake contract](../references/intake-and-templates.md),
[foundation assessment](../references/foundation-assessment.md), and
[capability boundaries](../references/capability-boundaries.md), including on
direct invocation. These preflights do not authorize any provider write.
Run the foundation reference's offline evidence gate before marking the proposal
ready; eligible rows still need this task's own validation and loader approval.

1. Accept natural-language row values, an Excel workbook, a DAT file, or a validated ZIP. Do not ask whether the request is single or bulk and do not ask the customer to choose REST or Data Loader.
2. Preflight the registered `learningClassrooms` Data Loader metadata and template. If no source format is evident, generate the business-friendly XLSX by default and offer DAT only when requested. Keep the technical live-metadata workbook internal.
3. Collect every required business field for each classroom: Title, Description, and one existing HCM Location. Preserve each user-provided Title except for outer whitespace; never derive or recommend it.
4. Ask for Description only when missing. Only after explicit one-time acceptance may the exact Title be used as its default, and disclose that default in the proposal.
5. Offer optional Capacity, Contact, Training Supplier and Related Materials (files or URLs) together once with a required-details-only choice. Honor prior declines and supplied values. Do not prompt for Owner or initial Status; never infer an owner from the logged-in user.
6. Discover applicable Set Code and descriptive flexfield context/segments. Ask only for missing required values or unresolved supplied values; omitted optional segments need no question. Do not require or prompt for a Data Loader identity in an ordinary create. Validate `ClassroomResourceNumber` or the complete `SourceSystemOwner` and `SourceSystemId` pair only when the user explicitly supplies that mapping for an integration or migration.
7. Delegate location discovery to `hcm.global-human-resources.locations.manage-locations` using [Classroom location handoff](../references/classroom-location-handoff.md). Show numbered name-search results and Select, Refine or Create options. Verify selection through `locationsLov`. Other reference lookups retain their existing contracts.
8. Preserve the classroom during Location search/creation. Ask for name, name fragment or code when missing, or offer a new reusable location. Name searches require selection even for one candidate; exact ID/code needs no redundant choice. Creation uses the Location skill's own approval, followed by classroom readback. Never silently convert an ad hoc address.
9. A Training Supplier can be populated by its exact resource ID or number only after verification. A name-only supplier remains blocked until its read-only lookup contract is documented; offer Skip rather than inventing a service.
10. Collect Related Materials alongside the other details using [attachment intake](../references/related-materials.md#collect-materials-during-resource-intake); confirm administrators-only or administrators-and-enrollees visibility. Preserve supplied Related Materials outside the classroom loader artifact. After successful parent creation/readback, use the separate [Related Materials maintenance workflow](../references/related-materials.md) with exact-material approval. It supports administrator-only or administrator-and-enrollee visibility; no implicit upload or parent REST creation is authorized. Report material failures separately and require explicit deferral/removal before dropping requested materials.
11. When an explicit integration or migration ClassroomResourceNumber is retained, run `findByClassroomNumber` and block on an exact existing number. For every ordinary create, run `findByKeyword` with the Title, retain exact case-insensitive same-title candidates after paging, and show them as informational because Title is not unique. Never issue an unfiltered `learningClassrooms` collection GET.
12. Accept `.xlsx` for Excel, or `.dat` or a ZIP containing the validated DAT for DAT. Route the source, task context, and business object `learningClassrooms` through `core.data-loader`; do not call UCM or initiation endpoints directly.
13. Let `core.data-loader` perform mapping, live-schema validation, immutable artifact preparation, Task Hook validation, approval, upload, and initiation. Its approval workflow is authoritative; do not add a second task-level approval prompt.
14. Validate rows independently before approval. Show valid, blocked, and excluded rows, but never silently drop an invalid classroom. A change to any row or source file invalidates the current preview.
15. For end-to-end creation, return Data Loader's authoritative initiation report unchanged, then monitor the recorded request and verify the classroom. Honor explicit submit-only or stopped monitoring. Use the [resumable workflow](../references/resumable-classroom-workflow.md) for a classroom with a newly created Location; it preserves each load's exact-artifact approval and never resubmits an uncertain job.
16. Track token usage using the manifest policy and preserve the Data Loader artifact and sanitized verification result in the project workspace.

## Data Loader Contract

- Executor: `core.data-loader`.
- Registered business object: `learningClassrooms` under Fusion Setup and Configuration Registry.
- Excel mode accepts the business-friendly `.xlsx` intake or an existing technical `.xlsx`, with one classroom per populated row. Generate the pillar-local friendly workbook when the user needs a template; map it to the technical source internally.
- DAT mode accepts an explicit `.dat` source or validated ZIP containing the DAT. Generate a DAT sample only when the user explicitly selects DAT.
- The normalized nonblank root-row count defines the number of classrooms in the load. Do not ask for a separate single-or-bulk declaration.
- Preserve Data Loader's immutable preview, Task Hook, upload, initiation, and reporting contracts.

## Data Loader Retry Discipline

- Do not fall back to direct REST creation or the browser UI when Data Loader preparation, upload, initiation, or processing fails.
- Follow `core.data-loader` failure classification, reconciliation, and retry rules. Never replay a Data Loader upload or initiation automatically.
- When a load outcome is uncertain, use supported read-only evidence and the Data Loader process report before considering another approved artifact.

## Diagnostic Redaction

- Before displaying or persisting diagnostics, redact authorization headers, access and refresh tokens, cookies, credentials, client secrets, private keys, token-cache content, tenant secrets, and strings that resemble bearer tokens or private-key material.
- Never print or persist a full base64 payload, an unredacted REST request or response containing customer-sensitive values, or classroom source rows beyond the minimum business evidence needed for reconciliation.
- Persist only sanitized environment identity, endpoint path, HTTP status, ECID or request identifier, failure classification, row-safe validation summary, approval fingerprint, and verification result.
- If redaction prevents a required value from being verified safely, stop before execution and report the blocking validation rather than weakening redaction.

Do not request or populate ClassroomResourceId, GUID, audit values, availability, or other read-only/system-generated values. Do not ask for ClassroomResourceNumber or source-system keys in an ordinary create; leave them omitted so Fusion can generate or manage identity. If the user explicitly supplies an integration or migration identity, validate either ClassroomResourceNumber or the complete source-system key pair before retaining it. Never automatically retry a failed or uncertain create. Track token usage using the manifest policy.

## Interactive template and dialogue

Use the shared [interactive intake contract](../references/interactive-intake.md)
for the polished template, guided chat, and List values selection. In guided chat, use
`functions.request_user_input_async` for pop-up intake questions when available;
plain text or the HTML dialogue tab is not an equivalent pop-up experience. Preserve supplied
answers and optional-field decisions across modes and login. Load this contract
when the user asks to create resources or requests template/dialogue intake.
The editor hands business inputs to the existing prerequisite, Excel and Data
Loader workflow; it does not execute or authorize creation.
