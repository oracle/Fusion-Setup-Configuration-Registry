---
skill_id: "erp.project-financial-management.project-control.manage-spread-curves"
name: "Manage Spread Curves"
description: "Prepare and validate single-curve or bulk native FSM setup for Manage Spread Curves in Project Control, then route approved packages through core Data Loader; stop on unresolved task-rule readiness."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Control"
functional_area_code: "PJF_PJO_DEPLOYED"
task_code: "PJO_MANAGE_SPREAD_CURVES"
task_name: "Manage Spread Curves"
parent_skill_id: "erp.project-financial-management.project-control"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation_and_change_mask"
  - "explicit_parent_description_language_when_updating_text"
  - "complete_fresh_target_task_export"
  - "core_prepared_immutable_archive_and_sha256"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "native_fsm_package_and_preservation_preview"
  - "task_rule_readiness_and_diagnostics"
  - "independent_readback_comparison"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.data-loader.task-hook"
  - "core.fusion-api.rest-api-client"
uses_core:
  - "core.runbook"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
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
  -
    artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-spread-curves/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-spread-curves/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  -
    artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  -
    artifact_type: "token_usage_record"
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
  - "Persists task plans, validation evidence, redacted diagnostics and token usage in the selected project workspace."
  - "Creates exact-task native export processes only through the approved shared export workflow."
  - "Submits configuration imports only through core.data-loader after its immutable preview and current approval; may produce partial persistence."
required_privileges:
  - "Fusion privileges to read standard lookup PJF_DISPLAY_FACTOR and, when translations or parent Description mapping are requested, installed-language metadata."
  - "Fusion privileges to export and import setup task PJO_MANAGE_SPREAD_CURVES."
  - "Access to the selected target and the Data Loader metadata, upload, initiation and status capabilities required by the owning workflow."
---

# Manage Spread Curves

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Native package evidence boundary

Select an initialized `project/<id>` in this checkout explicitly with
`--project-root`. Template, baseline and independent after-export inputs belong
under that project's `exports/`; proposed archives, requests, reference/context
JSON and preparation reports belong under its `artifacts/`. All supplied roles
are checked before any domain evidence is read. Preparation, archive validation
and readback use held non-following project descriptors and bounded snapshots.
Outputs are new exclusive ZIPs under `artifacts/`, with mode 0600. An existing
file, traversal, foreign project, link, changed state or replaced selected
project blocks processing. Dry-run uses the same evidence boundary without writes.

The owning functional area's `scripts/planning_package_evidence.py` consolidates
native-producer evidence/persistence. It calls the unchanged public Core
`validate_artifact_path` preflight; Core's artifact-registry-manager contract
assigns persistence and write diagnostics to the producer. This helper does not
implement a registry, loader, Fusion transport or general artifact service.

## Purpose

Prepare one or more custom spread curves in one native FSM CSV import ZIP. One explicit create or update operation applies to the entire package; mixed-operation batches are held. Keep unique exact parent Names, correctly linked translations and uniform sparse column masks on updates. Validate every curve and all cross-parent relationships before generating a package or requesting preview. See [bulk import](references/bulk-import.md) for examples and diagnostics.

Create requires explicit Name, StartDate, Amount Scale and ten nonnegative whole-number weights with positive total. Description and EndDate are optional. Update requires one unchanged exact custom Name and a complete current baseline. A business request to change parent Description requires explicit parentDescriptionLanguage: one exact installed Fusion language code. Preparation maps that text to the same parent's existing translation in that language and removes Description from the native parent CSV. Native changed parent Description imports remain held because their effective language is unbound. See [the request contract](scripts/README.md#request). Ordinary date maintenance is supported; retirement, rename, deletion, optional clearing, new translation relationships, assignments and downstream recalculation are held. These helpers do not support seeded updates; product UI permissions for seeded curves are separate.

