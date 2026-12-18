---
skill_id: "erp.financials.receivables.manage-standard-messages"
name: "Manage Standard Messages Setup Task Guidance"
description: "Creates Receivables standard messages from user inputs through Data Loader FSM import, with duplicate prevention and readback."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_STANDARD_MESSAGES"
task_name: "Manage Standard Messages"
parent_skill_id: "erp.financials.receivables"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-standard-messages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-standard-messages/current/"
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
  - "Reads target setup and delegates FSM exports and approved message creation to shared workflows."
required_privileges:
  - "Set Up Receivables Standard Message and the target privileges for FSM CSV export, comparison and Data Loader import."
  - "Read access to the Receivables BOSS collection or the selected duplicate-check provider."
---

# Manage Standard Messages

## Purpose

Create reusable text for customer statements and for late charges presented as debit memos or interest invoices. Active messages appear in the Create Customer Statements process and in the Message Text choice list on applicable customer or site profiles. Assignment and document printing are separate setup activities. [Oracle 26D Receivables implementation guide](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/implementing-receivables-credit-to-cash.pdf#page=66)

## Setup Task Skill Contract

- task_code: `AR_MANAGE_STANDARD_MESSAGES`
- task_name: `Manage Standard Messages`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Message intake

1. Enter through the implementation router. Bind the active project, approved Run Book, selected target and this nested task to the exact catalog identity above. Check the deployed task and its CSV flags.
2. For each message collect **Name**, **Type**, **From Date**, optional **To Date**, and **Message**. Collect the actual text as it should print. Accept one message or a batch. If the user supplies separate translations, collect the intended source language and each language with its text. Resolve codes and the import language on the selected target. Group missing questions and resume with the answers already supplied.
3. Use the [input rules](ora-resource/ora_input_validation.md) and [defaults](ora-resource/ora_defaulting_rules.md) before preview. Keep names and message text intact. The setup field accepts up to 2,000 characters. Call out any message over the documented 255-character printing limit in the preview.

## Create through Data Loader

1. Use the [Task Hook rule execution contract](../../../../../core/data-loader/references/task-rule-registry-execution.md) and the [compiled registry](ora-resource/ora_rule_registry.json). The [lookup rules](ora-resource/ora_reference_lookups.md) qualify the primary BOSS GET, then the same RODS view as an extract when GET is infeasible at selection. A qualified public ADF read can serve if BOSS is infeasible. On failed or inconclusive selected API evidence, or when neither API is usable, the task delegates a fresh unrestricted FSM **data** export as the duplicate-check fallback. A current target template serves a separate purpose.
2. Use `shared.setup-export.task-level-export` for the target task template. Before preparing the candidate, confirm active type codes and any requested translation references through `shared.validation.reference-data-validator`, using the lookup contract. Follow the [package contract](ora-resource/ora_dependency_readiness.md). The project-run caller can use [the offline package builder](scripts/build_standard_message_package.py) to serialize the normalized design. Validate only the requested rows and their references with `shared.validation.setup-data-validator` and the declared Task Hook. The task is CREATE-only. A duplicate or unresolved identity blocks that batch.
3. Before the Data Loader preview, complete the [target comparison](ora-resource/ora_dependency_readiness.md#target-comparison-before-preview) on the exact candidate and establish control of concurrent writes to the proposed names through import completion. Return the target, requested rows and translations, defaults, duplicate evidence, comparison receipt, printing warnings and candidate ZIP digest to the `core.data-loader` FSM workflow. Use its `data-load` route, ordered rule results, immutable preview and approval. A change to the target or candidate, or a lapse in the concurrency control, requires fresh comparison evidence and a new preview. Data Loader owns submission and status checks through its documented lifecycle.
4. After terminal success, delegate a current FSM data export and compare the persisted Name, Type, effective dates and message. Check each requested translation by Name and Language using the translation CSV. Report outcomes and differences per record. Use the [error and recovery rules](ora-resource/ora_error_handling.md) for failed, partial or uncertain imports.

Persist design, preview, validation and reconciliation artifacts in the selected project and keep downloaded ZIPs under its `exports/` tree. Register evidence and record the skill run and token usage as declared in the manifest.

## Verification scope

Live FSM tests saved and reopened all four seeded types. They covered a same-day date range, a future open-ended message, bounded past and future ranges, quoted and multilingual text, a 30-character name, and message lengths of 256 and 2,000 characters. The form reported missing Name, From Date and Message. With those fields supplied, the server rejected blank Type. Fusion rejected a reversed date range and a duplicate Name with a different type and date.

The indexed entity, migration view, BOSS registration and reference export establish the field and archive mappings. The reference export came from a 27.04 test build. The public 26D guide supplies the printing limit. These UI tests exercised direct setup entry. Apply the target comparison and post-import reconciliation to each Data Loader candidate, including every explicitly requested translation.

Native FSM comparison on a 27A test build reported a base-only message and a translated message as new. The detailed reports confirmed the parent values and the linked translation's language and text. A candidate with an existing Name and different text was reported as a mismatch and failed the create-only comparison gate.
