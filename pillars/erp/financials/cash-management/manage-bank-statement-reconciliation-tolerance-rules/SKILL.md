---
skill_id: "erp.financials.cash-management.manage-bank-statement-reconciliation-tolerance-rules"
name: "Manage Bank Statement Reconciliation Tolerance Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Statement Reconciliation Tolerance Rules under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES"
task_name: "Manage Bank Statement Reconciliation Tolerance Rules"
parent_skill_id: "erp.financials.cash-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "FIN / CE"
version: "0.1.1"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-tolerance-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-statement-reconciliation-tolerance-rules/current/"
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
    - "26.10 deliverable; source and template applicability must be qualified against the selected target release"
side_effects: []
required_privileges:
  - "Environment-bound effective FSM CSV export/import and Cash Management tolerance-rule manage entitlements for the approved executor; inherited grants must be included"
---

# Manage Bank Statement Reconciliation Tolerance Rules Setup Task Guidance

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag, CE_RECONCILIATION_TOLERANCE::ToleranceRuleName -->
<!-- fscr-update-fields: CE_RECONCILIATION_TOLERANCE::ActiveFlag, CE_RECONCILIATION_TOLERANCE::AmountAbove, CE_RECONCILIATION_TOLERANCE::AmountBelow, CE_RECONCILIATION_TOLERANCE::AmountEnabledFlag, CE_RECONCILIATION_TOLERANCE::DateEnabledFlag, CE_RECONCILIATION_TOLERANCE::DaysAfter, CE_RECONCILIATION_TOLERANCE::DaysBefore, CE_RECONCILIATION_TOLERANCE::Description, CE_RECONCILIATION_TOLERANCE::PercentAbove, CE_RECONCILIATION_TOLERANCE::PercentBelow, CE_RECONCILIATION_TOLERANCE::PercentEnabledFlag -->

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bank Statement Reconciliation Tolerance Rules` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES`
- task_name: `Manage Bank Statement Reconciliation Tolerance Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Bank Statement Reconciliation Tolerance Rules` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Bank Statement Reconciliation Tolerance Rules`
- Task code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES`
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
- Setup task name: `Manage Bank Statement Reconciliation Tolerance Rules`
- Setup task code: `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES`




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

## Task Boundary and Routing

Create and update exactly this task through the active Run Book and core.data-loader. The adapter prepares and checks artifacts offline; it is not an import client. Export and monitor through their declared shared/core workflows. A request to export, explain, verify, prepare or monitor does not implicitly authorize an import. Reject or separately route bank, account, branch, matching-rule, rule-set, assignment and unrelated setup work. Bank, business unit and reference-data set are not inputs to this exact tolerance CSV.

The portable identity is exact ToleranceRuleName in the selected environment and task export. Create requires no matching existing name; update requires exactly one. Preserve original spelling and do not normalize case or infer a rename. The CSV has no old-name/new-name pair for a qualified rename. ReconToleranceRuleId is a service-owned surrogate absent from the template.

## Read Order and Functional Adapter

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md before preparation. The compiled ora_rule_registry.json records their task-local graph. The functional e2e-adapter.json and scripts/fsm_task_adapter.py expose manifest, normalize, build, validate, determinism, rollback and reconcile; scripts/tolerance_rule_semantics.py supplies the task's paired-bound checks. Never invoke a direct REST, SQL or UI write from this skill.

For adapter CLI execution, select the approved existing project directory with `--workspace-root`; it defaults to the current directory. Use canonical output paths inside that directory and fresh filenames for every artifact, including error reports. Preflight all outputs together before preparation. Existing files, input/output overlap, duplicate destinations, traversal and linked output paths are rejected. Writes create private new files without replacing existing bytes; hosts lacking the required safe file primitives fail closed. Programmatic callers must likewise use canonical paths in the approved workspace. Partial offline artifacts after an I/O failure remain evidence, never an importable approved candidate; start a fresh attempt rather than reusing them.

## Source-Backed Task Behavior

