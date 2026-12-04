---
skill_id: "erp.project-financial-management.project-foundation.submit-process-to-refresh-resource-breakdown-structure-element-names"
name: "Submit Process to Refresh Resource Breakdown Structure Element Names Setup Task Guidance"
description: "Refresh cached component names used in resource combinations after a source-resource rename, with explicit approval of the environment-wide effect."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS"
task_name: "Submit Process to Refresh Resource Breakdown Structure Element Names"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "ESS"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "process_request"
  - "approved_ess_delegation_or_bound_acceptance_receipt"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "ess_execution_result"
  - "ess_attempt_ledger_and_acceptance_receipt"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.ess-job-submitter"
  - "schemas/ess-delegation-contract.schema.json"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/current/"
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
  - "Attempts duplicate cached-name cleanup and element-reference repointing with intermediate commits, then globally rebuilds translated cached names from source resources."
  - "Writes task-local plans, previews, validation, exclusive durable ESS attempt ledgers and acceptance/status receipts under the selected project artifacts."
required_privileges:
  - "Privilege to schedule and monitor Submit Process to Refresh Resource Breakdown Structure Element Names in the selected target"
  - "Read access through documented non-UI APIs, extracts or existing reports"
---

# Submit Process to Refresh Resource Breakdown Structure Element Names

## Purpose

Refresh cached component names used in resource combinations after a source-resource rename, with explicit approval of the environment-wide effect.

## Runtime channel restriction

Runtime must never use Chrome, browser automation or native UI for discovery, parameter selection, prerequisite checks, submission, status or output retrieval. UI references are development evidence only. Use documented non-UI operations and matching core authentication. The built-in core Fusion login script may open the authorization page for authentication only. Local graph readiness does not establish privileges or live execution success.

## Scope and route

This is an environment-wide process with zero business parameters. It cannot be restricted to a Business Unit, project, RBS, resource, language or effective date. No saved rename, stale-name fixture, reporting profile or independent before/after check is required for submission.

Use this task's `scripts/run_approved_process.py` adapter for every submission and
status check. Both paths invoke the documented core.fusion-api.ess-job-submitter
command across a subprocess boundary; the task never imports framework Python
modules or calls internal functions. It owns its fixed payload validation,
approval binding and durable recovery identity; Core owns authentication, HTTP,
request-ID extraction and polling. Submission uses --submit-only and tracking
uses --request-id with no payload. The task checks the configured target before and after dispatch and validates
the returned environment and host using the supported --properties contract.
No unpublished Core options are required. No command is retried by this adapter. CSV export/import is not supported. No FSM migration,
FBDI, HDL or direct business-object CRUD route is selected.

## Preparation and execution

1. Load the exact task registry and the six linked resources below. Require readiness ready, validate every reachable node, source anchor, prerequisite and transition, and stop on missing or inconsistent evidence. Follow the task-local graph only; it grants no live approval. The shipped registry is compiled during authoring; runtime never needs authoring tools.
2. For submit, validate inputs, target and environment-wide impact. Follow the compiled preparation graph through its design node, then construct and validate the payload at its preparation gate. For resume, require the adapter's bound accepted ledger or an identical receipt copy with a positive request ID and matching project/target/task/job; never create a replacement request.
3. At the preparation gate, prepare the exact JSON request below using resolved values and allocate distinct task-local payload, preview and receipt paths under the existing selected project's artifacts. Run the adapter's local `preview` command below. It checks fixed payload shape and returns valid=true, network_call_made=false and the canonical payload digest; it does not establish business readiness, privileges, references or approval.
4. Show target, complete payload, environment-wide impact, defaults and immutable payload_sha256. Obtain normal execution approval immediately before the core submit step. Changes invalidate approval.
5. Submit the validated approved_submission envelope through the task adapter's `submit` command. It freezes the approved payload, consumes the derived durable approval identity before authentication/POST and persists any accepted request ID before writing the separate output receipt. Submit never polls. A lost response or failed receipt requires reconciliation, never replay of that approval.
6. Use the task adapter's GET-only `resume` command with the bound accepted ledger or identical receipt copy. Require matching returned request ID and reject conflicting returned job identity. If the response omits jobDefinitionId, bind the job through the authoritative acceptance receipt and disclose that evidence source before interpreting Core's result. Bounded polling and Core's classifier remain unchanged; reconcile discrepancies without resubmission or a success override. Inspect retained output when available and report any coverage limitation.
7. Record status, stage, task code/name, target, failure class if any, request ID, expected/observed job, receipt paths and next action. Preserve unrelated configuration.

