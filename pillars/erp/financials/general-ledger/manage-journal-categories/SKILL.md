---
skill_id: "erp.financials.general-ledger.manage-journal-categories"
name: "Manage Journal Categories Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Journal Categories under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_JOURNAL_CATEGORIES"
task_name: "Manage Journal Categories"
parent_skill_id: "erp.financials.general-ledger"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-categories/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-categories/current/"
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
  - "Writes project planning and validation artifacts; delegates Fusion exports and imports to their declared executors."
required_privileges:
  - "No Fusion privilege is needed for offline planning; verify task access and the selected executor's privileges before external operations."
---

# Manage Journal Categories Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Journal Categories` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_JOURNAL_CATEGORIES`
- task_name: `Manage Journal Categories`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Journal Categories` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Journal Categories`
- Task code: `GL_MANAGE_JOURNAL_CATEGORIES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export a template/spec package with `shared.setup-export.task-level-export`; request populated setup data only when explicitly needed and authorized.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Journal Categories`
- Setup task code: `GL_MANAGE_JOURNAL_CATEGORIES`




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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Journal Category Planning and Review

`UserJeCategoryName` is exposed as **Name**; `JeCategoryKey` is exposed as
**Category Key**. An update requires an exact, unique match on either original Name or original
Category Key, without case folding, trimming or partial matching. If both
selectors are supplied, they must resolve to the same category. Keep proposed
changes separate from the original selectors. `JeCategoryName` is the internal
identifier: leave it blank for creation so FSM assigns it, and never update an
assigned value.

For implementation execution, enter through
[the implementation router](../../../../../router/implementation-router/SKILL.md)
and use the selected project and workflow. Creating or reading this skill does
not authorize a Fusion operation. Reviewers are the ERP Financials pillar
lead/SME, an FSCR A-Team/core reviewer, and QA for functional readiness.

1. Consume existing scope, category inventory, and design decisions. Capture
   the requested operation, category key, displayed name, description, business
   purpose, language context, and intended availability for manual journals.
   These are planning concepts; use the exported FSM specification for actual
   column names, required fields, lengths, and supported update operations.
2. Compare requested categories with the approved baseline by category key.
   Oracle documents this key as unique; translated category names can vary by
   language and can be ambiguous in approval rules. Resolve duplicate keys,
   conflicting updates, and ambiguous name matches before preparation. Reuse a
   suitable existing category when the business requirement permits it.
3. Review affected journal approval rules, automatic reversal criteria, and
   secondary-ledger conversion rules where applicable. Category creation does
   not configure those related features. Record follow-up tasks and owners.
4. Prepare a change plan distinguishing new, unchanged, conflicting, and
   proposed update rows. Preserve existing configuration unless the reviewed
   change explicitly includes it. Confirm supported behavior before proposing
   a key change, rename, deletion, or change to a seeded category.
5. Validate source files against the current task template/spec and the selected
   executor's metadata. The catalog supports FSM CSV for this task; it does not
   supply a writable REST business object. Keep `businessObject` blank for FSM.
   The documented `journalCategoriesLOV` API provides reads, not a category
   create/update contract. Do not substitute journal transaction imports,
   direct database writes, or a guessed REST endpoint.
6. Hand the exact task context and immutable source artifact to `core.data-loader`
   for import. Its validation, Task Hook, preview, and approval protocol is
   authoritative; do not request a second approval for the same action. If a
   required task rule or execution contract is missing, persist the blocker and
   stop rather than bypassing it with browser entry or another integration.
7. After an authorized operation, reconcile the result with approved changes
   and an authorized read-back/export. Check category identity, displayed name,
   description, and manual-entry restriction where supported. Confirm unchanged
   rows remain unchanged. Record success only from evidence; approval, reversal,
   conversion, and journal-entry tests require their own routed scope.

## Persistence and Failure Handling

Persist the plan, comparison, validation findings, and redacted diagnostics in
the manifest's project artifact directory. Register durable artifacts and record
the run under `project/{project_id}/state/runs/`. Keep exports under
`project/{project_id}/exports/financials/general-ledger/manage-journal-categories/`.
Apply the project's artifact-version policy and append a token-usage record.

Before any external step, verify project and environment identity, task and
catalog flags, privileges, source/destination paths, template compatibility,
payload or ZIP shape, and the selected executor's approval requirements.
Classify failures as input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process timeout, process failed, artifact
persistence, or approval blocker. Invalid or ambiguous inputs block execution.

Delegate timeouts and recoverable reads to the selected executor's bounded
policy. Refresh an expired cached token at most once through core authentication
when that workflow permits it. Never automatically retry a mutation, import,
loader submission, or ESS job. On timeout, retain the environment, operation,
task code, process/request ID, last status, elapsed wait, and next-check path.
Reconcile the original process before considering a new submission. Persist
available process logs for failures and partial successes with an errors array;
do not automatically delete categories or claim rollback. Redact credentials,
tokens, private keys, and sensitive payloads from reports.

## Review Scenarios

| Scenario | Expected result |
| --- | --- |
| New synthetic key `FSCR_ADJUSTMENT`, with a reviewed purpose and valid template | Validation-only scenario for GL_MANAGE_JOURNAL_CATEGORIES in FSM mode: the create candidate is valid for the immutable task-artifact preview described in the workflow above. This scenario performs no Fusion write. |
| Existing key and identical requested values | Report unchanged; exclude it from unnecessary changes. |
| Same key with conflicting values, or a translated name matching multiple keys | Block preparation until identity and intent are resolved. |
| Request to change configuration through the read-only `journalCategoriesLOV` | Reject the lookup mutation, report the missing writable contract and retain the declared FSM route. |
| Import times out or partly succeeds | Preserve process evidence and row outcomes; reconcile status before any approved retry. |

## Oracle Documentation and Source Boundaries

Checked on 2026-11-16 against Oracle Financials **26D**, the latest available
Financials documentation found at authoring time. The repository's Financials
product-guidance reference still points to 26C. Verify the latest available
release again when maintaining this skill, and confirm the target tenant's
release and exported specification before execution.

- [Oracle Financials 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/index.html): release reference.
- [JournalCategory](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreAccountingSetup_JournalCategory.html): category purpose and extraction fields.
- [Journal approval participants and attributes](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/predefined-journal-approval-participants-and-attributes.html): category key and translated-name semantics.
- [Get all journal categories](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html): read-only LOV contract and manual-entry restriction attribute.
- [Journal capture options](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/journal-capture-options.html): category-based reversal criteria.
- [Primary ledgers, secondary ledgers, and reporting currencies](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/primary-ledgers-secondary-ledgers-and-reporting-currencies.html): source/category conversion rules.

Catalog flags and FSM routing are repository metadata. Comparison, reuse, impact
review, and reconciliation are FSCR implementation recommendations. These sources
do not establish a writable category REST API or a complete task-specific
executable rule registry; unresolved execution requirements remain blockers.