For distribution concepts and resource assignments, see [Oracle's Spread Curves guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/spread-curves.html).

## Workflow phases

Each import requires the current target's native template, complete baseline, applicable lookups, Task Hook checks and core approval.

Follow these phases in order. Prepare first; after Core preflight, Task Hook evaluates the exact final immutable ZIP and its verified digest before preview. Rule evaluation requires no persistent Python process.

| Phase | Action | If Not Yet Available |
|---|---|---|
| 1. Collect and select | Resolve project, target, task context and supported operation. Collect the requested curve identity, dates, scale and weights, or update delta | Ask for missing business choices or propose concrete values for confirmation; do not silently invent weights or lookup codes. Use the parent workflow for missing project/Run Book context |
| 2. Acquire evidence | Use shared.setup-export.task-level-export for the current task template and complete populated baseline; perform applicable declared scale/language reads | Present exact export requests and obtain their owning approvals, then acquire the exports. A missing local file is a next action, not a missing adapter |
| 3. Prepare locally | Prepare the native package and run local archive/reference consistency checks | Correct input or acquire the declared evidence; preparation requires no Core event |
| 4. Preflight and evaluate | Verify Core retained preflight, then invoke Task Hook data-load with the selected task and sequence; evaluate the returned graph against the exact final ZIP/SHA256 | Stop on failed preflight, wrong task/target or missing evidence; never invent Core outputs or substitute an importer |
| 5. Preview and approve | Pass evaluated ordered ruleResults and finalData.archiveSha256 to build-data-load-preview and follow owning approval/archive verification | Unresolved runtime findings block preview; missing execution approval waits for the owning approval interaction |

The prohibition on bypassing a failed or unsupported route does not prohibit acquiring exports or starting Data Loader through these declared steps. Never ask the user to supply Core internal runtime objects. Preparation findings do not stand in for runtime Task Hook results.

Run approved export commands with unbuffered output (`python3 -u`) and retain their process handles through completion. Missing terminal output is not proof of a failed export. Before reporting an indeterminate outcome, inspect the selected project's exports and exporter token-usage records; validate any matching ZIP's integrity, task, target, template/data mode and schema, and reconcile it with the approved request. Reuse the verified artifact, or use the owning status/result helper for a known process ID. Do not infer freshness from a filename or file modification time, treat an empty process listing as proof no POST occurred, create another export for a missing receipt, or retry an uncertain POST automatically. If evidence is still absent, retain the command, exit status, redacted stdout/stderr and known IDs before asking for an exact retry approval.

## Prepare the package

Use the selected project and routed shared task-export workflow to obtain the current exact-task template and complete unfiltered populated baseline. Verify target, task, completion, data-export mode and freshness for every baseline, including an empty export. The helper checks native metadata and package shape; ASM alone cannot establish acquisition mode or completeness. Retain exports under `project/{project_id}/exports/`.

Resolve the exact Amount Scale through the declared standard lookup reader for create or a scale change. Resolve installed B/I language codes when translation rows are supplied or parentDescriptionLanguage is requested; the normalized target translation must already exist in the complete baseline. The host obtains these read-only responses through core.fusion-api.rest-api-client and supplies their complete response pages as reference evidence; scripts make no network calls. Use [reference contracts](ora-resource/ora_reference_lookups.md) for the exact readers and match rules.

Run from this skill's directory, using absolute input and selected project artifact paths:

```sh
python3 scripts/prepare_import.py --project-root <selected-project-root> --template <selected-project-root>/exports/current-template.zip --baseline <selected-project-root>/exports/current-data.zip --request <selected-project-root>/artifacts/request.json --environment https://selected-fusion-origin --output <selected-project-root>/artifacts/proposed.zip --dry-run
```

Remove `--dry-run` to create the archive after local checks pass. Output is exclusive: an existing artifact is never overwritten. Supply the selected existing --project-root; its state identity is checked and the resolved destination must remain inside its artifacts directory. Traversal, cross-project paths and symlinks are refused before input processing. Metadata bytes and current native header order are retained; explicit ISO input dates are normalized to native `YYYY/MM/DD` before capture. Preparation and validation use the same nonmutating original-request date canonicalization. When original rows are supplied, create compares every parent/translation value and exact identity, allowing only empty optional new-entity cells; update compares the canonical delta plus preserved baseline. The report says checked only after a successful comparison. Updates emit the canonical requested columns and existing translation rows, preserving omitted state. For a parent Description change, retain the original business request, record its explicit parentDescriptionLanguage mapping, and validate the prepared translation delta against that same mapping during archive checks, Task Hook evaluation and readback. Normalization happens before capture; runtime validation never edits captured data. Differing translation column masks need separate packages to avoid implicit blank writes. A simultaneous Description for the same parent/language must match; distinct text for other languages is permitted. See [script inputs](scripts/README.md) for request and evidence formats.

For an offline archive check:

```sh
python3 scripts/validate_import.py --project-root <selected-project-root> --archive <selected-project-root>/artifacts/proposed.zip --baseline <selected-project-root>/exports/current-data.zip --operation update --environment https://selected-fusion-origin --context <selected-project-root>/artifacts/context.json
```

`locally_valid` means the package, effective baseline state and supplied evidence are consistent. It does not certify current target access, deployed compatibility, Fusion acceptance or business success. Without the original requested delta, the report explicitly defers full intent/preservation comparison.

## Validate and hand off

Use [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaults](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md) and [error handling](ora-resource/ora_error_handling.md) as the rule authority. The compiled [registry](ora-resource/ora_rule_registry.json) and core planner own graph order; recompile changed rules rather than editing generated JSON.

Use the owning [Core Data Loader workflow](../../../../../core/data-loader/SKILL.md) for retained preflight and immutable archive preparation. Invoke public Task Hook data-load with this exact task and selected sequence. Read its executionGuide and evaluate every applicable node against the final ZIP and qualified evidence. Use scripts/validate_import.py --archive with the original request, independent baseline and reference context before preview. The validator returns findings and changes: []; it does not create approval or mark unevaluated rules passed.

From the repository root, obtain the public task plan after Core preflight:

```sh
python3 core/data-loader/task-hook/scripts/task_hook.py data-load --task-context /absolute/project/PROJECT/artifacts/shared/runbook/current/task-context.json --task-name "Manage Spread Curves" --sequence SELECTED_SEQUENCE
```

Pass environment-profile/run-configuration options only as documented by Core. Supply actual evaluated ordered ruleResults and finalData.archiveSha256 to build-data-load-preview. Display the owning Markdown verbatim. After explicit owning approval, use approve-data-load-preview then verify-approved-data-load-archive on the same final ZIP. Pass the returned taskValidationEnvelope unchanged to retained-preflight approved upload. Changed bytes, task, target or operation require fresh preflight/evaluation and approval. Never construct Core outputs or invoke private Core functions. scripts/run_load_session.py --dry-run is a local intent check only; it does not establish Run Book, target or privileges.

Return accepted initiation immediately without automatic polling, retaining identifiers and partial failures. A later status request uses core's documented status/error workflow and does not trigger another export. For explicitly requested business verification, inspect terminal import status and row errors first, then obtain a separate fresh approved complete populated task export. Compare every requested curve and all retained parents/translations using [the readback helper](scripts/README.md#independent-readback). A completed process or a local comparison alone does not prove business success; after-export acquisition and authenticity remain owning-workflow checks. Never replay uncertain upload/import operations automatically.

Persist durable artifacts, redacted diagnostics and token usage in the selected project's declared paths. Follow [error handling](ora-resource/ora_error_handling.md) for classifications, reconciliation and recovery.

## Preflight and redaction

Require the public plan to bind PJO_MANAGE_SPREAD_CURVES and the selected task/sequence. Evaluate the exact Core-prepared ZIP and verified SHA256; the independent baseline cannot replace proposed input. Stop on missing or wrong task/target/hash binding. Keep diagnostics redacted and follow Core approval/recovery contracts.
