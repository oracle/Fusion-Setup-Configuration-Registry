---
skill_id: "erp.financials.legal-structures.manage-intercompany-exceptions"
name: "Manage Intercompany Exceptions Setup Task Guidance"
description: "Guides intercompany exception setup for existing legal entities through validated native FSM association packages and core Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Legal Structures"
functional_area_code: "ORA_ASK_LEGAL_STRUCTURES"
task_code: "XLE_MANAGE_INTERCOMPANY_EXCEPTIONS"
task_name: "Manage Intercompany Exceptions"
parent_skill_id: "erp.financials.legal-structures"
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
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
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
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-intercompany-exceptions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-intercompany-exceptions/current/"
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
  - "Delegates populated setup export jobs to shared.setup-export.task-level-export."
  - "Delegates approved native FSM imports to core.data-loader; creates associations or changes their end dates."
  - "Writes project plans, validation, diagnostics and run records."
required_privileges:
  - "FUN_GET_ENTERPRISE_STRUCTURES_REST_SERVICE_PRIV for legalEntitiesLOV reads."
  - "Fusion setup privileges to manage intercompany exceptions and export/import XLE_ASSOCIATION through the declared services."
oracle_supplied_guidance_files:
  - purpose: "Input shape and supported intent"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Prerequisite readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Live identities and native export authority"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "CSV defaults and preservation"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Change policy and unsupported cases"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Validation return and failure handling"
    location: "ora-resource/ora_error_handling.md"
---

# Manage Intercompany Exceptions

## Purpose and support boundary

Set up ordered intercompany-exception pairs between existing legal entities. Support creating absent pairs, ensuring an existing pair matches, and explicitly setting or clearing an existing pair's end date. Preserve its existing start date. Historical episodes, deletion, custom DFF edits, other association contexts and transaction processing are outside this version's verified scope.

The catalog-backed business task is `XLE_MANAGE_INTERCOMPANY_EXCEPTIONS`. In the verified mapping its export contains legal-entity setup, not exception rows. The native FSM transport is **Manage Associated Business Entities**, `XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES`, business object `XLE_ASSOCIATION`. The context `RELATED_LEGAL_ENTITIES` and type `10006` identify the exceptions. Keep the business task in the Run Book and preserve the actual alternate task in native export metadata. Do not rename metadata or change this skill's catalog identity.

This is task guidance. The active Run Book owns orchestration and payload preparation; shared/core services own authentication, exports, source capture, imports, approvals and status. Runtime uses FSCR, with no browser or database dependency and no business ESS/Submit Automation activity.

## Read order

1. Read this manifest and [CSV contract](references/csv-contract.md).
2. Resolve the exact task in [ora_rule_registry.json](ora-resource/ora_rule_registry.json) through Task Hook. Read the six declared ORA resources as their graph nodes are reached; do not infer executable order from file names.
3. Use [qualification and scenarios](references/qualification-and-scenarios.md) for evidence boundaries and regression expectations.

## Inputs

Use the generated `implementation_objective`, `project_context`, `setup_task_scope` and `setup_data_artifacts` inputs. Within them capture:

- Exact subject legal entity and one or more exception counterparts, by identifier or unambiguous name.
- Operation: ensure (default), create, or explicit update.
- Optional start date and end date. End-date intent is omitted, set, or explicitly clear; omission on update preserves the existing date.
- Project business date and timezone when a new start date needs defaulting.
- Active environment, current task context, completed populated association baseline and export receipt.

User-friendly names resolve through `legalEntitiesLOV`; use its exact `LegalEntityIdentifier` in the CSV. Display country/address and numeric IDs are not setup inputs. Do not implicitly create legal entities or demand ledger, retained-earnings, DAS, BSV or currency setup for this association.

## Routed setup workflow

