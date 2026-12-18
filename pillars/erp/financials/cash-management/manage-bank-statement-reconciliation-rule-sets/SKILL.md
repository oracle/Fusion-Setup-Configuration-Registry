---
skill_id: "erp.financials.cash-management.manage-bank-statement-reconciliation-rule-sets"
name: "Manage Bank Statement Reconciliation Rule Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Statement Reconciliation Rule Sets under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS"
task_name: "Manage Bank Statement Reconciliation Rule Sets"
parent_skill_id: "erp.financials.cash-management"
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
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-rule-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-rule-sets/current/"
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

# Manage Bank Statement Reconciliation Rule Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bank Statement Reconciliation Rule Sets` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS`
- task_name: `Manage Bank Statement Reconciliation Rule Sets`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Statement Reconciliation Rule Sets` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Bank Statement Reconciliation Rule Sets`
- Task code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Bank Statement Reconciliation Rule Sets`
- Setup task code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS`




## Task Guidance and Read Order

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_RECONCILIATION_RULE_SET::Description, CE_RECONCILIATION_RULE_SET::NextRuleOrder, CE_RECONCILIATION_RULE_SET::RulesetName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::CE_RECONCILIATION_RULE_SET.RulesetName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::MatchingRuleName, ORA_CE_RECONCILIATION_RULE_SET_ITEM::ToleranceRuleName -->
<!-- fscr-update-fields: CE_RECONCILIATION_RULE_SET::Description -->

Use the Implementation Router and active Run Book for this task. Read these task-local resources before any candidate or execution handoff:

1. [Input validation and complete field decisions](ora-resource/ora_input_validation.md).
2. [Reference resolution](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Defaults and unresolved serialization](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling](ora-resource/ora_error_handling.md).
7. The compiled [rule registry](ora-resource/ora_rule_registry.json); require current readiness before execution.

## Source-Backed Task Behavior

- This task owns the rule-set header and its ordered child items. It does not create matching or tolerance master rules, assign rule sets to bank accounts, or perform bank statement reconciliation. Create and update are source-supported operations; the allowlists above identify fields with supported authoring contracts, while unresolved and unsupported fields retain their distinct decisions in input validation. An unresolved update field may use only the enclosing workflow's explicit application-validation choice. Keys, audit fields, invalid values and missing authorization cannot be overridden.

- Header identity is the exact RulesetName. Child identity includes the parent reference, MatchingRuleName and ToleranceRuleName; an explicit empty tolerance component is source-backed, while omitted/null keys and tolerance clearing remain distinct. Preserve unspecified values and rows. Renaming/reparenting is not exposed as an in-place key update. Do not infer physical deletion from omitted child rows or from an EO remove method. End-date has no package field; delete and create cleanup remain unqualified.

- For every requested operation, review the exact field disposition and source boundary, obtain a fresh same-task baseline, and stop on ambiguous identity or incomplete readiness. New-header creation serializes the source-defined initial counter seed; same-parent membership creation may evolve that persistent counter under the explicit initial-create contract. Verify the final positive counter, distinct positive requested-child orders and exact memberships without promising a contiguous sequence or a numeric allocation formula. Explicit caller order overrides and independent counter edits remain unqualified. Controlled Description update/reverse-update evidence supports the declared preservation checks; each new operation still requires fresh-export reconciliation and current target reference qualification. Do not invent endpoints, reference values, defaults, business-unit scope, bank assignment columns or product volume limits. Source precision without an established unit is not an executable length constraint.

- All writes remain with core.data-loader under the active Run Book. Task validation does not submit a package or grant approval. Require the enclosing workflow's environment authorization, design confirmation, immutable candidate-specific approval and fresh-export reconciliation. A failed or lost import response never authorizes an automatic retry. The offline adapter described by [e2e-adapter.json](e2e-adapter.json) grants no Fusion access.

## Offline Artifact Destination Handoff

Before invoking the offline adapter through this task workflow, select the initialized project and validate every new output destination with the public CLI at `core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py`, passing explicit `--project-root` and `--output` values. Require a successful preflight for each report, candidate, blueprint, preview and requirements file before the adapter starts. Pass exactly those validated output paths to the adapter. An outside-project path, traversal, existing destination or linked path stops the handoff; do not silently choose another destination or run the adapter after a failed preflight. Read-only inputs remain explicit and must not overlap outputs.

The adapter's standalone command-line interface is portable and does not itself select an initialized project. Its output collision, link and exclusive-create checks supplement this mandatory project-bound handoff. Use trusted, single-writer project directories; stop if untrusted concurrent path replacement is possible. Canonical noship tests use their separate verified disposable overlay and synthetic temporary outputs. Destination validation grants no Fusion execution authority, effective access, business-design confirmation or candidate approval.

## Environment and Executor Handoff

Use the existing approved Core authentication, shared task-export, Run Book and Data Loader workflows. At every delegated live handoff, preserve the selected environment/profile, HTTPS origin, OAuth service/scope and confirmed executor. Retain current evidence identifying the actual importing principal; do not assume that a configured username, browser account or lookup of a named user identifies the request's bearer. Export, submission, status and readback must remain bound to the same selected execution context. Do not substitute a default profile, silently change accounts or pass credentials through command arguments or task artifacts.

If the approved workflow cannot establish the importing identity or its environment binding, report that gap and stop the live handoff. Delegate protected login and refresh to Core authentication; do not implement token parsing, cache handling or a new authentication mechanism in this pillar. Existing authentication behavior is a platform dependency, not an instruction to modify Core. Keep any platform enhancement separate from this task's deliverable. The enclosing workflow must still obtain current effective-access evidence and all design/candidate approvals; authentication completion alone does not establish task permissions or business correctness.

## Source Basis and Applicability

The task-local resources cite reviewed source IDs for the task seed, service AM/VO, entity objects and ordering implementation. The authoring evidence register retains exact source revisions and hashes outside deployed customer content. Public background: [Oracle Financials rule-set overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/overview-of-reconciliation-rules-sets.html) and [header table metadata](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cereconrulesets-11461.html). The reviewed public index selects 26D; source and deployment release compatibility must be verified by the enclosing workflow. Public conceptual/table documentation does not establish FSM mutability or preservation.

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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
