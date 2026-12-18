---
skill_id: "erp.financials.expenses.manage-expense-report-audit-selection-rules"
name: "Manage Expense Report Audit Selection Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Expense Report Audit Selection Rules under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES"
task_name: "Manage Expense Report Audit Selection Rules"
parent_skill_id: "erp.financials.expenses"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-audit-selection-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-audit-selection-rules/current/"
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
required_privileges:
  - "EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULE_PRIV"
---

# Manage Expense Report Audit Selection Rules

Select scope before applying the workflow below. Explicit assignment-only
requests use **Assignment-only delegation** at the end of this skill. The
rule-definition workflow, workbook and definition validators below apply only
to rule-definition changes; they must not rewrite or reconstruct retained
definitions in an assignment package. Assignment-only requests remain owned
by the assignment skill and require its complete validation and approval gates.


## Purpose

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Expense Report Audit Selection Rules` under `Expenses`.

Create named selection rules and update eligible existing rules using the customer workbook and the FSM CSV route. Root scope is `EXM_AUDIT_RULE` with `AuditTypeCode=SELECTION_RULE`. Other entities in the shared package are dependency/preservation context. This task does not implicitly change template/type rules or business-unit assignments.

## Read order

1. [Scope and evidence](references/evidence.md).
2. [Workbook input](references/workbook-intake.md), [UI LOV behavior](references/ui-lov-behavior.md), and [field contract](references/field-contract.json).
3. [Input validation](ora-resource/ora_input_validation.md), [dependencies](ora-resource/ora_dependency_readiness.md), [lookups](ora-resource/ora_reference_lookups.md), [defaults](ora-resource/ora_defaulting_rules.md), [design gates](ora-resource/ora_design_enforcement.md), and [error handling](ora-resource/ora_error_handling.md).
4. The compiled `ora-resource/ora_rule_registry.json` and current core task-node execution guide before preparing a live handoff.

## Customer workflow

1. Reuse the current implementation project and active Run Book through the implementation router. Keep credentials and token caches outside the repository.
2. Confirm one environment, exact task, authenticated identity, privilege, and intended create/update scope. Export a fresh same-task template and current setup through `shared.setup-export.task-level-export`; validate through `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`.
3. Prepare the workbook with `scripts/create_workbook.py` (or its compatible Node entry point), which populates the reviewed XLSX using Python's standard library and reparses the result before delivery. The shipped asset has one input tab with grey headers, grouped columns and 500 blank rule rows, Yes/No choices and source-backed readable Employment Status choices. Each rule occupies one row, following the other Expenses skills; the parser maps labels to stored codes. Environment-populated references and existing editable records belong in the project workspace and require independently verified current evidence; they are not inferred from baseline usage. Before customer delivery, read the complete Currency collection through the declared core REST client step in `ora_reference_lookups.md`, normalize its downloaded pages with `scripts/prepare_currency_catalog.py`, and generate with `--references` plus `--environment`. The generator rejects a missing/empty/stale catalog for customer output. `--offline-starter` is reserved for an empty portable template; it is not a populated customer workbook.
4. Parse and validate the workbook with `scripts/intake_workbook.py`. This mandatory gate reads stored values independently of Excel dropdowns, formatting or paste behavior. If any cell is invalid, it returns `status=invalid`, cell-specific issues and no import rows; block the whole workbook, correct it and reparse. Never use a partial result or treat removed Excel validation as acceptance. Chat corrections preserve all other rows and source issues; a corrected workbook must be reparsed. Blank update cells preserve retained values; explicit clearing remains blocked. Do not drop unsupported columns, formula cells, or conflicting identities.
5. Before any package preparation or import handoff, run the mandatory read-only `scripts/validate_pre_import.py` gate described in [UI validation coverage](references/ui-validation-coverage.md) against the saved workbook, fresh complete same-environment baseline, current references and reviewed UI evidence. Missing or mismatched evidence, unknown/locked edit eligibility, unverified UI-only preservation and known-invalid values block progression. Its success confirms only these checks; it returns no import rows or approval authority. Evaluate every applicable resource rule and use the task runtime to prepare and validate the exact package. Unresolved references, target-release import contracts, assignment edit eligibility, and UI-only preservation remain explicit blockers. An eligible evidence-unresolved business field can proceed only through the exact implementor uncertainty decision and normal governed validation; keys, audit fields, entity ownership and known-invalid values cannot be overridden.
6. Hand validated captured records to `core.data-loader` with import mode `FSM` and empty `businessObject`; exact import identity comes from metadata `ObjectShortName`. Read the selected `core.data-loader` contract before handoff and follow its task rules, immutable preview, contextual approval and retention requirements. This target checkout uses persisted preflight and Task Hook envelopes: retain the internally produced artifacts exactly as core requires, approve and verify the Task Hook preview, then submit those unchanged approval-bound envelopes. If the selected core instead declares an interactive memory-only session, use that qualified session controller and never persist its inputs, hashes, rules, previews or approval objects. Missing or changed artifacts, a lost session or a context mismatch require the active core's fresh validation and approval flow; no cross-contract fallback or approval replay is permitted.
7. Return accepted initiation immediately. Later authorized status checks use the original request/process through core. Never retry an uncertain submission. Reconcile through a fresh exact-task export and the required UI evidence before reporting success; distinguish Fusion outcome from Run Book synchronization.
8. Route completion/retry decisions through the Run Book. Persist only the permitted redacted evidence and token usage in the current project.

## Authentication context

Before every external operation, verify the current request, selected
environment/profile/service and intended authenticated account. Before the first
workflow-authorized external operation of a new customer request, obtain a fresh
login through the governed Core OAuth workflow using the intended account's
verified browser SSO session. The public
`fusion_login.py` entry point always forces login; the public REST client supports
`--force-login` when login accompanies the first read. Reuse a managed cache only
within that same verified request/account and service context. If the account,
profile or service changes, or identity becomes uncertain, stop and renew through
Core before continuing. Core's automatic 401/403 login and permitted read retry
must retain the intended account/context; stop if that cannot be verified. The
Core fingerprint separates issuer/client/target/scope, not Fusion usernames;
the currently displayed UI user alone cannot establish an old cached token's
actor. Keep the current Run Book/Data Loader approval and retention contracts
authoritative.

## Source-Backed Task Behavior

- Name is a globally unique natural key, at most 60 model characters; Description is at most 240. UI rename does not establish CSV rename. Identity changes and subtype changes are blocked.
- Package ordering follows the reviewed [export-local sequencing policy](references/fsm-sequencing.md). Do not pin a new sequence number or edit downloaded metadata to fit an older export. Preserve exact identity/schema and environment/release checks.
- At least one applicable criterion must remain enabled. Percentage, amount and age criteria require their conditional values. Positive constraints and exact fixed choices are source-backed; no undocumented percentage ceiling or hidden default is invented.
- Source supports create and update separately. The normal workbook exposes the reviewed UI fields; the complete field-level create/update disposition is retained in `references/field-contract.json`. Missing field evidence does not make the whole task create-only.
- Edit eligibility depends on assignment history. The export omits some ended assignments; absence from an export alone cannot establish that an existing rule is editable. Preserve and verify UI-only keyword settings separately; CSV-only reconciliation cannot prove their preservation.
- Keyword and commute-variance fields are absent from the service template and cannot be added as guessed CSV columns. Hidden anomaly fields and automatic-assignment fields with incomplete contracts remain unresolved, not silently discarded.
- No language/TL member or reference-set field is present in this package. Do not invent SetId, COMMON, translations, lookup codes or customer references. Labels may depend on session language.
- No physical-delete or root end-date CSV route is qualified. Assignment end-dating is a different operation. Any live create needs an approved cleanup or retained-data policy; no automatic cleanup is implied.

## Readiness and limitations

This build contains static source-backed contracts and offline tooling, not a live acceptance claim. The development CodeSearch branch and latest public 26D documentation do not establish equivalence to every target release. Lookup execution/refusal contracts are complete for the supported UI/workbook scope; unknown hidden-field domains remain unsupported for new input. Each live run still requires actual target reference/context, screenshots, edit eligibility, import/preservation verification and a qualified host for the selected core contract. See [qualification gaps](references/qualification-gaps.md).

## Routing and artifact ownership

Export: `shared.setup-export.task-level-export`. Validation: `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`. Import/preview/approval/status: `core.data-loader` and `core.runbook`. No task helper performs network calls, imports, role assignment or ESS submission. The customer runtime works without developer-only files.

Keep customer workbooks, exports, baselines, decisions and reports under `project/{project_id}` with the manifest's versioning and token policy. Never force-add customer artifacts or authentication material to Git.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AuditTypeCode, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::Name, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->
<!-- fscr-update-fields: EXM_AUDIT_RULE::AgedExpenseDays, EXM_AUDIT_RULE::AgedExpenseFlag, EXM_AUDIT_RULE::AutoApprovalTag, EXM_AUDIT_RULE::Description, EXM_AUDIT_RULE::EmployeeOnAuditListFlag, EXM_AUDIT_RULE::EmploymentStatusCode, EXM_AUDIT_RULE::EmploymentStatusFlag, EXM_AUDIT_RULE::IgnoreCreditOnlyFlag, EXM_AUDIT_RULE::IgnoreRcptNotReqFlag, EXM_AUDIT_RULE::ImageReceiptMissingFlag, EXM_AUDIT_RULE::PolicyViolationsFlag, EXM_AUDIT_RULE::RandomAuditFlag, EXM_AUDIT_RULE::RandomAuditPercentage, EXM_AUDIT_RULE::ReceiptAuditTag, EXM_AUDIT_RULE::ReceiptImageAuditTag, EXM_AUDIT_RULE::ReceiptlessAuditTag, EXM_AUDIT_RULE::ReceiptsRequiredFlag, EXM_AUDIT_RULE::TotalAmountCurrencyCode, EXM_AUDIT_RULE::TotalAmountFlag, EXM_AUDIT_RULE::TotalAmountLimit -->

Local file and helper trust boundaries are documented in [execution-safety.md](references/execution-safety.md). Inputs must be explicit regular files; reports and generated files are new, distinct outputs. Publication approval for restricted source evidence remains separate.

## Assignment-only delegation

An explicit Business Unit assignment create/edit request is owned by
[Manage Expense Report Audit and Receipt Rule Assignments](../manage-expense-report-audit-and-receipt-rule-assignments/SKILL.md).
This task supplies the native owning package for `AUDIT_RULE` only. Apply the
assignment skill's mapping, reference/history, interval and preservation gates;
use this task's exact template, fresh baseline and Run Book task identity for
Core Data Loader. Rule-definition requests retain this skill's existing scope.
Mixed definition and assignment changes are unsupported by this delegation.
Every definition member must remain byte-for-byte identical to the baseline;
only the declared assignment child may change. Qualification failures remain
blockers unless explicitly waived for the current nonproduction test; this
delegation supplies no waiver or approval and authorizes no security changes.