1. Enter through the implementation router and active Run Book. Verify exact target, task context, setup privileges and current catalog flags for both the business task and declared transport task. Refresh stale skill routing through `core.runbook` after installation; never hand-edit Task Context to claim a route. Delegate authentication to its selected core service; the user performs login.
2. Request **one populated setup-data export**, explicitly selecting data rather than template mode, through `shared.setup-export.task-level-export` for `XLE_MANAGE_ASSOCIATED_BUSINESS_ENTITIES`. Store it under `project/{project_id}/exports/financials/legal-structures/manage-associated-business-entities/`. The same completed export supplies existing rows and the blank-row template. Do not request a second export only for headers.
3. Resolve legal entities using the declared read-only REST contract and validate the baseline. Pass shape/reference validation to the declared shared validators and task rules. Filter the mixed-context baseline only for comparison; it is not an instruction to reimport every row. Determine new, explicit update, unchanged or blocked per requested ordered pair. Any blocker stops the batch. If all rows are unchanged, return a verified no-op without an import.
4. The caller prepares a native FSM ZIP using the [CSV contract](references/csv-contract.md). Include only requested new or explicitly changed rows, preserve all headers and original XML bytes, and preserve unrequested business/DFF values on updates. Store the package and source/diff evidence under the current project's task artifact directory. Include no original-task hierarchy CSVs or unrelated rows. Do not silently clear an omitted end date or synthesize inverse pairs.
5. Hand the native ZIP to `core.data-loader` using the selected **Manage Intercompany Exceptions** task name and real task-context sequence. Its FSM source route preserves the exported association metadata; the Task Hook envelope identifies the business task for `runBookTaskCode` when supported. After Data Loader has persisted and verified its preflight for the final immutable artifact, invoke `core.data-loader.task-hook` through its `data-load` route. Evaluate the planned registry rules against that exact artifact and return ordered rule results. Use Task Hook's prescribed preview, approval and archive-verification commands; never fabricate an envelope. Any artifact change requires fresh preflight and task validation.
6. Follow the current Data Loader persisted-preflight, preview, authorization and upload/initiation contract exactly. Retain its required internal artifacts and display its prescribed preview verbatim. This skill supplies no additional approval mechanism and no bypass. A task-binding or native-source rejection is a blocker, not permission to invoke direct setup imports or UI.
7. Return Data Loader's accepted-initiation result without calling it verified setup completion. Follow its status policy: do not start unsolicited polling. When status or verification is requested, use its status helpers and the shared export service with bounded waits. Verify terminal row/object counts and logs, then perform a legitimate readback export of the same association task. Compare requested pairs, start/end values, absence of duplicates and unchanged unrelated baseline rows. Record failed, warning, partial or mismatched results explicitly. Transactional effect is not established by this setup verification.

## Outputs and project persistence

Retain the generated setup plan, routing, validation checkpoints, skill run and token usage outputs. Include ordered canonical pairs, default/date decisions, proposed row diff, original export/metadata provenance, captured-source validation, no-op evidence or external initiation/status IDs, and readback result when requested. Register durable task artifacts under `project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-intercompany-exceptions/current/`; retain exports only under the project's exports directory. Use declared artifact versioning/registry/state services and token-usage policy. Do not place tenant data, credentials or token contents in this reusable skill.

## Error handling and approvals

Use the ORA error classification and selected core services' authentication, bounded wait, diagnostic and retry contracts. Before side effects, check identity, privileges, catalog flags, package shape, safe paths and applicable approval. Preserve sanitized endpoint/status/ECID and ProcessId or RequestId evidence on failure. No blind retry of a live upload/import, no endless polling, and no automatic repair of partial success. Retain successful units and an errors array with actionable next steps.

## Ownership and qualification

Owner: ERP financials pillar team. Required reviewers: Financials/Legal Structures SME and FSCR A-Team/core reviewer. Generated catalog identity and parent index are preserved; transport behavior is task-specific guidance.

Authoring research verified the alternate FSM transport and original task's missing association export. On 2026-12-03, twelve separate-chat skill tests met their expected outcomes: six successful imports, two verified no-ops and four expected validation blocks. Those runs qualified the authoring checkout's Data Loader binding. This branch uses its existing persisted-preflight/Task Hook contract; local compatibility checks do not establish a fresh live qualification of this branch. See the linked qualification record for evidence and limits.
