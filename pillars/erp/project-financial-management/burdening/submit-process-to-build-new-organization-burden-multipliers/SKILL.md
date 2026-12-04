---
skill_id: "erp.project-financial-management.burdening.submit-process-to-build-new-organization-burden-multipliers"
name: "Submit Process to Build New Organization Burden Multipliers Setup Task Guidance"
description: "Resolve the expenditure organization and submit the process to build inherited burden multipliers."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS"
task_name: "Submit Process to Build New Organization Burden Multipliers"
parent_skill_id: "erp.project-financial-management.burdening"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "ESS"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "process_request"
  - "workflow_rest_preflight_evidence"
  - "optional independent verification evidence"
  - "approved_ess_delegation_or_bound_acceptance_receipt"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "ess_execution_result"
  - "ess_attempt_ledger_and_acceptance_receipt"
  - "business_verification_result"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/current/"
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
  - "Builds persistent compiled multiplier sets for eligible organizations and versions, can mark actual revisions for recosting, and commits per version; later failure can leave earlier versions committed."
  - "Writes task-local plans, previews, validation, exclusive durable ESS attempt ledgers and acceptance/status receipts under the selected project artifacts."
required_privileges:
  - "Privilege to schedule and monitor Submit Process to Build New Organization Burden Multipliers in the selected target"
  - "Read access through documented non-UI APIs, extracts or existing reports"
---

# Submit Process to Build New Organization Burden Multipliers

## Purpose

Build missing inherited burden multipliers after an organization is added to the hierarchy. Independent business verification is optional and is reported separately.

## Runtime channel restriction

Runtime must never use Chrome, browser automation or native UI for discovery, parameter selection, prerequisite checks, submission, status, output retrieval or independent readback. UI references are development evidence only. Use documented, target-verified non-UI operations. Require matching unexpired core authentication before business calls. The user permits the built-in core Fusion login script to open the authorization page automatically for authentication only. Never navigate or automate that page through browser/UI tools. Once authenticated, all business discovery, mutation, status and verification remain non-UI. Local graph readiness is not live execution success. Reporting profiles and independent business verification are not submission prerequisites; never install a report as a runtime fallback.

## Scope and route

The request selects the resolved expenditure organization; there is no
schedule-version selector. The routine confirmation names the process, selected
organization and configured environment, with the exact payload available for
review. Do not append generic hierarchy/version uncertainty, commit/recosting
warnings or tracking intervals to this confirmation. Mention a specific material
business impact concisely when current evidence establishes it and it affects
the user's decision.

Use this task's `scripts/run_approved_process.py` adapter. Its `resolve` command
calls the documented core.fusion-api.rest-api-client command for read-only
organization identity lookup. Its `submit` and `resume` commands call the
documented core.fusion-api.ess-job-submitter command across a subprocess boundary;
the task never imports framework Python modules or calls internal functions.
The task owns its fixed argument checks, approval binding and durable recovery
identity; Core owns authentication, HTTP, request-ID extraction and polling.
Submission uses `--submit-only`; tracking uses `--request-id` with no payload.
The task checks the configured target before dispatch and after the command,
and validates the returned environment and host. It uses the supported
`--properties` option; no unpublished Core options are required. No
command is retried by this adapter. CSV export/import is not supported. Its
separate non-CSV migration operation is excluded from this process route.

## Organization lookup REST preflight

The owning workflow selects the version for this task's organization lookup
using the following policy before calling the adapter:

1. Adopt the selected Core REST client's documented version policy when it
   explicitly applies to this endpoint. A policy belonging only to another
   client, such as Data Loader or Run Book, is not inherited automatically.
2. Honor an explicitly supplied version for this run when it does not conflict
   with that applicable Core policy or established target capability evidence.
3. When neither selects a version, use this task's reviewed fallback of **9**.
   This task explicitly selects that fallback for its lookup workflow; this is
   a task-local exception to the offering preflight's prohibition on independent
   pillar defaults. All other
   [REST compatibility preflight](../../references/rest-query-compatibility.md)
   checks remain applicable.

