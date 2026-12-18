---
skill_id: "hcm.global-payroll.payroll-balances.balance-exceptions"
name: "Balance Exceptions Setup Task Guidance"
description: "Checks Balance Exception existence and guides FSM creation and reference resolution under Payroll Balances."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Balances"
functional_area_code: "ORA_PAYROLL_BALANCES"
task_code: "PAY_MANAGE_BALANCE_EXCEPTIONS"
task_name: "Balance Exceptions"
parent_skill_id: "hcm.global-payroll.payroll-balances"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM global payroll pillar team"
version: "0.1.8"
inputs:
  - "requested_operation"
  - "balance_exception_name"
  - "ldg_context"
  - "fusion_environment_context"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "balance_exception_existence_result"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-exceptions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-exceptions/current/"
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
  - "Read-only Redwood queries to check for an existing exception in the configured pod."
  - "Read-only reference GET requests to the configured Fusion pod when live resolution is selected."
  - "Writes redacted resolution evidence to the active project workspace."
required_privileges:
  - "Fusion privileges to view the selected LDG, defined balances, or balance groups."
---

# Balance Exceptions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Balance Exceptions` under `Payroll Balances`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_BALANCE_EXCEPTIONS`
- task_name: `Balance Exceptions`
- parent_skill_id: `hcm.global-payroll.payroll-balances`
- pillar: `HCM`
- offering: `Global Payroll`
- functional_area: `Payroll Balances`
- functional_area_code: `ORA_PAYROLL_BALANCES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Balance Exceptions` under `Payroll Balances`.

## Setup Task Metadata

- Task name: `Balance Exceptions`
- Task code: `PAY_MANAGE_BALANCE_EXCEPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Balances`
- Setup task name: `Balance Exceptions`
- Setup task code: `PAY_MANAGE_BALANCE_EXCEPTIONS`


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

Use the parent functional-area skill `hcm.global-payroll.payroll-balances` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Creation Route and Authentication Reuse

