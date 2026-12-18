---
skill_id: "hcm.learning-management.learning-resources.manage-training-suppliers"
name: "Manage Training Suppliers Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Training Suppliers under the Learning Resources functional area."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Resources"
functional_area_code: "ORA_LEARNING_RESOURCES"
task_code: "CUSTOM_MANAGE_TRAINING_SUPPLIERS"
task_name: "Manage Training Suppliers"
parent_skill_id: "hcm.learning-management.learning-resources"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningTrainingSuppliers"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM learning management pillar team"
version: "0.3.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "data_loader_source_format"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-training-suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-resources/manage-training-suppliers/current/"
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
required_privileges:
  - "Fusion privileges to read training suppliers and supporting reference LOVs."
  - "Fusion Data Loader metadata, UCM upload, and initiation privileges for learningTrainingSuppliers."
---

# Manage Training Suppliers Setup Task Guidance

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

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Training Suppliers` under `Learning Resources`.

## Setup Task Skill Contract

- task_code: `CUSTOM_MANAGE_TRAINING_SUPPLIERS`
- task_name: `Manage Training Suppliers`
- parent_skill_id: `hcm.learning-management.learning-resources`
- pillar: `HCM`
- offering: `Learning Management`
- functional_area: `Learning Resources`
- functional_area_code: `ORA_LEARNING_RESOURCES`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `learningTrainingSuppliers`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

At the initial Set-filtering check, follow the shared
[no-access recovery workflow](../references/resource-set-filtering.md#required-no-access-workflow-for-all-three-resources).
Enabled filtering with no accessible Sets blocks creation and prompts for
privilege-checked Set assignment; if unavailable, offer separately approved
Learning filtering deactivation or an administrator handoff. Preserve intake.

For creation, use the packaged [supplier creation coordinator](../references/supplier-creation.md)
and `../scripts/supplier_creation.py`. It owns private request/evidence storage,
fresh prerequisites, template delivery, explicit contact selection, duplicate
decisions, source preparation, the live Core approval session, monitoring and
readback. Do not write run-specific preparation or session-wrapper scripts.
Read [internal routing](../references/internal-environment-routing.md) before
network operations; direct routing applies only to authorized destinations in
the reviewed internal-domain policy, never to every URL or every Fusion tenant.

For multiple existing training suppliers, route to the parent
[Bulk Update workflow](../references/bulk-update-workflow.md) and its packaged
coordinator. Preserve this task's update-template receipt and individual live
approval; its original workbook/parser and maintenance adapter remain single-row.

For supplier listing or selection, use the
[Training Supplier dialogue](../references/interactive-intake.md#training-supplier-listing-and-selection).
Offer List Training Suppliers, Search by name or number, and Cancel when a target
is missing. Listing shows 10 suppliers per page as selectable dialogue options,
with Next only when more remain. Preserve the requested operation through paging
and accept an exact supplier number directly; do not ask again for a supplied
target. A listing request defaults to this dialogue. Use the populated Excel
workflow only for an explicit Excel/export request or bulk editing; unchanged
rows mean Keep. Show current values before asking for replacements.

Use `../scripts/bulk_update_workflow.py export-directory --resource supplier`
for requested list-all workbooks, then `initialize-upload` and
`collect-foundations` for uploaded changes. Deliver each generated supplier
template and record its actual presentation with `record-template-delivery`.
Use the parent reference's complete arguments and private-runtime contract;
no local helper script edits are needed.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Training Suppliers` under `Learning Resources`.

For an explicit update/edit request, first use the
[supplier maintenance extension](../references/supplier-maintenance.md) and
`../scripts/supplier_maintenance.py`. This extension adds name, description and
contact maintenance to the creation-only requirements v7. One existing supplier is allowed
per approved PATCH load. Omission preserves existing data; optional-field clearing
is gated on verified loader encoding. Never apply creation defaults or offer to
create a missing update target. Status transitions use
[guarded inactivation](../references/resource-inactivation.md) and live status
validation. Set, identity, DFF, materials and deletion are not editable through
this extension. The remaining creation sections apply
only to create requests; their behavior is unchanged.

