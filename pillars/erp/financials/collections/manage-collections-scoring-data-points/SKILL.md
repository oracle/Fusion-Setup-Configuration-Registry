---
skill_id: "erp.financials.collections.manage-collections-scoring-data-points"
name: "Manage Collections Scoring Data Points Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Scoring Data Points under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS"
task_name: "Manage Collections Scoring Data Points"
parent_skill_id: "erp.financials.collections"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "1.1.0"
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
  - "erp.financials.collections"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring-data-points/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-scoring-data-points/current/"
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
    - "26D (static source evidence; live qualification pending)"
side_effects:
  - "Creates new offline candidate and evidence files through its task-local adapter; no Fusion call."
required_privileges: []
---

# Manage Collections Scoring Data Points Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Scoring Data Points` under `Collections`.

The supported business mutation is **ActiveFlag update on an existing scoring data point selected by exact ScoreCompName**. Read/inspect is available. No create, insert, clone, upsert, delete, rename, new translation, other-field mutation or SQL/function/expression authoring is supported by this deliverable. Exported columns are not additional writable inputs.

## Source-Backed Task Behavior

- Only ActiveFlag may change on an existing primary record; ScoreCompName is its immutable selector. Sources SDP-SCOPE and SDP-DESIGN establish the deliverable scope.
- Enabled/disabled maps to explicit Y/N in SDP-UI. This is the task input domain; generic import enum enforcement is unqualified.
- SDP-TRANSPORT and SDP-CODE establish primary/translation topology. Preserve all other business values and every translation; no new definitions or child rows are authored.
- Resolve the exact existing target locally from a fresh, successful, process-bound same-task export using the reference resource. Import/preservation and consumer qualification remain independent gates; source evidence and offline checks do not qualify them.

## Update-only workflow

1. Read the task resources in this order: [input validation](ora-resource/ora_input_validation.md), [reference resolution](ora-resource/ora_reference_lookups.md), [dependencies](ora-resource/ora_dependency_readiness.md), [defaults and preservation](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), then [errors and execution gate](ora-resource/ora_error_handling.md).
2. Collect operation=update, exact existing ScoreCompName and explicit ActiveFlag. Enabled maps to Y and disabled to N in reviewed UI metadata. Omitted or blank state requires clarification; do not infer a default or clear.
3. Resolve exactly one existing target from fresh authorized same-task evidence. Preserve every other primary value, all translations and unrelated records. Missing or ambiguous identity stops the request; never insert a missing target.
4. Validate exact authoritative ZIP members, metadata, ordered headers and each row's field count including trailing blanks. Reject other-field edits before candidate construction. A no-op stops without submission. Bulk remains blocked until selected-route support is qualified.
5. Compile the resource registry and obtain the task execution plan. SDP_INPUT validates export provenance and freshness; SDP_TARGET classifies that baseline through the documented local resolver. Missing process binding or target authority blocks the request. The offline runtime provides package validation/reconciliation mechanics, not a Fusion import client or execution approval.
6. Pass any eligible candidate through active Run Book and core.data-loader. Its immutable preview, approval, retention and status contract governs execution. Changed inputs or context invalidate approval. Never retry automatically.
7. Verify fresh persisted state, exact requested ActiveFlag change and preservation of other business values, translation topology and unrelated rows. Distinguish application-owned audit changes. Keep formula/input/result verification separate from saved-state verification. Restoration is a separately approved reverse ActiveFlag update on the same existing identity; no deletion.

Current scope and code evidence are listed in the input resource. The predefined-record UI supports this narrow boundary; the inspected FSM import hook delegates a generic XML importer and does not prove a backend single-field whitelist. Existing-target resolution uses the supported current-export route and local exact-key evaluation. Import-preservation and release-matched live behavior remain unqualified. Static validation does not establish live readiness or merge readiness.

The generic offline packager emits requested primary rows with authoritative headers and blank service-owned audit inputs; translation CSVs retain their headers with no requested edits. The complete original primary/translation baseline is retained as read-back preservation evidence. Whether the import preserves omitted child and unrelated rows is unqualified: do not authorize a live import from the offline candidate alone. Reconciliation must detect missing or changed translations and any unrelated business-value drift.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS`
- task_name: `Manage Collections Scoring Data Points`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Scoring Data Points` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Scoring Data Points`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS`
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

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Collections Scoring Data Points`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Standalone offline runtime

Version 1.1.0 packages the offline runtime within this Collections task. No
additional package-runtime installation is required. CLI flags, task-specific
field/operation and reference/DFF rules remain in force. Existing files and
linked output paths are rejected; platforms without safe directory-relative
no-follow creation stop before output processing. Already-satisfied build and
determinism requests return successful NO_OP without a candidate ZIP.
This packaging change grants no live execution or qualification authority.

## Required Collections consumer boundary

The Collections parent supplies the task-bound consumer helpers in
`../scripts/consumer_security.py` and `../scripts/consumer_security_support/`.
Ship/install that declared parent dependency with this task; missing or linked
helpers stop the workflow. This is consumer policy, not an authentication,
transport, package-processing or approval service.

For the selected existing project, use `scripts/guarded_fsm_adapter.py
--project-id <project_id> -- <normal offline adapter arguments>` for manifest,
normalize, build, validate, determinism, rollback and reconcile. The underlying
`fsm_task_adapter.py` remains the unchanged business/package implementation,
not the workflow entry point. Explicit source files may be external but must be
canonical single-link regular files. Outputs stay in fresh pinned directories
under that project's artifacts/exports; retain the returned guarded artifact
paths. Unsupported safe-directory platforms stop without fallback.

After the normal router/Run Book selection and approvals, use
`scripts/guarded_task_export.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS --project-id <project_id>
--expected-username <selected-account> <native-command> -- <native arguments>`.
The native commands are validate_data_load_file, upload_and_initiate and
get_data_load_info. No tokens are accepted on the CLI. Every in-memory token,
including refreshes, must resolve through the public Core identity boundary to
the selected account before protected business calls. Native preflight and
Task Hook approval still bind the exact artifact, task, actor and target.
Do not call the unrestricted exporter/loader as a fallback.

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