For creation, use **REST validation → FSM CSV preparation → approved Data Loader
submission**. Run local input checks first, then the declared read-only REST
duplicate and reference checks. Prepare the FSM source from the verified task
template and route validation, preview, approval, upload, and initiation through
`core.data-loader`. Before preparation and again against Data Loader's captured
native CSV rows, enforce the [FSM import scope gate](ora-resource/ora_input_validation.md#fsm-import-scope-gate).
An LDG-scoped parent row must leave `LegislationCode` blank. Both values are
needed by reference lookups, but must not be copied together into the import.
Conflicting rows block the Task Hook preview and submission.
Balance Exceptions is an FSM CSV setup task, not an HDL
business object. Do not open the Fusion application UI to create the exception
or use browser automation as a fallback for this route.

Let the shared REST/export/Data Loader clients obtain authentication through
`core.auth.fusion-oauth-authentication` and its managed profile cache. Reuse a
valid token for the selected environment, client, and service scope. A new create
request or a transition between validation, export, and submission is not a
reason to run `fusion_login.py`, pass `--force-login`, set `force_login=True`,
clear the cache, or request another browser sign-in.

Interactive OAuth is appropriate only when valid API authentication is
unavailable or rejected, following the shared authentication recovery contract.
Configuration/trust mismatches require correction, not a login against a guessed
environment. Permit the declared one-refresh recovery for read-only cached-token
401/403 failures; stop if access remains denied. Do not replay a state-changing
request after an authentication failure or uncertain dispatch.

An application browser session and an OAuth API token are separate. A browser
login alone does not prove valid API access, and a valid API token does not
require an application UI session. When OAuth interaction is actually needed,
explain that it authorizes API access; it is not a request to enter the application
and create data manually. Never ask the user to paste credentials or tokens.

Classify template-export, network, TLS, timeout, and process failures by their
actual stage and evidence. They do not by themselves establish expired
authentication. Preserve certificate verification; do not open a login browser,
force authentication, or switch to UI creation solely because an export fails
or returns no artifact. Follow the task-local error handling and routed
executor's recovery rules.

## Preflight Checks

Follow [Error Handling Guidelines](../../../../../governance/error-handling-guidelines.md)
and load [task-local error handling](ora-resource/ora_error_handling.md) before
preview or live execution.

1. Identify `requested_operation` and the active project/run book. Before
   authentication or a live lookup, verify the configured environment and
   `restBaseUrl` against the intended pod, session state, and privileges to view
   the selected LDG and required balances or groups.
2. For creation, enforce the mandatory business-input gate in
   `ora-resource/ora_input_validation.md` before package preparation. Ask for
   all missing business choices together; do not choose Comparison Type,
   Dimension, Variance Type, or Severity from examples, prior unrelated requests,
   existing records, or LOV defaults. Reuse explicit choices from this request's
   conversation. A populated payload alone does not prove complete user input.
   Before preparing a create or import, enforce the name-length gate in
   `ora-resource/ora_input_validation.md`: reject blank names and names longer
   than 80 characters, report the actual length and maximum, and request a
   corrected name. Do not truncate the name or prepare a package until corrected.
   For an existence check, require only the exact exception name and LDG
   context. Verify LDG identity through the declared lookup when necessary;
   do not require creation-only inputs. For creation planning, validate the
   conditional inputs, fresh reference IDs, and compatibility rules in the
   task-local intake, validation, dependency, and lookup resources.
3. Confirm task code `PAY_MANAGE_BALANCE_EXCEPTIONS`, availability and CSV
   support against the effective catalog. Require the selected workflow's
   source guidance; fail closed on ambiguous matches or unsupported flags.
4. Before export/import handoff, validate source file existence, payload and
   ZIP shape against the target-pod FSM template through the routed skills.
   Validate destination paths within the active project workspace and stop on
   unsafe paths or overwrite conflicts.
5. State whether the operation is read-only, preview, or live. Use the routed
   preview or validation step before mutation. Creation remains routed through
   `core.data-loader`, whose immutable-artifact approval workflow governs
   execution. Missing approval blocks execution; a successful lookup does not
   authorize an import. Do not substitute captured REST mutation calls for
   creation.

## Failure Behavior and Recovery

Classify failures using `governance/error-handling-guidelines.md`:
`input_validation`, `catalog_or_metadata_mismatch`, `auth_expired_or_invalid`,
`authorization_or_privilege`, `transport_or_environment`, `fusion_api_error`,
`process_timeout`, `process_failed`, `artifact_persistence`, or
`approval_blocker`. Stop dependent work and identify the affected field or
stage, failure class, and corrective action. Invalid input, unsupported
metadata, missing privileges, unsafe paths, and missing approval require
correction before resuming.

- Return `blocked` when an existence lookup fails, identity is uncertain, or
  paging is incomplete. Return `not_found` only after all pages complete
  successfully with no exact match. An existing exact match stops duplicate
  creation.
- Allow the shared client one refresh retry for a cache-managed token rejected
  with 401/403; never silently replace an explicitly supplied token. Stop after
  refresh fails or access remains denied. Do not retry other lookup failures
  or substitute endpoints. Do not retry live POST/PATCH/DELETE, import, loader,
  or ESS operations without the routed workflow's idempotency guarantee or
  explicit approval.
- For routed FSM processes, use the executor's declared `wait_seconds` and
  polling interval. On timeout, stop polling and report the environment,
  operation, task code, ProcessId/requestId, last status, elapsed wait, and
  next-check path. Ask before retrying or submitting a replacement operation.
- On terminal process failure, retrieve ProcessLog or status evidence when
  available. Preserve successful outputs and list failed units in an `errors`
  array; record failed, partial, or timed-out status and propagate the routed
  executor's nonzero exit status. Do not present partial output as success or
  attempt automatic rollback or resubmission.
- Persist durable diagnostics under `project/{project_id}` with `status`,
  `stage`, `failure_class`, `message`, `recommended_action`, `environment`,
  `skill_id`, `artifact_refs`, available ProcessId/requestId/ECID, and checks
  run or skipped. If persistence fails, retain redacted diagnostics in a safe
  temporary location and report that path and the recovery action.
- Redact credentials, tokens, token caches, private keys, tenant secrets,
  sensitive customer details, and full base64 payloads from all output.
  Preserve only the selected lookup evidence allowed by the task-local
  reference contract; do not persist raw reports, headers, or runtime routes.

## Reference ID Resolution

### Check whether an exception exists

For an existence request, or before preparing a create, select
`check_balance_exception_exists` in
[`ora-resource/ora_reference_lookups.md`](ora-resource/ora_reference_lookups.md).
Use the configured pod and shared OAuth REST client with the declared Redwood
GET contract. This route needs no HAR, browser session, UI runtime context,
template export, or balance/dimension LOV resolution. Do not ask the user for
those items to check existence. Resolve the LDG name through the declared
public LDG GET when its ID and legislation are not already verified.

For check-only requests, require only the exact exception name and LDG context;
report `exists`, `not_found`, or `blocked` with redacted evidence. For creates,
an existing exact match stops duplicate creation. An absent match continues to
the separate creation prerequisites below; it does not validate new balance or
dimension selections or authorize an import. Follow the task-node branches in
`ora_rule_registry.json` for both modes.

### Resolve references for a new exception

Use the shared `core.fusion-api.rest-api-client` with the task-local lookup
workflow in `ora-resource/ora_reference_lookups.md`. This contract uses the
shipped core client directly and requires no pillar-local helper script.
Read the configured environment and active project/run book. Use only a
workflow-declared same-pod lookup route and validate it with a fresh exact LDG
GET before any dependent lookup. The task-local resource owns the finder
parameters and response mappings. Temporary development reports are not runtime
inputs. Do not require a HAR or ask the business user for a runtime context.

Resolve comparison type, balance type, compatible defined balance/dimension,
variance type, operator, and severity through the declared GET providers, in
that dependency order. Use the resource's finder parameters and current selected
LDG; never copy historical selected IDs. The comparison provider has a special
ResultValue2 code mapping documented in the resource. Retain only fresh, unique,
compatible results as redacted project evidence.

The task-local resource declares the public `payrollGenericLOV` route verified
for comparison, balance, dimension, amount variance, operator, and severity
lookups. Use its exact provider contracts and fresh target-pod results. Other
providers require separate route verification. If a required route is
unavailable or fails validation, report the specific contract failure; do not
ask the user to restore a development file, invent an endpoint, request a HAR,
or bypass FSM creation gates. Creation remains routed through `core.data-loader`
with its own validation and immutable-artifact approval.