## Request contract

Fusion enforces scheduling and monitoring access during execution. Do not require advance privilege evidence, a role-confirmation question or a separate privilege lookup. The manifest's required privileges are reference guidance to explain only when explicitly asked. Delegate monitoring and failure diagnostics to Core ESS; explain the returned job error reason without inferring a privilege issue from status alone.

application is FscmEss; product is PJF. The fixed jobDefinitionId is JobDefinition://oracle/apps/ess/projects/foundation/resources/PjfRbsRefreshResourceNames.

There are zero business arguments. Omit requestParameters entirely. Reject supplied BU, organization, project, RBS, language and date selectors.

Synthetic example only; no example identity is a verified target fixture.

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/projects/foundation/resources/PjfRbsRefreshResourceNames",
  "application": "FscmEss",
  "product": "PJF"
}
```

## Local preview and approved delegation

The task adapter's `preview` command validates the fixed job, application,
product and exact parameterless payload locally without invoking a framework
command. It records valid=true, network_call_made=false and SHA-256 of UTF-8 JSON
with sort_keys=True, separators=(",", ":") and ensure_ascii=True. Core validates
the payload independently during submission. A preview does not establish live
privileges or execute the job; never submit as a preview.

After actual workflow approval and unchanged target and payload checks, create an approved_submission envelope conforming to schemas/ess-delegation-contract.schema.json version 1.0: exact task_name/task_code, selected fusion_environment_context, positive execution_options wait_seconds=300 and poll_interval_seconds=10 unless valid bounded overrides were supplied, approval explicit_submission_approval=true and approved_payload_sha256 matching the preview, fixed job_contract, and unchanged request_payload. Additionally require audit_context.project_id and audit_context.approval_reference identifying the actual workflow approval. An envelope or nonblank reference is not independent proof of human consent. The task adapter validates these bindings and freezes the payload into a private temporary file for the Core command. Core does not replay new submissions on 401/403. Read-only auth retry remains framework-owned.

Keep payloads, previews, envelopes and new output receipts under the selected project's artifacts. The adapter derives a mode-0600 durable ledger at project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/ess-attempts/{approval_identity}.json. Its identity binds task, target and actual approval reference, independently of envelope/output filenames. Exclusive durable consumption precedes authentication/POST; changing output or copying the envelope cannot reuse the approval. Accepted request identity is durably persisted before output. On storage failure preserve the CLI's sanitized known request ID and reconcile; do not resubmit. After tracking, missing or mismatched returned request identity or a conflicting returned job identity fails verification even when scheduler state says SUCCEEDED. A missing jobDefinitionId alone is not a conflict when the authoritative acceptance receipt supplies the job binding.

## Task adapter commands

Run from the repository root with task-local file paths substituted.

```bash
python3 -B pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/scripts/run_approved_process.py preview --payload-file <project-artifacts>/request.json --project-id <selected-project-id> --properties <selected-properties> --output <project-artifacts>/preview.json
# Only after exact runtime approval:
python3 -B pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/scripts/run_approved_process.py submit --delegation-file <project-artifacts>/approved-submission.json --properties <selected-properties> --output <project-artifacts>/submission.json
# GET-only tracking from the accepted ledger or an identical receipt copy:
python3 -B pillars/erp/project-financial-management/project-foundation/submit-process-to-refresh-resource-breakdown-structure-element-names/scripts/run_approved_process.py resume --receipt <accepted-ledger-or-receipt.json> --properties <selected-properties> --output <project-artifacts>/status.json --wait-seconds 300 --poll-interval 10
```

All output paths must be distinct, unused and inside the selected project's artifacts with existing parent directories. `resume --wait-seconds 0` performs one status read without waiting; a positive wait budget enables bounded GET-only polling. Resume requires the saved authoritative acceptance binding, not a bare request ID or a newly invented envelope. No resume command can submit a payload. Core classifier behavior is unchanged; exit status alone does not establish business verification. The status workflow uses --request-id, --full-status and a private temporary --output file; only allowlisted identity/status fields and redacted error details are retained. Temporary full responses are removed after parsing, including on failure. Classification disagreements remain explicit and never trigger a submission.

## Independent verification

Independent business readback is not a prerequisite or an automatic step. A terminal scheduler success establishes completion of that request only; it does not prove individual cached names or duplicate cleanup. Report any independently obtained evidence separately and never claim field-level verification without it.

| Outcome | Evidence required |
|---|---|
| PREVIEW_READY | Local graph and immutable payload preview passed; no runtime approval or submission implied. |
| ACCEPTED or PENDING | Captured request ID and latest status only; no business completion claim. |
| TERMINAL_SUCCESS | Matching request/job identity and terminal-success receipt; independent business checks remain separate. |
| VERIFIED | Independently obtained business assertions passed, with exact coverage disclosed. |
| NO_EFFECT | Available process output reports no work; do not claim a business change. |
| FAILED_VERIFICATION or PARTIAL | An independently performed assertion failed, output reported errors, or committed effects remain unreconciled. |

## Resource read order

- [ora_input_validation.md](ora-resource/ora_input_validation.md)
- [ora_defaulting_rules.md](ora-resource/ora_defaulting_rules.md)
- [ora_dependency_readiness.md](ora-resource/ora_dependency_readiness.md)
- [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md)
- [ora_design_enforcement.md](ora-resource/ora_design_enforcement.md)
- [ora_error_handling.md](ora-resource/ora_error_handling.md)

## Happy-path test

For a controlled test, select a sandbox, preview the zero-parameter request and environment-wide impact, obtain approval, submit once and retain the receipt and terminal status. Any separate business verification must disclose its evidence and coverage.

## Operational policies

| Policy | Contract |
|---|---|
| failure_modes | Classify input_validation, catalog_or_metadata_mismatch, auth_expired_or_invalid, authorization_or_privilege, transport_or_environment, fusion_api_error, process_timeout, process_failed, artifact_persistence or approval_blocker. Invalid business readback is a failed verification, never success. |
| preflight_checks | Check exact task/target, environment-wide scope, payload, writable task-local receipt paths and checksum approval before business effects. |
| retry_policy | The task dispatches the supported Core command once and adds no retry. Core owns its documented authentication/retry policy. Preserve consumed approval and known acceptance. Do not change route, rerender a write-triggering report or rebuild configuration automatically. GET-only resume uses the same bound accepted request. |
| timeout_policy | Default 300-second wait and 10-second poll interval. Return PENDING with request ID, job/target, latest state/phase/error, elapsed wait and one resume action; stop polling at the bound. |
| diagnostic_outputs | Persist redacted adapter receipts and task validation/audit summaries under the active project with stage, failure class, external request ID, ECID when returned, artifact refs, checks and next action. |
| rollback_or_recovery | No automatic rollback is promised. Reconcile current state and any partial commits before preparing a separately approved corrective request. |
| error_redaction | Never print or persist credentials, tokens, authorization headers, token-cache contents, private keys or tenant secrets. Keep protected payloads out of tracked skill files. |
| approval_gates | Local preparation is allowed. Live submission, any additional mutating verification, corrective configuration change and retry require their own exact current runtime approval. |

## Oracle guidance

- [Oracle 26D resource-name guidance, printed page 103](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/implementing-project-financial-management-and-grants-management.pdf#page=115)

Release check (2026-11-12): Oracle's Project Management entry point resolves
to 26D. The resource-name topic was verified in that release's PDF. This public
guidance explains the business purpose; the fixed task contract and supported
Core ESS workflow govern Scheduler payloads and job identity. Offline tests do
not establish target execution or field-level business verification.
