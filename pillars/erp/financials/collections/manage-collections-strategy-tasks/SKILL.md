---
skill_id: "erp.financials.collections.manage-collections-strategy-tasks"
name: "Manage Collections Strategy Tasks Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Strategy Tasks under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS"
task_name: "Manage Collections Strategy Tasks"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-strategy-tasks/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-strategy-tasks/current/"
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

# Manage Collections Strategy Tasks Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Strategy Tasks` under `Collections`.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`
- task_name: `Manage Collections Strategy Tasks`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Strategy Tasks` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Strategy Tasks`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`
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
- Setup task name: `Manage Collections Strategy Tasks`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`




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

## Task Resource Read Order

Read the task-local resources before accepting or preparing a design:

1. `ora-resource/ora_input_validation.md` for exact task scope, required model inputs, every package field, and deterministic constraints.
2. `ora-resource/ora_reference_lookups.md` for field-specific resolver contracts and their explicit unresolved boundaries.
3. `ora-resource/ora_dependency_readiness.md` for prerequisites and root/translation dependency analysis.
4. `ora-resource/ora_defaulting_rules.md` for UI-only defaults and the distinct unresolved import-default contract.
5. `ora-resource/ora_design_enforcement.md` for design, preview, approval and preservation gates.
6. `ora-resource/ora_error_handling.md` for exact source references, diagnostics and safe recovery.

The compiled `ora-resource/ora_rule_registry.json` retains incomplete nodes. An incomplete reachable contract blocks execution; do not remove it or invent a value to make a plan ready.

## Source-Backed Task Behavior

- The exact FSM task is `ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`. Its registered business object is `ORA_IEX_STRATEGY_TASK`, with migration root `/StrategyWorkItemVO/StrategyWorkItemVORow` and a translation child. The migration VO uses `Name` as its alternate key and hides the database primary key from export. These are source facts; they do not establish rename semantics or a portable independent translation operation.

- Create and update are supported task-level capabilities based on documented FSM behavior and this exact task's BO/service registration and import hook. Source: SRC-FSM-UPDATE-RULES, SRC-FSM-CSV-CONTRACT, SRC-CODE-TASKBO, SRC-CODE-BO and SRC-CODE-IMPORT. Non-empty Description updates for existing custom (non-predefined) tasks matched by exact Name are qualified by source, a user-reported successful FSM import and the displayed requested value (SRC-LIVE-DESCRIPTION-UPDATE-20261028). Confirm custom status from authoritative UI/source evidence before preparing the design; the CSV does not expose SeededFlag. Description no longer needs an unresolved-field override. Other fields retain their individual evidence dispositions. Blank/null clearing, seeded-task modification and complete translation/unrelated-row preservation are not qualified by this test. Do not infer field mutability from task-level support. Delete, end-date/lifecycle, rename, maximum bulk volume, blank-field semantics and cleanup remain unresolved.

- Translation package membership alone does not establish a separately targetable business entity. Resolve operation-specific ownership before exposing independent child operations or field-level overrides. Service-owned audit fields and hidden keys cannot be supplied as business overrides.

## Governed Handoff and Recovery

Description is translated: the registered VL view selects TL.DESCRIPTION for the session language. Controlled evidence SRC-LIVE-DESCRIPTION-TRANSLATION-20261029 showed a parent Description update also changing US and KO Descriptions when both SourceLang values were US and both original Descriptions matched the parent. For this observed pattern, the normalized design must explicitly disclose and bind both expected translation effects before confirmation. Reconcile each effect exactly and preserve every other translation field and unrelated row. Do not treat this observation as a universal propagation algorithm, independent translation update support, successful restoration, or permission to ignore differences. Other language/source-language patterns and independently translated text need bounded clarification and authoritative evidence; they receive no implicit preservation exemption.

Run Book owns input collection and orchestration. Ask bounded follow-up questions for missing or ambiguous material values; do not prepare a candidate until those values are resolved. Use the exact same-task template and a fresh target baseline, preserving every requested change separately from baseline values.

Apply every source-backed deterministic constraint. For an evidence-unresolved field or resolver contract, disclose the exact gap and expected application-validation surface. A candidate-specific decision to accept that uncertainty cannot bypass package identity, environment, key/audit protection, known-invalid rules, immutable preview or approval.

Delegate processing, immutable preview, approval, upload and import to the active `core.data-loader` route and its maintenance Task Hook contract below. Persist and pass only the Core-produced, archive-verified approval envelope through that route. No task-local direct Fusion submission, browser-upload fallback, manually constructed approval envelope or automatic resubmission is authorized.

Business-design confirmation and approval of one immutable candidate are distinct. Present the full normalized design first. At candidate approval, show the environment, exact task, filename, SHA-256, row counts, business changes, validation result and cleanup plan. An approval applies to one candidate and one submission.

