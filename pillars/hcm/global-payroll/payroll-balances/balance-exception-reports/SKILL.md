---
skill_id: "hcm.global-payroll.payroll-balances.balance-exception-reports"
name: "Balance Exception Reports Setup Task Guidance"
description: "Guides Balance Exception Report FSM creation and maintenance."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Balances"
functional_area_code: "ORA_PAYROLL_BALANCES"
task_code: "PAY_MANAGE_BALANCE_EXCEPTION_REPORTS"
task_name: "Balance Exception Reports"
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
version: "0.1.17"
inputs:
  - "requested_operation"
  - "report_identity_and_ldg"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "report_identity_result"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-exception-reports/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-balances/balance-exception-reports/current/"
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
    - "11.13.27.01.0 or later"
side_effects:
  - "Reads report identity from the declared task-level setup-data export and resolves supplied exception references through declared read-only lookups."
required_privileges:
  - "View access to the selected LDG, reports and included entries."
---

# Balance Exception Reports Setup Task Guidance

Report creation requires a report name and LDG; included Balance Exceptions
are optional. Accept an omitted or empty membership list without asking for
exceptions, running exception resolvers, or blocking FSM preparation. Validate
memberships only when supplied. Empty-report creation uses the parent row with
no child data rows; preserve a header-only child CSV if the template requires
that member. Keep report execution readiness separate from definition creation.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Balance Exception Reports` under `Payroll Balances`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_BALANCE_EXCEPTION_REPORTS`
- task_name: `Balance Exception Reports`
- parent_skill_id: `hcm.global-payroll.payroll-balances`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Balances`
- functional_area_code: `ORA_PAYROLL_BALANCES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including balance and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute BEXR.LOOKUP_RELEASE
and BEXR.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at BEXR.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Balance Exception Reports` under `Payroll Balances`.

## Setup Task Metadata

- Task name: `Balance Exception Reports`
- Task code: `PAY_MANAGE_BALANCE_EXCEPTION_REPORTS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Balances`
- Setup task name: `Balance Exception Reports`
- Setup task code: `PAY_MANAGE_BALANCE_EXCEPTION_REPORTS`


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

### Preflight checks

Follow [Error Handling Guidelines](../../../../../governance/error-handling-guidelines.md)
and load [task error handling](ora-resource/ora_error_handling.md) before
preview or live execution. Preflight does not authorize an external call;
perform each check only at its declared workflow step.

1. Confirm the exact target environment and operation, then pass the Minimum
   Release Availability gate before any task-specific operation. Verify session
   state, OAuth scopes, and the roles and privileges required for the selected
   read or import route through its declared core services.
2. Validate the operation-specific inputs and exact LDG/report identity under
   `ora-resource/ora_input_validation.md`. For creation, enforce name and
   nonexistence checks and validate included exceptions only when supplied.
3. Confirm the effective catalog task code, availability, and export/import
   support flags. Validate source file existence and type, current task-specific
   CSV headers and relationships, ZIP signature and package shape for FSM work.
4. Validate destination paths within the selected project workspace, artifact
   versioning, and overwrite requirements before writing. Distinguish preparation
   or preview from live execution and present the immutable artifact or payload
   with the exact target and impact. Use `core.data-loader`'s approval workflow
   for imports.
5. Fail closed before the dependent side effect on invalid or ambiguous inputs,
   catalog mismatch, missing source guidance, unsafe paths, overwrite conflicts,
   missing privileges, or missing/stale approval. Classify the failure using the
   governance taxonomy and persist a redacted diagnostic with the failed stage,
   safe evidence, and recommended next action; do not substitute another route.

### Redaction and diagnostic persistence

Redact sensitive values before displaying or persisting previews, API errors,
ProcessLogs, status payloads, run records, or other diagnostics. Never print or
persist credentials, authorization headers, access or refresh tokens, token-cache
contents, private keys, tenant secrets, wallet files, full base64 payloads, or
sensitive customer or employee data. Keep the permitted local gitignored OAuth
access-token cache outside `project/`; never copy it into artifacts or diagnostics.

Persist only sanitized diagnostics under `project/{project_id}`, including
`status`, `stage`, `failure_class`, `message`, `recommended_action`, a safe
environment identifier, `skill_id`, artifact references, and available
ProcessId/requestId/ECID values. Summarize sensitive response bodies and logs;
retain useful failure evidence without saving the raw sensitive payload. If
sanitization cannot be assured, omit that content and record the omission.

Before report identity exports, reference resolution, source/package preparation
or approval, enforce the report-name gate in
`ora-resource/ora_input_validation.md`. Report display and base names must be
nonblank and at most 80 characters. Report the measured length and maximum for
an invalid name and request a corrected name; never truncate it. A reference
correction or upload approval does not clear an outstanding name failure.

### Creation route and execution boundary

Create reports through release/input validation, declared REST identity and
reference checks, task-specific FSM CSV preparation, and the approved
`core.data-loader` session. Do not navigate the Fusion application UI or use
browser automation to inspect creation fields, select task scope, or create the
report. REST, export, schema, authentication, or reference-resolution failures
do not permit application UI fallback. Stop the dependent step and follow
`ora-resource/ora_error_handling.md` with the actual failure evidence.

Preserve the complete user-supplied LDG name as one identity. For example,
`CRFL RRF LDG US1` must not become `US1` with `CRFL/RRF` treated separately.
Resolve names through the declared exact-match workflow and require one
compatible identity with complete lookup coverage. Never select another LDG
or use a different LDG's available references to complete the request. If the
user explicitly changes the LDG, invalidate prior identity/reference evidence
and any pending load preview and validate the new target before approval.
The contents of an application scope selector do not establish whether the
requested LDG exists or whether API access is authorized.

Reuse shared OAuth caches. A browser may be used for interactive OAuth recovery
when the shared authentication workflow requires it; this authorizes API access
and does not authorize application UI creation. Preserve certificate verification
and never expose tokens. A transport or export error alone is not proof of an
expired token or a need to log in again.

Report successful upload/initiation as **submission accepted**, not successful
report creation. Return Data Loader's initiation response without automatically
polling, following its contract. When the user asks for status or verification,
use Data Loader's declared status/error/ProcessLog workflow; an ESS wrapper's
success does not override a failed FSM import. Claim successful report creation
only after successful task-import evidence and a fresh exact report identity
readback in the requested LDG. If either is unavailable, state the verified
submission/import state and what remains unverified. Never automatically
resubmit after an uncertain or failed operation.

Before creating a report package, enforce the operation/identity gate in
`ora-resource/ora_input_validation.md`. A create request must establish that
neither the requested display name nor effective FSM base report identity
already exists in the selected LDG on the target pod. Existing reports stop
creation before ZIP preparation. FSM can update matching records; a successful
import is not proof that a new report was created. Updates require explicit
update intent and a preview of changes through the approved Data Loader flow.
Use the current report-task setup-data export and apply the
[resource-only identity evaluation](ora-resource/ora_reference_lookups.md#resource-only-identity-evaluation)
directly to its parent CSV and, when applicable, same-process warning log.
This is an assisted local evaluation with structured project evidence; no
task-specific executable is required. Do not use the included Balance Exception
lookup as report-existence proof.

When a create request matches an existing report, return only:
`Balance Exception Report <name> already exists in <LDG>, so I am not creating
another report with the same name.` Do not include bug references, internal
rule names, endpoint-contract details, or a load approval question in this
response. Establish existence from the target environment, not a historical
bug report. If verification fails, state only that existence could not be
verified and creation was not attempted; never claim the report exists without
evidence.

Use the parent functional-area skill `hcm.global-payroll.payroll-balances` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For an FSM import that adds included exceptions, read the task's `ora-resource`
validation guidance before preparing the child CSV row. The task-specific
`PAY_EXCEPTION_REPORT_SUFFIX` relationship uses its own view instance and
grouping-key format; copying the parent `PAY_EXCEPTION_REPORT_GROUP` values
into the child row is invalid.

Payroll and Consolidation Group are optional business restrictions. When an FSM
report intentionally has neither restriction, retain blank display-name columns
and encode the corresponding identifier columns as `#null`, matching a current
task data export. `#null` means no restriction; it does not make either
attribute mandatory. An empty CSV identifier field is not equivalent to the
FSM null sentinel.

Users provide the Balance Exception name as shown in the UI; they are not
expected to provide `BalExceptionId`. Before FSM preparation, resolve that
name through the FSM seeded-reference evaluator. It evaluates the exact name,
selected LDG, and legislation applicability; it must distinguish an
LDG-owned exception from a compatible seeded/shared US exception. A seeded
exception remains eligible even when omitted from an LDG-owned FSM export.
This evaluation is not an export of an existing report. Retain the resolved
identity and provenance as validation evidence, use the canonical
`BaseBalExceptionName`, and populate `BalExceptionId` internally only when
the target importer requires that binding.

Use the lookup contract in
`ora-resource/ora_reference_lookups.md` for the seeded-reference step. Invoke
the shared `core/fusion-api/rest-api-client` only when the routed workflow
permits a read-only target lookup. Supply the resolved LDG ID, legislation
code, and exact UI name; accept only one LDG-owned or compatible
seeded/shared binding. Do not substitute an existing report or Balance
Exceptions FSM export for this check. The skill ships no pillar-local resolver
executable.