Fallback source: Oracle's
[Set the REST Framework Version, Common Features 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Setting_the_REST_Framework_Version.html),
reviewed 2026-11-12, documents versions 1 through 9 and recommends the latest
version appropriate to the client's requirements. The
[organization lookup contract, Project Management 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectclassifiedorganizationslov-get.html)
supports the header without mandating a numeric version. Version 9 is this
skill's chosen fallback, not Oracle's server default or proof of the selected
target's capabilities. During skill maintenance, review the latest available
Oracle documentation and test compatibility before changing the fallback and
its source release. Do not discover or adopt a newer version automatically
during execution.

The workflow prepares the preflight record from that selection without asking
the business user for a technical version when a policy or fallback resolves it.
Record selection source (applicable Core policy, explicit run instruction, or
task fallback) and the actual source reference in evidence_reference. For the
fallback, reference this section and the Oracle source above. Do not claim a
Core requirement or discovered target capability when neither was established.
An absent Core default alone does not block preparation. An explicit policy or
established target incompatibility blocks the lookup with the specific conflict;
do not silently downgrade or bypass it.

Persist the non-secret evidence inside the selected project's artifacts and pass
`--rest-preflight-file` to `resolve`. The JSON must contain `environment`,
`restBaseUrl`, `rest_framework_version` (the selected positive integer or decimal
string) and `evidence_reference` (the actual workflow/client contract or discovery
evidence reference). The adapter validates the target and forwards that exact
value as `--header REST-Framework-Version=<selected-value>` on every page.
It records the selected version and evidence with the resolved organization.
Never guess a version or populate evidence solely to make validation pass.
The adapter still requires the prepared evidence file; it does not infer policy
from repository files or silently default a missing file. Missing, malformed or
conflicting evidence blocks only this lookup. ESS follows its own
Scheduler contract and receives no ADF version header.

## Preparation and execution

1. Load the exact task registry and the six linked resources below. Require readiness ready, validate every reachable node, source anchor, prerequisite and transition, and stop on missing or inconsistent evidence. Follow the task-local graph only; it grants no live approval. The shipped registry is compiled during authoring; runtime never needs authoring tools.
2. For submit, resolve the exact active expenditure organization identity via the declared non-UI lookup and validate the target. A profile, baseline, saved prerequisite evidence and assertion matrix are not required for submission. Follow the compiled preparation graph through its design node, then construct and validate the payload at its preparation gate. For resume, require the adapter's bound accepted ledger or an identical receipt copy with a positive request ID and matching project/target/task/job; never create a replacement request.
3. At the preparation gate, prepare the exact JSON request below using resolved values and allocate distinct task-local payload, preview and receipt paths under the existing selected project's artifacts. Run the adapter's local `preview` command below. It checks fixed payload shape and returns valid=true, network_call_made=false and the canonical payload digest; it does not establish business readiness, privileges, references or approval.
4. Show a concise confirmation of the process, selected organization and target environment. Present the complete payload and immutable payload_sha256 directly or through a linked immutable preparation artifact for review. Do not add the generic technical notes below or tracking defaults to the routine confirmation. Obtain normal execution approval immediately before the core submit step. Changes invalidate approval. Do not create prerequisites or run a mutating report for discovery.
5. Submit the validated approved_submission envelope through the task adapter's `submit` command. It freezes the approved payload, consumes the derived durable approval identity before authentication/POST and persists any accepted request ID before writing the separate output receipt. Submit never polls. A lost response or failed receipt requires reconciliation, never replay of that approval.
6. Use the task adapter's GET-only `resume` command with the bound accepted ledger or identical receipt copy. Require matching returned request ID and raw-status job identity before interpreting Core's terminal/success result. Bounded polling and Core's classifier remain unchanged; reconcile discrepancies without resubmission or a success override. Inspect retained process output when available and disclose any coverage limitation. Independent readback is optional. Never rerender a write-triggering report or use UI as a fallback.
7. Record status, stage, task code/name, target, failure class if any, request ID, expected/observed job, receipt paths, available evidence, coverage and next action.

## Request contract

application is FscmEss; product is PJF. The fixed jobDefinitionId is JobDefinition://oracle/apps/ess/projects/foundation/setup/burdenRates/BuildNewOrganizationMultipliersJob.

The customer may supply only the Project Expenditure Organization name. Run the
adapter's `resolve` command through the active `PA_EXPENDITURE_ORG` lookup in
ora_reference_lookups.md. It follows all pages, matches the exact supplied name
or ID and requires one distinct identity. A Business Unit ID or `PA_PROJECT_ORG`
classification is not a substitute. If both name and ID are supplied they must
match. Use its resolved ID and exact name in the two ordered arguments below.
The owning workflow must complete this step before preview; `submit` does not
repeat the lookup or silently change approved arguments. Classification
establishes identity, not burden eligibility or hierarchy readiness.