Upload confirmation does not establish success. Require terminal import success, zero failed rows, no unresolved warnings and a fresh exact-task export. Reconcile every requested value, unrequested fields and unrelated rows. Preserve failed attempts and diagnostics; obtain a fresh export to detect partial persistence before any repaired attempt. Unknown outcome is a stop condition, never permission to resubmit.

No cleanup or rollback is claimed until the exact operation and preservation behavior are qualified. Document retained data when supported cleanup is unavailable, and obtain the applicable separate decision before live testing.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IEX_STRATEGY_TASK::CategoryType, ORA_IEX_STRATEGY_TASK::ClosureTimeLimit, ORA_IEX_STRATEGY_TASK::ClosureTimeUom, ORA_IEX_STRATEGY_TASK::EnabledFlag, ORA_IEX_STRATEGY_TASK::ExecutionTimeUom, ORA_IEX_STRATEGY_TASK::Name, ORA_IEX_STRATEGY_TASK::OptionWaitTime, ORA_IEX_STRATEGY_TASK::OptionWaitTimeUom, ORA_IEX_STRATEGY_TASK::PostExecutionWait, ORA_IEX_STRATEGY_TASK::PreExecutionWait, ORA_IEX_STRATEGY_TASK::ScheduleUom, ORA_IEX_STRATEGY_TASK::TemplateName, ORA_IEX_STRATEGY_TASK::WorkType -->
<!-- fscr-update-fields: ORA_IEX_STRATEGY_TASK::Description -->

## Maintenance 26.10 Core handoff

This branch uses the persisted-artifact lifecycle declared by `core.data-loader` and `core.data-loader.task-hook`. The task adapter remains an offline design, candidate-validation and reconciliation helper. Its normalized preview and candidate handoff are not a Core preview, an approval record or permission to submit. Prepare and validate the native FSM source before Core preflight; keep the final artifact immutable afterward.

Use the active project's generated task context and approved active Run Book. Complete the Data Loader preflight, then invoke Task Hook `data-load` for this exact task and sequence. Read its returned execution guide and ordered rule resources and evaluate every applicable rule. Registry readiness alone is not a validation pass. Stop on unresolved inputs or blocking results; preserve any separately authorized exception and its reason.

Call Task Hook `build-data-load-preview --input-stdin` with the exact task context, task name, sequence, finalData including archiveSha256, and ordered ruleResults. Present the complete design and exact-candidate review details. Business-design confirmation remains separate from candidate-specific approval. Only after explicit candidate approval, call `approve-data-load-preview --input-stdin`, then `verify-approved-data-load-archive --input-stdin --archive <final-zip>`. Persist the successful verification output under the current project's Task Hook evidence path and pass its returned taskValidationEnvelope unchanged through Core's `--task-validation-envelope` input. Follow Core's preflight retention, registration and submission rules; never create, reconstruct, edit or replay these approval outputs manually. Missing or mismatched artifacts, task context, environment, Run Book binding or archive digest stop submission and require the prescribed fresh validation and approval. Do not substitute an integration-branch memory-only session contract or call Task Validator directly.

Historical source, UI and live-test evidence retains its recorded release, including evidenceRelease 11.13.27.01.0. This maintenance handoff does not relabel that evidence as a 26D live pass. Before any maintenance-environment mutation, obtain a fresh exact-task target export/template, target-bound lookup evidence, release-specific operation evidence and the separate design/candidate approvals. Unsupported or unqualified operations, cleanup limits, translation effects and preservation requirements remain unchanged.

## Optional create contract

For the release-bound wait, unit and TemplateName create capabilities, read `ora-resource/ora_input_validation.md` → Optional create fields for 11.13.27.01.0. Required inputs remain the four explicit fields; optional fields are not defaults. Runtime enforces their release and existing target lookup controls. A controlled 11.13.27.01.0 create verified the exact persisted values and context documented there (SRC-LIVE-OPTIONAL-CREATE-PERSISTENCE-20261105); other releases and optional/escalation activation remain unqualified. Do not substitute unresolved FulfilTempId/FulfilTempName bindings.

## Correspondence input routing

For the reviewed correspondence-template control, collect TemplateName and its exact target reportContext/lookup evidence. FulfilTempId, FulfilTempName and XdoTemplateId are not prerequisites for that path and must not block it solely because their independent mutation contracts remain unqualified. Read the source-backed correspondence binding decision in `ora-resource/ora_input_validation.md`. Do not alias explicitly requested FulfilTemp* changes into TemplateName. ScheduleUom has the same release-bound optional-create and target-receipt controls as the other supplied units.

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
`scripts/guarded_task_export.py --task-code ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS --project-id <project_id>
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
