---
skill_id: "erp.financials.general-ledger.review-and-submit-accounting-configuration"
name: "Review and Submit Accounting Configuration Setup Task Guidance"
description: "Coordinates implicit DAS definitions through Manage Data Access Sets, a fresh unchanged primary-ledger FSM export/import, and scoped AccountingConfigSetup ESS submission or resume with verified stage checkpoints."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_REVIEW_AND_SUBMIT_ACCOUNTING_CONFIGURATION"
task_name: "Review and Submit Accounting Configuration"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "verification"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.5.2"
inputs:
  - "primary_ledger_name"
  - "requested_scope"
  - "secondary_ledger_name"
  - "fusion_environment_context"
  - "project_id"
  - "execution_intent"
  - "execution_options"
  - "request_id"
  - "orchestration_checkpoint"
  - "validation_stage"
  - "roundtrip_context"
outputs:
  - "implicit_definition_result"
  - "primary_ledger_roundtrip_receipt"
  - "orchestration_checkpoint"
  - "scoped_export_receipt"
  - "lov_resolution"
  - "ledger_options_validation"
  - "ess_request_payload"
  - "execution_preview"
  - "ess_submission_checkpoint"
  - "ess_execution_result"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.general-ledger.manage-data-access-sets"
  - "core.data-loader"
  - "core.runbook"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
uses_core:
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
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
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/review-and-submit-accounting-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/review-and-submit-accounting-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/review-and-submit-accounting-configuration/current/"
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
  - "Queries read-only Fusion ledger, accounting-calendar, and chart-of-accounts LOV resources."
  - "Creates missing implicit DAS definitions through the companion skill and core.data-loader."
  - "Exports the scoped primary ledger after DAS verification and re-imports the unchanged ZIP through core.data-loader."
  - "Creates filtered Specify Ledger Options export processes after exact-payload approval."
  - "Submits Complete Accounting Configuration through the Fusion ESS Scheduler after a separate exact-payload approval."
  - "Creates fresh scoped options exports for preflight, final ESS evidence, and post-submit verification."
  - "May refresh the approved OAuth access-token cache outside the repository through invoked core skills."
required_privileges:
  - "Fusion privileges to read ledger, accounting-calendar, and chart-of-accounts LOVs"
  - "Fusion privileges to run and download Setup Task CSV exports"
  - "FSM import and Data Loader privileges for Manage Data Access Sets and Manage Primary Ledgers"
  - "Fusion privileges to submit and monitor Complete Accounting Configuration"
---

# Review and Submit Accounting Configuration

## Purpose

Use this skill to complete one exact General Ledger accounting configuration.
The enclosing workflow ensures implicit DAS definitions through
[Manage Data Access Sets](../manage-data-access-sets/SKILL.md), freshly exports
and re-imports the unchanged primary ledger, then validates current ledger
options and submits the fixed `AccountingConfigSetup` ESS request through
`core.fusion-api.ess-job-submitter`.

The Data Loader mode is FSM for this task's unchanged-ledger import stage.
Final accounting-configuration submission remains a separate ESS operation
through the existing ESS submitter.

This is the FSCR migration sequence carried forward from `erp_demo`. Oracle's
[26D Data Access Sets guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/data-access-sets.html)
describes product-created implicit sets; it does not prescribe this FSM
round-trip sequence. Requalify target-dependent behavior using current templates
and import evidence. Correct missing ledger options or relationships in their
owning tasks; this workflow re-imports ledger bytes unchanged.

## Required Inputs

| Input | Required | Contract |
|---|---|---|
| Primary ledger name | Yes | Exact, case-sensitive Fusion ledger name. This is also the accounting-configuration root used by the filtered export. |
| Requested scope | Yes | `primary-only`, `configuration`, `primary-and-related`, or `single-secondary`. |
| Secondary ledger name | Conditional | Required only for `single-secondary`; the parent primary ledger name remains required. |
| Fusion environment | Yes | One exact configured environment; preview and approval are environment-bound. |
| Project ID | Yes for live work | Durable receipts, diagnostics, request ID, status, and token usage are recorded without credentials or token contents. |
| Execution intent | Yes | `preview`, `execute`, or resume by an existing positive `request_id`. |
| Orchestration checkpoint | On resume | Same project/environment, exact ledger IDs/names, scope, stage receipts and accepted external request IDs. Never a substitute for current identity or approval. |
| Validation stage | Workflow-selected | `primary-ledger-roundtrip` for the owned loader import; `ess` for final submission checks. Do not ask the user to select this internal stage. |
| Round-trip context | Ledger import only | Original scoped export, exact primary/project/environment, verified DAS evidence and immutable archive fingerprint. |
| Execution options | No | Bounded `wait_seconds` and `poll_interval`; defaults come from the ESS core skill. |