Unknown supplier dependency impact is allowed only through the explicit warning
defined in the guarded inactivation reference, bound to the exact live preview.
Do not require a fabricated provider or ask for a second generic approval.
Let Fusion validate the approved status update; preserve verified unsupported
conditions as blockers and report readback uncertainty rather than claiming
all associations or bookings were verified. Security and loader gates remain.

Before asking what should change, enforce the shared
[current-value display contract](../references/update-current-values.md): read
the selected supplier's current name, description, contact and status, then show the
relevant current value in each replacement prompt. Do not defer this display to
the approval proposal.

## Setup Task Metadata

- Task name: `Manage Training Suppliers`
- Task code: `CUSTOM_MANAGE_TRAINING_SUPPLIERS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `learningTrainingSuppliers`

The catalog value `dataloader_import_mode: REST` identifies how the registered Data Loader integration is exposed. It does not authorize direct REST creation through the `learningTrainingSuppliers` business resource.

## Execution Channel Requirements

- Use `core.data-loader` with the registered business object `learningTrainingSuppliers` for every training-supplier create request, including one row.
- Do not ask how many suppliers the customer wants to create to select an execution path. Do not present REST upload versus Data Loader as a choice.
- Accept the business-friendly `.xlsx`, an existing technical `.xlsx`, `.dat`, or validated ZIP containing DAT. When a template is needed, generate the pillar-local friendly XLSX; generate DAT only when the customer explicitly requests DAT.
- Do not create any training supplier through the Fusion browser UI.
- Use read-only `GET /hcmRestApi/resources/latest/learningTrainingSuppliers` requests for the pre-create duplicate check and the post-create verification. Do not use the browser UI for either check.
- Page the REST collection to completion. A partial first page is not evidence that no duplicate exists.
- Treat HTTP 401, 403, transport failure, incomplete paging, or an unreadable response as a blocked or unknown verification result, never as zero matches.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Generate the customer business-input spreadsheet

Use this workflow when the customer needs a spreadsheet to enter training-supplier business values.

1. Confirm that `learningTrainingSuppliers` is the exact registered Data Loader business object.
2. Generate the validated business-friendly XLSX through the parent pillar processor:

   ```bash
   python3 pillars/hcm/learning-management/learning-resources/scripts/learning_resource_template.py \
     generate-template --resource supplier \
     --output-dir "<project-artifact-directory>"
   ```

3. Present only `Learning_Training_Suppliers_Input.xlsx`. It contains Supplier Name, Description, Contact and only evidenced applicable Set/DFF labels.
4. Do not expose generic editable, attribute-details or key-fields workbooks. They are internal technical artifacts, not customer intake.
5. Parse the completed friendly workbook, resolve retained references, and build the registered technical loader source internally before the existing Data Loader approval workflow.



## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `data_loader_source_format`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.learning-management.learning-resources` for functional-area sequencing and scope decisions.

## Oracle Resource Read Order

Read `ora-resource/ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_design_enforcement.md`, and `ora_error_handling.md` before preparing a proposal. Stop if the compiled registry or execution plan reports a reachable `TBD` lookup contract; never invent an endpoint.

Use the [shared two-profile Set contract](../references/resource-set-filtering.md) for enabled/disabled decisions and accessible Set listing.

## Functional Workflow

First enforce [Mandatory prerequisites](../references/mandatory-prerequisites.md),
including Excel-template delivery, even for complete inline input.

First read the parent [intake contract](../references/intake-and-templates.md),
[foundation assessment](../references/foundation-assessment.md), and
[capability boundaries](../references/capability-boundaries.md), including on
direct invocation. These preflights do not authorize any provider write.