Numbers are validated as integers locally, then serialized as canonical decimal strings. Every positional argument uses paramType STRING, including IDs and worker controls. Preserve the model order; display-name arguments do not replace numeric identities.

| Position | Input | Validation | Scheduler name | Type |
|---|---|---|---|---|
| 1 | OrganizationId | positive integer, at most 18 decimal digits | submit.argument1 | STRING |
| 2 | OrganizationName | nonblank exact selected name, at most 240 characters | submit.argument2 | STRING |

Synthetic example only; no example identity is a verified target fixture.

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/projects/foundation/setup/burdenRates/BuildNewOrganizationMultipliersJob",
  "application": "FscmEss",
  "product": "PJF",
  "requestParameters": [
    {
      "name": "submit.argument1",
      "paramType": "STRING",
      "value": "900000001"
    },
    {
      "name": "submit.argument2",
      "paramType": "STRING",
      "value": "Example New Child Organization"
    }
  ]
}
```

## Local preview and approved delegation

The task adapter's `preview` command validates the fixed job, application,
product and exact argument shape locally. It records valid=true,
network_call_made=false and SHA-256 of UTF-8 JSON with sort_keys=True,
separators=(",", ":") and ensure_ascii=True. It invokes no framework command.
Core independently validates the payload during submission. A preview is not
proof of reference identity or business readiness; never submit as a preview.

After actual workflow approval and unchanged target, organization identity and payload checks, create an approved_submission envelope conforming to schemas/ess-delegation-contract.schema.json version 1.0: exact task_name/task_code, selected fusion_environment_context, positive execution_options wait_seconds=300 and poll_interval_seconds=10 unless valid bounded overrides were supplied, approval explicit_submission_approval=true and approved_payload_sha256 matching the preview, fixed job_contract, and unchanged request_payload. Additionally require audit_context.project_id and audit_context.approval_reference identifying the actual workflow approval. An envelope or nonblank reference is not independent proof of human consent. The task adapter validates these bindings and freezes the payload into a private temporary file for the Core ESS command. Core does not replay new submissions on 401/403. Read-only retries remain framework-owned.

Keep payloads, previews, envelopes and new output receipts under the selected project's artifacts. The adapter derives a mode-0600 durable ledger at project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/ess-attempts/{approval_identity}.json. Its identity binds task, target and actual approval reference, independently of envelope/output filenames. Exclusive durable consumption precedes authentication/POST; changing output or copying the envelope cannot reuse the approval. Accepted request identity is durably persisted before output. On storage failure preserve the CLI's sanitized known request ID and reconcile; do not resubmit. After tracking, missing or mismatched raw request/job identity fails verification even when scheduler state says SUCCEEDED.

## Task adapter commands

Run from the repository root with task-local file paths substituted.

```bash
# Read-only identity resolution; supply --organization-id as well when known:
python3 -B pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/scripts/run_approved_process.py resolve --organization-name "Example New Child Organization" --project-id <selected-project-id> --properties <selected-properties> --rest-preflight-file <project-artifacts>/rest-preflight.json --output <project-artifacts>/organization-identity.json
python3 -B pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/scripts/run_approved_process.py preview --payload-file <project-artifacts>/request.json --project-id <selected-project-id> --properties <selected-properties> --output <project-artifacts>/preview.json
# Only after exact runtime approval:
python3 -B pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/scripts/run_approved_process.py submit --delegation-file <project-artifacts>/approved-submission.json --properties <selected-properties> --output <project-artifacts>/submission.json
# GET-only tracking from the accepted ledger or an identical receipt copy:
python3 -B pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/scripts/run_approved_process.py resume --receipt <accepted-ledger-or-receipt.json> --properties <selected-properties> --output <project-artifacts>/status.json --wait-seconds 300 --poll-interval 10
```

All output paths must be distinct, unused and inside the selected project's artifacts with existing parent directories. `resume --wait-seconds 0` performs one status read without waiting; a positive wait budget enables bounded GET-only polling. Resume requires the saved authoritative acceptance binding, not a bare request ID or a newly invented envelope. No resume command can submit a payload. Core classifier behavior is unchanged; exit status alone does not establish business verification.

## Independent verification

Independent business readback is optional and is not a prerequisite or automatic
step. Scheduler success proves only the request's terminal status, not that any
multipliers were built. Report separately supplied independent business evidence
with its exact coverage. This task does not install reports, invoke internal
framework report functions or alter schedules to manufacture a fixture.

| Outcome | Evidence required |
|---|---|
| PREVIEW_READY | Local graph and immutable payload preview passed; no runtime approval or submission implied. |
| ACCEPTED or PENDING | Captured request ID and latest status only; no business completion claim. |
| TERMINAL_SUCCESS | Matching request/job identity and terminal-success receipt; independent business checks remain separate. |
| VERIFIED | The declared before/after business assertions passed independently, with exact coverage disclosed. |
| NO_EFFECT or NO_CHANGE_REQUIRED | No demonstrated requested delta, or baseline already matched; never relabel as an update/build success. |
| FAILED_VERIFICATION or PARTIAL | A required assertion failed, output reported errors, or committed effects remain unreconciled. |

## Resource read order

- [ora_input_validation.md](ora-resource/ora_input_validation.md)
- [ora_defaulting_rules.md](ora-resource/ora_defaulting_rules.md)
- [ora_dependency_readiness.md](ora-resource/ora_dependency_readiness.md)
- [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md)
- [ora_design_enforcement.md](ora-resource/ora_design_enforcement.md)
- [ora_error_handling.md](ora-resource/ora_error_handling.md)

## Happy-path test

In a sandbox, supply an expenditure organization name, resolve its ID using the active classification lookup, preview the selected action and exact payload, obtain approval, submit once and retain terminal status. Disclose any separately obtained business verification and its coverage.

Record each concrete sandbox run and its exact coverage under the owning project. Local validation and this example do not establish execution success for another organization or target.

## Operational policies

| Policy | Contract |
|---|---|
| failure_modes | Classify input_validation, catalog_or_metadata_mismatch, auth_expired_or_invalid, authorization_or_privilege, transport_or_environment, fusion_api_error, process_timeout, process_failed, artifact_persistence or approval_blocker. Invalid business readback is a failed verification, never success. |
| preflight_checks | Check exact task/target, active expenditure organization identity, payload, writable task-local receipt paths and checksum approval before business effects. Do not represent unverified business prerequisites as established. |
| retry_policy | The task dispatches the supported Core command once and adds no retry. Core owns its documented authentication/retry policy. Preserve consumed approval and known acceptance. Do not change route, rerender a write-triggering report or rebuild configuration automatically. GET-only resume uses the same bound accepted request. |
| timeout_policy | Default 300-second wait and 10-second poll interval. Return PENDING with request ID, job/target, latest state/phase/error, elapsed wait and one resume action; stop polling at the bound. |
| diagnostic_outputs | Persist redacted adapter receipts and task validation/audit summaries under the active project with stage, failure class, external request ID, ECID when returned, artifact refs, checks and next action. |
| rollback_or_recovery | No automatic rollback is promised. Reconcile current state and any partial commits before preparing a separately approved corrective request. |
| error_redaction | Never print or persist credentials, tokens, authorization headers, token-cache contents, private keys or tenant secrets. Keep protected payloads out of tracked skill files. |
| approval_gates | Local preparation is allowed. Live submission, any additional mutating verification, corrective configuration change and retry require their own exact current runtime approval. |

## Oracle guidance

Maintainer context, not routine confirmation text: matching compiled schedule
versions may involve related ancestors or descendants; versions can commit
separately and revisions may be marked for recosting. Do not promise atomic
rollback. Oracle recommends running the parent before the child. Use these
details when answering a specific question, explaining an observed failure or
discussing a material impact supported by current evidence. Report a timeout
with the actual request ID and status; do not announce polling defaults on
every submission.

- [Oracle 26D burden process guidance, printed pages 122–123](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/implementing-project-financial-management-and-grants-management.pdf#page=134)
- [Oracle classified organization lookup](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectclassifiedorganizationslov-get.html)

The Oracle Project Management landing page selected 26D when checked on
12 November 2026. The process topic was verified in that release's PDF because
the corresponding HTML topic was unavailable. Public documentation describes
business behavior; this task's fixed Scheduler argument mapping remains its
existing execution contract and still requires target execution evidence.