Do not accept only a secondary-ledger name. The ESS job always derives the
accounting configuration from `PRIMARY_LEDGER_ID`, including in
`SECONDARY_LEDGER` mode.

## Scope Semantics

| Requested scope | `FROM_PAGE` | Primary values | Secondary values | Runtime meaning |
|---|---|---|---|---|
| `primary-only` | `REVIEW_SUBMIT` | Populated | Seven empty strings | Allowed only when the filtered configuration contains no `SECONDARY` or `ALC` candidate row. |
| `configuration` | `REVIEW_SUBMIT` | Populated | Seven empty strings | The job processes the primary and independently resolves every eligible related ledger in the configuration. |
| `primary-and-related` | `REVIEW_SUBMIT` | Populated | Seven empty strings | Same payload as `configuration`; require at least one related candidate so the requested meaning is not misleading. |
| `single-secondary` | `SECONDARY_LEDGER` | Populated | Populated from one exact `SECONDARY` row | Completes one exact secondary-ledger branch; never select an `ALC` row. |

`REVIEW_SUBMIT` has no supported “primary plus selected secondaries” array.
Never send one parent request per secondary. Eligible `SECONDARY` and `ALC`
relationships are discovered by the job; balance-only and self-relations are
excluded by product logic. Because the filtered options export does not prove
relationship-level eligibility, `primary-only` fails closed whenever any
related candidate appears.

## Resource Read Order

For this task's ESS contract, load this `SKILL.md` and its task-local
`ora-resource/` package. Invoked companion tasks load their own contracts.
For a new request, read these resources in order:

1. `ora_input_validation.md`
2. `ora_dependency_readiness.md`
3. `ora_reference_lookups.md`
4. `ora_defaulting_rules.md`
5. `ora_design_enforcement.md`
6. `ora_error_handling.md`
7. `ora_rule_registry.json`

The complete export, LOV, ESS envelope, ordered 40-parameter mapping,
submission, polling, and recovery contracts are maintained in those files.
Do not look for task-local `references/`, `scripts/`, or `tests/` directories.

## Workflow

The task registry validates local readiness; cross-task orchestration stays in
this manifest. Read and plan each invoked task's own resources. Persist a
checkpoint before the next side effect. A preview performs only the selected
read/approved export steps and describes remaining work; it must not import a
DAS, re-import a ledger, submit ESS, or fabricate prerequisite receipts.