1. Extract one row per requested supplier and preserve each user-provided name except for leading or trailing whitespace.
2. Block the initial proposal when a row has no identifiable user-provided name. Never derive, default, translate, or recommend the supplier name.
3. Offer Description, Contact and Related Materials (files or URLs, administrators only) together once before the proposal, with an option to continue with just the name, using [the shared optional-field offer](../references/intake-and-templates.md#one-time-optional-field-offer). Preserve supplied values and prior declines. Draft a description only from supplied business context, label it skill-generated, and keep it editable; otherwise leave it blank.
4. Resolve a supplied contact by full name, person number, person ID, or email. Require user selection for multiple matches and allow correction or removal when the optional contact is invalid.
5. Read existing suppliers through the documented `learningTrainingSuppliers` REST `GET` contract before proposing creation. Match the normalized requested name exactly after complete paging. A same-name match is not proof of duplicate intent; show identifiers and statuses and require the user to choose whether to use an existing record or create another.
6. Discover Set and configured flexfields as **Conditional**. Use tenant metadata to show accessible choices and requiredness. Include supported optional segments in the shared one-time offer; otherwise ask only for missing required values or unresolved supplied values. State `Not applicable` only with evidence. Never default the Set; disclose that it is immutable after creation.
7. Offer optional Related Materials once alongside the other information using [attachment intake](../references/related-materials.md#collect-materials-during-resource-intake). Honor a prior decline. Preserve supplied administrator-only URLs/files outside the supplier loader artifact. After successful parent creation/readback, use the separate [Related Materials maintenance workflow](../references/related-materials.md), requiring exact-material approval and live child validation. Report material failures separately; never silently discard input or claim unverified material was loaded.
8. Prepare or accept inline rows, the business-friendly Excel intake, a technical Excel source, or DAT source. Present a versioned proposal showing the exact name, description source, resolved contact, Set and flexfields, warnings, proposed action, and internal Data Loader artifact mapping. Do not ask the user to choose an execution route.
9. Route the validated task context and source through `core.data-loader` with business object `learningTrainingSuppliers`. Use its authoritative immutable-artifact approval workflow; do not request a second task-level approval.
10. After Data Loader processing completes, read back each attempted creation through the documented `learningTrainingSuppliers` REST `GET` contract. Prefer the loader result's resource ID or resource number; require the returned name to agree with the approved value. Report supplier name, number or identifier, status, and any optional child-data failure.

Never ask for system-generated status, supplier number, supplier ID, audit fields, or creation metadata unless the Data Loader contract explicitly requires a user-supplied resource number. Never use direct REST POST or a browser UI as a creation fallback. Never automatically retry a failed or uncertain create. Track token usage using the manifest policy.

## Customer Prompt Contract

For DFF applicability, follow the supplier-specific decision in
`../references/foundation-assessment.md`. With verified metadata, no applicable
required custom fields and no supplied DFF values, omit DFF data and skip DFF
deployment checks. A shared DFF child does not establish supplier applicability.

Apply the shared one-time optional-field offer; otherwise ask only for missing required values and unresolved supplied references. Preserve these labels:

| Category | Field | Prompt behavior |
|---|---|---|
| Required | Name | Require a user-provided value; never suggest or generate it |
| Recommended (optional) | Description | Leave blank when omitted; a skill-generated draft must use only supplied context and remain editable |
| Recommended (optional) | Contact | Leave blank when omitted; resolve retained values uniquely |
| Conditional | Set | Show and ask only when set filtering is enabled; required then, immutable after creation |
| Conditional | Context Segment and configured flexfields | Discover applicable segments; ask only for missing required or unresolved supplied values |
| Optional | Related materials | Offer files or URLs once with other optional details; retain administrator-only materials for separate preview and approval after parent readback |
| Conditional | Data Loader source format | Infer from a supplied file; otherwise use the business-friendly XLSX and offer DAT only when requested |

Tell the customer that Status, Supplier Number, Supplier ID, and audit fields are system-populated and will be reported after creation; do not request values for them.

## Interactive template and dialogue

Use the shared [interactive intake contract](../references/interactive-intake.md)
for the polished template, guided chat, and List values selection. In guided chat, use
`functions.request_user_input_async` for pop-up intake questions when available;
plain text or the HTML dialogue tab is not an equivalent pop-up experience. Preserve supplied
answers and optional-field decisions across modes and login. Load this contract
when the user asks to create resources or requests template/dialogue intake.
The editor hands business inputs to the existing prerequisite, Excel and Data
Loader workflow; it does not execute or authorize creation.