- Scope is one global tolerance-rule entity, identified by exact ToleranceRuleName against the fresh exact-task export; no BU, set, bank or account key is a task input. [SRC-FSM-PACKAGE, SRC-CE-EO]
- Create and update are supported. Update all eleven nonkey business fields only through their source-backed contracts; never rename a key or supply the five service-owned history fields. [SRC-CE-SERVICE-AM-IMPL, SRC-CE-SERVICE-VO, SRC-CE-EO]
- Create defaults are ActiveFlag=Y and the three dimension flags=N. Serialize and disclose them; never apply them to omitted update fields. [SRC-CE-EO]
- Require an enabled tolerance dimension. Each enabled pair needs nonnegative bounds with at least one positive side. Missing sides require clarification; no implicit zero or unsupported product-prohibition claim. [SRC-CE-EO]
- All four flag domains are Y/N; name and description limits are 100 and 360 characters. Amount/day bounds are integers and percentage bounds are finite decimals; no maximum percentage or product volume is proven. [SRC-CE-UI-FLAG-BINDINGS, SRC-CE-EO, SRC-FSM-PACKAGE]
- Preserve unrequested business fields and unrelated rows. UI toggle clearing is not an FSM instruction. Preflight all bulk/mixed rows before building any candidate. [SRC-CE-UI-TOGGLES, SRC-CE-SERVICE-AM-IMPL]
- ActiveFlag changes require fresh exact-rule assignment evidence. UI assignment restrictions are proven; equivalent FSM enforcement is unqualified. Missing proof blocks the affected request only. [SRC-CE-UI-EDITABILITY]
- DaysBefore/DaysAfter are offsets, not lifecycle dates. No end-date field or qualified physical-delete operation is exposed. Restoration is a separately governed exact-snapshot update; create cleanup or retained state must be disclosed. [SRC-FSM-PACKAGE, SRC-CE-EO]

## Business Inputs and Preservation

Accept a plain-language request, business-owned spreadsheet, PDF/narrative or table as intake. Extract only explicit in-scope rows; show the normalized design and ask bounded questions for missing, conditional or ambiguous values. Do not treat a broad document as approval for its unrelated content. No candidate may exist while material input is unresolved.

Business inputs are ToleranceRuleName, Description, ActiveFlag, AmountEnabledFlag, PercentEnabledFlag, DateEnabledFlag, AmountAbove, AmountBelow, PercentAbove, PercentBelow, DaysAfter and DaysBefore. Flag codes are Y/N. Name and description limits are 100 and 360 characters. Amount and day offsets use the exact template's integer type; percentage bounds are finite decimal values. No source-backed percentage cap or maximum import volume is declared.

For a new rule, the EO defaults ActiveFlag to Y and each dimension flag to N. Show these defaults and their effect in the complete design; at least one dimension must be enabled. Enabled dimensions must have a valid pair with a positive side and no negative side. If a side is omitted, ask for it without inferring zero. One-sided/null acceptance needs the active, explicit field-scoped application-validation decision and qualification; this does not waive a known invalid rule or any hard control.

CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin remain service-owned. Reject user overrides. Do not request or fabricate surrogate identifiers, audit values, numeric bounds, bank/account identifiers or reference mappings. Apply defaults only to create. For update, copy the matched fresh baseline row and change only requested fields. Preserve unrequested values even when UI toggle handlers would clear them. Atomic preflight applies to every row in bulk and mixed create/update requests; one invalid row or conflicting identity blocks the entire candidate.

## Lifecycle and Restoration

An ActiveFlag change is a field-scoped update. The UI prevents it for rules assigned to bank accounts or rule sets. Require fresh exact-rule assignment evidence before changing it; do not presume the FSM import enforces that UI restriction. Missing proof blocks the affected request, not every other update field. This package has no lifecycle end-date; DaysBefore and DaysAfter are tolerance offsets. Physical-delete cleanup is not qualified through this CSV workflow. Never use a direct service delete as a cleanup shortcut.

Derive restoration only from an exact prior snapshot and a fresh current export. Restoring an existing value is a new governed update. Creating a rule may leave retained data when no qualified cleanup exists; disclose that before the candidate's approval. Never equate deactivation with deletion or completed cleanup.

## Execution and Verification Gates