For every options or primary-ledger export below, follow the
[existing-framework export procedure](../manage-data-access-sets/ora-resource/ora_reference_lookups.md#task-export-receipts):
create through the shared task-export helper and use the existing core REST
client for exact-result verification and download. No shared/core edits are
prerequisites for this workflow.

1. Enter through the implementation router with one project and environment.
   Preserve ledger names exactly, including case and whitespace; reject empty
   or whitespace-only names. If a positive ESS `request_id` already exists,
   take the resume path below before starting any prerequisite work.
2. Resolve the exact PRIMARY ledger with the declared REST client. Create and
   inspect a scoped `GL_SPECIFY_LEDGER_OPTIONS` export through the shared export
   skill. Verify its terminal status, metadata, required members, exact root
   and scoped ledger rows. Apply all scope and mandatory-options rules in the
   resources before any setup import. For `single-secondary`, prove the exact
   SECONDARY belongs to this primary; ALC is not a secondary target.
   For configuration-wide modes, return every scoped child options issue to
   its owning setup task before proceeding; do not silently omit a child.
3. Preflight the selected project/active Run Book and generated task contexts
   for `GL_MANAGE_DATA_ACCESS_SETS` and this task.
   If a task is missing, use the router/project/core.runbook supported task-add
   workflow and its approval before loading. Never invent a task sequence or
   reuse another task's context. Regenerate stale task context through core.runbook
   when it predates this task's FSM import stage; never edit the context by hand.
   Do not reopen a readiness choice already made
   for the same project scope; route material scope changes through core.
4. For a new execute request, call
   [Manage Data Access Sets](../manage-data-access-sets/SKILL.md) with the
   values in the implicit companion contract below. Once DAS completes
   successfully, continue directly to step 5 and then the ESS submission steps.
   This handoff is automatic within the selected workflow: a missing companion
   receipt is work for this stage, not a requirement for the user to run DAS
   separately. Evaluate the final prerequisite receipt gate only after the
   companion returns. The companion retains its own validation and approval.
   Reconcile existing definitions and any accepted import first. Require a
   verified definition result for every explicitly supplied ledger. Pending
   linkage is acceptable here; definition failure or uncertainty is not.
5. Execute the primary-ledger round-trip contract below. Only the PRIMARY is
   re-imported, even for `single-secondary`. Verify terminal import success
   before proceeding. A verified earlier round-trip for the same checkpoint
   and unchanged identities is not repeated on resume.
6. Obtain a fresh identical-scope `GL_SPECIFY_LEDGER_OPTIONS` export after the
   verified round-trip. Revalidate scope and mandatory options, including
   retained earnings and any custom accounting-method handoff. Resolve current
   independent ledger/calendar/COA LOV triples for every populated ESS group.
   The preflight options ZIP is not final ESS evidence.
7. Evaluate the ready task plan against these receipts and current evidence.
   Assemble the exact 40-parameter request from `ora_defaulting_rules.md`.
   Show environment, scope, related candidates, prerequisite receipts, full
   payload and SHA-256 fingerprint. Disclose that completion locks foundational
   accounting-configuration choices. A missing prerequisite blocks submission.
8. Obtain exact immediate ESS approval and validate the `approved_submission`
   delegation envelope described below. Submit once through the core ESS
   submitter and persist the returned `requestId` and payload fingerprint.
   No direct REST substitute or automatic replay is allowed.
9. Track the same request with bounded polling. Require `state = SUCCEEDED`
   and `processPhase = Complete`; retain available child-request outcomes,
   errors, ECID and process logs. Failed required children prevent verified
   completion even when the parent response was successful.
10. Preview and approve a fresh same-scope options export for post-submit
    verification. Re-select the same primary/target scope, revalidate mandatory
    options, and compare ledger identities, CoA, currency, calendar/type,
    retained earnings, first period and average-balance flag with the final
    pre-submit evidence. Report any unexplained business change. Do not invent
    a completion/linkage CSV field that the current export does not expose.
    Record separate DAS
    definition, ledger re-import, ESS, and final configuration outcomes.
    Ledger linkage/effective DAS access is claimed only when independently
    verified through the companion's declared evidence route. Persist partial
    success and a safe next action if any verification remains unresolved.

## Implicit DAS Companion Contract

Call [Manage Data Access Sets](../manage-data-access-sets/SKILL.md)
(`erp.financials.general-ledger.manage-data-access-sets`) using its existing
inputs:

| Input | Value to pass |
|---|---|
| `project_context` | The active project and configured Fusion environment |
| `implementation_objective` | Create the implicit DAS definitions for the exact ledgers selected below |
| `setup_task_scope` | Manage Data Access Sets (`GL_MANAGE_DATA_ACCESS_SETS`), using its generated Run Book task context |
| `das_requests` | One request per selected ledger: `operation: create`, `mode: implicit-for-ledger`, exact `LedgerId` and `LedgerName`; no manual assignment rows |
| `current_reference_evidence` | Resolved ledger category, CoA identity/code, calendar and period type, with evidence references |
| `setup_data_artifacts` | Any existing DAS package/import evidence needed to resume the same accepted request |

The explicit `mode: implicit-for-ledger` selects the existing implicit branch;
a bare ledger name would select explicit DAS.

| Parent scope | Ordered implicit requests | Primary-ledger round-trip |
|---|---|---|
| primary-only, configuration, primary-and-related | Exact primary only | Exact primary only |
| single-secondary | Exact primary first, then the exact scoped SECONDARY | Exact primary only |

Do not infer additional implicit targets from related candidates. Configuration
ESS still resolves eligible relationships according to Scope Semantics.
For each request pass the independently resolved LedgerId, exact LedgerName,
category and CoA/calendar/type evidence. The companion owns fixed F/Y/automatic
header defaults, current existence comparison, package validation and import;
do not supply manual child assignments or recreate its mapping in this task.

Keep orchestration context in this task's checkpoint: project, environment,
requested scope, ordered ledger identities, stage and accepted request IDs.
After DAS succeeds, consume its ordinary `import_and_verification_result` and
record this task's `implicit_definition_result` with the identity, artifact
fingerprint and verification evidence. This receipt belongs to Review and
Submit; DAS needs no caller-specific inputs or return protocol.
A verified definition with outcome
`DEFINITION_CREATED_PENDING_ACCOUNTING_CONFIGURATION` is a valid prerequisite,
as is a verified identical `NO_CHANGE`. `DAS.READY` is only local pre-import
readiness and is never a remote completion receipt.

Validate the return with `verify_implicit_das_return` before the ledger export.
Imported definitions require terminal successful Data Loader/FSM evidence,
General Ledger Data Access Set/DataAccessSet log success, exact submitted
definition counts and zero failures/warnings. The companion verifies this
with verification_basis=fsm_import_log; do not require a BOSS definition read
or ledger linkage before starting the primary-ledger round-trip.
Existing definitions used as no-ops require current exact matching evidence;
no new import or historical import log is required for a verified no-op.

Once this check passes, continue automatically with the primary-ledger
round-trip below, then ESS preparation, approval, submission and monitoring.
Keep each owning service's existing approval step; do not ask the user to
invoke the next skill separately.

## Primary Ledger Round-Trip Contract

This phase belongs to Review and Submit. Its own task rules validate the
unchanged existing-ledger package; Manage Primary Ledgers creation guidance is
not invoked. Export only after all DAS definitions are verified, including
when all were no-ops. Use the existing-framework export procedure above with
this exact physical setup-task criterion:

```json
{
  "TaskCode": "GL_MANAGE_PRIMARY_LEDGERS",
  "SetupTaskCSVExportCriteria": [{
    "TaskCode": "GL_MANAGE_PRIMARY_LEDGERS",
    "BusinessObjectCode": "GL_PRIMARY_LEDGER",
    "AttributeSet": "Set1",
    "AttributeName": "PRIMARY_LEDGER_ID",
    "AttributeValue": "<resolved PRIMARY LedgerId>"
  }],
  "SetupTaskCSVExportProcess": [{"TaskCode": "GL_MANAGE_PRIMARY_LEDGERS"}]
}
```

Show the exact environment/body and obtain approval at the shared export step.
Read the exact result for that ProcessId and download through the procedure
above; save the ZIP under `project/{project_id}/exports/`.
Require task `GL_MANAGE_PRIMARY_LEDGERS`, type EXPORT, terminal success, current
metadata/header compatibility and exactly the requested PRIMARY ledger scope.
Unexpected setup scope is a blocker; never trim or edit the ZIP to hide it.
Record the export time, checksum and definition-receipt reference. Do not use a
pre-DAS export, options ZIP, a template, a secondary ID or another environment.

Set `validation_stage: primary-ledger-roundtrip` and supply `roundtrip_context`
containing the project/environment, parent checkpoint, exact PRIMARY ID/name,
verified DAS result, export criterion/ProcessId/time, original ZIP path and
SHA-256. Validate the original ZIP through the existing shared validators and
`core.data-loader` using the generated **Review and Submit Accounting
Configuration** task context and sequence. Its Task Hook selects this skill's
`GLREV.ROUNDTRIP_CHECK` branch. The ZIP retains physical task code
`GL_MANAGE_PRIMARY_LEDGERS`; the owning Run Book task remains Review and Submit.
Do not rename either identity, edit task context, run new-ledger defaults, or
rewrite exported fields. Rehash before capture and require equality with the
export SHA-256. Use the loader's immutable-artifact preview and approval;
`GLREV.ROUNDTRIP_READY` only permits that preview, not an import or ESS POST.
If the existing loader rejects the route, preserve its error and stop; do not
change another skill or waive a failed check automatically.

Monitor the accepted loader request and FSM ProcessId to terminal success,
including dataset errors and ProcessLog. Require the expected ledger object/
row counts from the validated export, zero failures and zero warnings. Persist
`primary_ledger_roundtrip_receipt` with task/environment/ledger identity,
export and captured checksums, export time, definition-receipt reference,
loader request ID, FSM ProcessId, terminal status and log references.
Successful import proves the round-trip, not `IMPLICIT_ACCESS_SET_ID`; ordinary
ledger CSVs do not expose that internal field. Do not add another primary-ledger
export solely to claim linkage. The next options export supplies ESS evidence.
Keep the parent checkpoint unfinished until the separate ESS and final
verification stages complete. Set `validation_stage: ess` for that final gate.

## Filtered Export Contract

The export criterion is built only after the exact primary ledger LOV resolves
its positive `LedgerId`:

```json
{
  "TaskCode": "GL_SPECIFY_LEDGER_OPTIONS",
  "SetupTaskCSVExportCriteria": [
    {
      "TaskCode": "GL_SPECIFY_LEDGER_OPTIONS",
      "BusinessObjectCode": "GL_PRIMARY_LEDGER",
      "AttributeSet": "Set1",
      "AttributeName": "PRIMARY_LEDGER_ID",
      "AttributeValue": "<PRIMARY_LEDGER_ID>"
    }
  ],
  "SetupTaskCSVExportProcess": [
    {"TaskCode": "GL_SPECIFY_LEDGER_OPTIONS"}
  ]
}
```

Reject any caller-supplied change to the task code, business object, attribute
set, attribute name, or criterion TaskCode. Do not use an SL ID as
`PRIMARY_LEDGER_ID`.

## LOV Contract

All calls are read-only and route through `core.fusion-api.rest-api-client`.
Escape Fusion string literals and URL-encode query values through that client;
do not concatenate an untrusted name into a URL. Use `REST-Framework-Version: 9`
and exhaust pagination before asserting exact cardinality. Validate integer IDs
before encoding their quoted Fusion query literals.

| Value | Request | Match and mapping |
|---|---|---|
| Primary or target ledger | `GET /fscmRestApi/resources/11.13.18.05/ledgersLOV` with `q=Name='<exact name>'`, `onlyData=true`, `limit=10` | Exactly one. Cross-check name, category, period set, and period type. Map `LedgerId` and `ChartOfAccountsId`. |
| Calendar | `GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV` with `q=PeriodSetName='<exact export value>'`, `onlyData=true`, `limit=10` | Exactly one row whose `PeriodType` equals export `AccountedPeriodType` and `CalendarTypeCode` is `ACCOUNTING`. Map `CalendarId`. |
| Chart of accounts | `GET /fscmRestApi/resources/11.13.18.05/chartOfAccountsLOV` with `q=StructureInstanceNumber='<validated ChartOfAccountsId>'`, `onlyData=true`, `limit=10` | Exactly one enabled row. Cross-check `StructureInstanceCode`. Payload uses `ChartOfAccountsId`/`StructureInstanceNumber`, not `StructureInstanceId`. |

Use the builder once for the primary LOV triple. In `single-secondary`, perform
and provide a second independent ledger/calendar/COA triple for the secondary.
Do not reuse primary values unless both independent matches prove equality.

## Payload Assembly and Existing Client Route

The source of truth for payload construction is the table-first contract in
`ora-resource/ora_defaulting_rules.md`. Build the envelope in memory, append
the 40 parameter objects in exact position order, serialize every parameter
value as a string, and calculate the SHA-256 fingerprint from canonical JSON
with sorted object keys and compact separators. The resource contract defines
the target-ledger rules for positions 38 through 40.

After the exact preview is approved, the caller validates an
`approved_submission` envelope against `schemas/ess-delegation-contract.schema.json`:
contract version `1.0`, this exact task name/code, environment context, bounded
execution options, `approval.explicit_submission_approval = true`, the canonical
`approval.approved_payload_sha256`, fixed job definition/application, and the
unchanged `request_payload`. Bind prerequisite receipt fingerprints in the audit
context. The core CLI accepts the request payload, not a delegation-envelope
flag; caller-side schema/approval validation must precede this existing route:

```bash
python3 core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py \
  --payload-file <transient-approved-request.json> \
  --wait-seconds <bounded-seconds> \
  --poll-interval <bounded-seconds>
```

To resume without resubmitting, invoke the same core script with
`--request-id <existing-request-id>`. The task-local resources document the
exact client boundary, response contract, approval rules, and no-replay policy.

## Resume and Retry

Persist one parent checkpoint with project/environment, requested scope, exact
ordered ledger identities, input fingerprint, current stage, companion result,
round-trip receipt, options checksum, ESS payload fingerprint/request ID,
accepted loader/FSM/export IDs and artifact references. Store stage completion
only after terminal evidence; never persist a loader's reusable runtime payload
or treat a stale preview/approval reference as approval.

| Existing state | Resume action |
|---|---|
| Positive ESS request_id | Validate same environment/job/scope from the checkpoint; track that request only. Skip DAS creation, ledger round-trip and pre-submit exports. After terminal success, perform only missing post-submit verification. |
| DAS import accepted, terminal outcome unknown | Resume companion verification of the same request; no second package/import. |
| Definitions verified, ledger export absent | Start the fresh primary export. |
| Ledger export accepted or download interrupted | Poll/recover the same ProcessId and exact result; do not create another export. |
| Ledger import accepted, terminal outcome unknown | Track the same loader/FSM request; do not re-import. |
| Ledger round-trip verified, ESS not submitted | Skip completed imports; refresh final options/LOVs, rebuild preview and obtain new ESS approval. |
| ESS success, verification incomplete | Keep ESS success and complete only the missing final checks. |
| Changed environment, project, ledger identity or scope | Do not reuse stage receipts; reconcile earlier mutations and establish a separately scoped run. |

A failed or lost mutation response is not permission to repeat it. Reconcile the
original narrow window and checkpoint through selected read-only evidence. If
no exact identity can be established, report indeterminate and stop. A failed
stage preserves all earlier successes; any later retry needs a new exact
preview/approval through its owning service. Never restart the whole chain or
roll back/remove an existing DAS automatically.

## Error Handling

Classify failures as `input_validation`, `catalog_or_metadata_mismatch`,
`auth_expired_or_invalid`, `authorization_or_privilege`,
`transport_or_environment`, `fusion_api_error`, `process_timeout`,
`process_failed`, `artifact_persistence`, or `approval_blocker`.

### Preflight and Redaction

Preflight every side effect by validating the exact environment, required
privileges, task and job identities, supported scope, current export shape,
mandatory option values, LOV cardinality and cross-checks, JSON payload shape,
safe transient/project paths, prior-request state, and the approval required
for that specific step.

Redaction is mandatory: never print credentials, Authorization headers, access
or refresh tokens, client secrets, private keys, or token-cache contents. Do
not persist those values in project diagnostics, checkpoints, or artifacts.

Refresh an eligible cached token once after a 401/403. Do not retry a final
authorization failure. Only read-only GET/status transport failures may use
bounded retries. Never automatically retry a scoped-export POST, DAS/ledger import, ESS POST, or
post-submit export POST.

Diagnostics must record status, stage, failure class, message, recommended
action, environment, task/job identity, sanitized artifact references,
`ProcessId`/`requestId`/ECID when available, and the last observed state. Never
print or persist credentials, authorization headers, token-cache contents,
private keys, or full sensitive payloads in reusable repository content.

## Outputs and Token Usage

Persist companion and ledger round-trip receipts, the parent checkpoint,
governed validation, request fingerprint, submission checkpoint,
terminal result, diagnostics, and skill-run record under the active project
workspace using the manifest paths. Register durable artifacts and update only
the declared project state. Append token usage with exact accounting when
available, otherwise the repository `chars/4` estimate.