Verify exact task, target environment/release, approved executor, effective inherited entitlements, fresh template/baseline, scalar and semantic validation, complete row counts, member/header shape and immutable hashes before Data Loader handoff. Follow active core approval and retention rules; customer runtime does not impose developer-test approval keywords. Changed design, candidate bytes or baseline invalidates approval. Submit an approved candidate once.

### Approved-executor continuity

Use the existing Core explicit-credential mode for this task. Acquire the credential through `core.auth.fusion-oauth-authentication`; keep it only in memory and freeze the selected environment, issuer, client, scope and service properties for the execution. Before treating a baseline as qualified or handing off an import, run a fresh exact-task export through `shared.setup-export.task-level-export` with that same credential. Require terminal success, matching task/package/environment/release evidence and an exact match between the approved executor and the server's `SubmittedBy` metadata, corroborated by the terminal ProcessLog. A successful browser session, a local username property, an earlier process, or upload acceptance does not establish this binding. Missing, conflicting or mismatched actor evidence stops before candidate preparation or import.

Delegate validation, approved submission and monitoring to the existing public Data Loader interfaces with that identical in-memory credential supplied through `auth_options.access_token`. The public `OAuthSession` explicit-token mode must remain selected; it rejects managed refresh and stops on a rejected credential without opening login or retrying the request. Compare the complete selected service configuration before handoff and stop if it changed. Do not place the credential in command-line arguments, an approval envelope, a project artifact, logs or a task-owned cache. Do not create a task-local authentication or import client.

An identity qualification applies only while the original credential remains in the same execution context. A later process, new login, token replacement, changed configuration, 401 or 403 invalidates it. Reauthenticate through Core, repeat same-credential export qualification and refresh affected baselines, designs, preflight and approvals before any new operation. Preserve an already submitted request and monitor its original identifier; never resubmit to recover authentication or an unknown outcome. If the active caller cannot supply the qualified explicit credential through the public interface, stop rather than fall back to managed reauthentication.

Require terminal import success, zero failed rows and no unresolved warnings. Obtain a fresh exact-task export after each successful forward or cleanup mutation. Reconcile every requested value, all unrequested business values and unrelated rows. Screenshots corroborate visible state; they do not replace persisted-state export proof. Preserve failed/unknown attempts, retrieve diagnostics and a fresh export to detect partial persistence, and stop before any retry or resubmission.

## Evidence and Qualification Limits

| Source ID | Authority |
|---|---|
| SRC-FSM-PACKAGE | Exact-task template/current-data metadata, one CE_RECONCILIATION_TOLERANCE.csv, 17 columns and node sequence 1; refresh for the selected runtime target |
| SRC-CE-SERVICE-AM-IMPL | BankStatementReconToleranceRuleAMImpl.importData maps the AltKey and reads CE_RECON_TOLERANCE_RULES.xml through the migration helper |
| SRC-CE-SERVICE-VO | Service BankStmtReconToleranceRuleVO maps the task EO and declares history fields nonupdateable |
| SRC-CE-EO | BankStmtReconToleranceRuleEO defines ToleranceRuleName AltKey, defaults, precision, history and Rule_0 through Rule_4 validators |
| SRC-CE-UI-FLAG-BINDINGS | ToleranceRulePopupPageDef fixed Y/N flag values |
| SRC-CE-UI-EDITABILITY | ViewToleranceRuleBean.isActiveFlagEditbale and UI AM assignment checks |
| SRC-CE-UI-TOGGLES | ToleranceRuleBean clearing is UI-specific; it is not attributed to import |

Reviewed implementation sources are BankStmtReconToleranceRuleEO.xml, service BankStatementReconToleranceRuleAMImpl.java, service/UI view definitions and the UI bindings listed above. The release-pinned source register is retained in developer evidence. [Oracle Help](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/overview-of-tolerance-rules.html) describes reconciliation usage; it does not override the reviewed import EO validation.

The authoring export reports release 11.13.27.04.0. The FSCR contribution targets 26.10.main; source/template applicability is an explicit qualification boundary. Existing source tests were inspected, not executed. Generic migration-helper internals, one-sided/null behavior, target UI proof, effective inherited entitlements, physical cleanup and task live preservation remain separately qualified. Static generation is not a claim that any live import, supported maximum volume or cross-release behavior has passed.
