---
skill_id: "erp.project-financial-management.application-extensions.manage-billing-extensions"
name: "Manage Billing Extensions"
description: "Prepares native billing-extension definitions using installed procedures, unchanged copies and preserved updates; delegates imports to FSCR Data Loader and compares independent saved-state exports."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Application Extensions"
functional_area_code: "ORA_ASK_APPLICATION_EXTENSIONS"
task_code: "PJB_MANAGE_BILLING_EXTENSIONS"
task_name: "Manage Billing Extensions"
parent_skill_id: "erp.project-financial-management.application-extensions"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.3.6"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/manage-billing-extensions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/manage-billing-extensions/current/"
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
  - "Creates local native CSV/ASM packages and comparison manifests."
  - "Delegates separately authorized exports and approved imports to their owning FSCR workflows."
required_privileges:
  - "Applicable Fusion task export/import privileges under the owning workflows."
---

# Manage Billing Extensions

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Prepare and assess Project Billing extension settings for task
`PJB_MANAGE_BILLING_EXTENSIONS` in Application Extensions.

## User intake and seeded Event Type requests

At the start of a new create/update conversation, show this prompt once:

> Please provide the details of the billing extensions you want to create or update.
> The following pointers may help:
>
> a) Prepayment Event Types are not supported.
>
> b) If you want a list of seeded Event Types, please ask the skill.

Retain details already provided and ask only for missing information; do not
repeat the intake prompt on follow-up turns.

When the user asks for the seeded Event Type list, read
[Seeded Event Types](references/seed-event-types.md) and display its complete
three-column table in the response. Answer a list-only request directly without
requiring billing-extension creation/update details. The list excludes internal
IDs 31 and 32 and seed rows whose PrepaymentIndicator is Y. All listed entries
are SME-confirmed as Prepayment Indicator No; process eligibility is a separate
check owned by ora_reference_lookups.md. Both-classified entries do not satisfy
that process-exclusive rule and cannot resolve the fallback. If REST and the declared CSV export
cannot resolve the Event Type or its required classification, use the seeded
selection fallback in ora_reference_lookups.md: reuse a compatible seeded choice
already supplied by the user; otherwise honor an already authorized
alternative-selection policy, or display the table and ask them to choose.
Do not request the same selection again on follow-up turns.

## Status and scope

Preparation scope is complete native rows: new customer definitions reusing an
installed procedure, unchanged copies and whitelisted nonempty existing-setting updates.
The local helper prepares and compares files; core.data-loader owns live
validation, immutable approval, upload, initiation and status. Local readiness
and tests do not establish native acceptance or happy-path PASS.

| Operation | Current support | Boundary |
|---|---|---|
| Explain and validate a proposed definition change | Local assessment | Separate established field rules from unverified target values |
| Update eligible existing settings | Full-row native FSM delegation | Description, Event Type with its final Event Description, or Cost Plan Type; preserve every unrelated value |
| Copy an existing definition | Full-row native FSM delegation | Exact current source, new distinct name and PredefinedFlag N; reuse only its installed procedure and settings, with independent readback |
| Initialize a new definition from an installed procedure | Full-row native FSM delegation | Resolve the installed source independently, reuse only its ProcedureName, apply explicit initial values and new-record defaults; do not inherit source settings or flexfields. Native acceptance requires terminal result and independent readback |
| Rename, delete, end-date or clear an existing definition | Held | New-record end-date initialization is separate; no implicit retirement, cascade deletion or blank-as-preserve behavior |
| Deploy procedure code or migrate DFF values | Held | Separate capabilities; do not enable seed processing |
| Run invoice/revenue generation | Outside this task | Method assignment and billing execution have separate owners |

## Read order

1. [Input validation and native CSV contract](ora-resource/ora_input_validation.md).
2. [Conditional dependencies](ora-resource/ora_dependency_readiness.md).
3. [Reference lookup contracts](ora-resource/ora_reference_lookups.md).
4. [Defaults and preservation](ora-resource/ora_defaulting_rules.md).
5. [Design and editability rules](ora-resource/ora_design_enforcement.md).
6. [Execution, errors and result gates](ora-resource/ora_error_handling.md).
7. The compiled `ora-resource/ora_rule_registry.json`, when evaluating task readiness.

Read each resource's source table before evaluating its node. The canonical
planner must return planned with ready task readiness before runtime use.
The graph returns a held assessment or a validated handoff, never a mutation.
All runtime references, editability, Run Book and approval checks must pass.
Do not use a readiness override to invent a missing capability or claim native
acceptance from a planned handoff.

## Workflow

1. Confirm the task, configured target, intended operation and exact field
   changes. A missing name or failed lookup does not imply insert intent.
2. Apply required groups, lengths, types, flags, date ordering and final-state
   rules. Collect missing business inputs without inventing defaults.
3. Identify exactly one existing definition and its complete baseline through
   a qualified selected-target reader. Preserve the installed Procedure,
   protected flags, dates, flexfields and unrelated settings.
4. Resolve Event Type and Cost Plan Type only when selected. They are LOV
   references, not instructions to create prerequisite setup. Internal system
   event types unavailable for user setup are not selectable. For Invoice only,
   if Event Type REST omits prepayment classification, use a current populated
   Manage Event Types export through the declared fallback in
   ora_reference_lookups.md. Require PrepaymentRequest N and
   PrepaymentApplication N on the exact matched event. If REST/export cannot
   resolve the event or required classification, apply the user-selected,
   SME-confirmed seeded fallback in ora_reference_lookups.md before reporting
   an unresolved reference. Revenue does not require a prepayment check or this
   extra export. Preserve any prior compatible seeded selection.
5. For an unchanged copy, retain source values except name and customer marker.
   For new initialization, reuse only the verified installed ProcedureName and
   apply ora_defaulting_rules.md to a new definition. Never use the manual UI
   counterpart or its export to resolve skill inputs. Never apply new-record
   defaults to an update.
6. Evaluate Process Configurator, predefined, assignment and event-use locks.
   Hold any unqualified or unsupported operation before an executable preview.
7. Prepare the native full-row artifact through the workflow below. Report all
   unresolved findings or delegate validated submission to core.data-loader.
   Never substitute a direct business API/browser importer or run billing jobs.

## Full-row execution workflow

The local scripts/billing_extension_package.py helper handles business-data
preparation and comparison only. It imports no core implementation and performs
no authentication, lookup, upload, initiation or polling.

### Project artifact boundary

Before either helper command, use the initialized project's artifact registry
and the owning export workflow to qualify the inputs. Resolve each selected
baseline/export and its receipt inside that project's exports directory, and
intent/manifest inputs inside its artifacts directory. Resolve paths
canonically; reject traversal, links/reparse points, unexpected hard links,
another project's paths and unregistered or checksum-mismatched inputs.
Manifest paths are data, not authority: bind archive and baseline references
back to the selected project's registered immutable artifacts. Require archive
to be a bare filename in the manifest's directory. Never follow a sidecar path
merely because it supplies a matching digest.

Preflight each new output through the public Artifact Registry Manager workflow:

```text
python core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py --project-root project/<project_id> --output <new-project-artifact-path>
```

For prepare, preflight both files in the fresh output directory:
billing-extensions-test.zip and expected-state.json. For verify, preflight its
new comparison output. Use the actual initialized project and resolved paths.
Invoke the task helper only after these checks pass; otherwise stop with
MBE.ARTIFACT_INVALID. Register its outputs through the same owning workflow.
The task helper is not a standalone route around project artifact checks.
It rechecks the initialized project boundary at file open, holds non-following
ancestor descriptors, rejects links and oversized inputs, and parses the same
bounded bytes it hashes. Preparation creates the package and expected-state
sidecar exclusively in a new private directory. Verification compares the full
definition-name set, including unexpected additions requiring reconciliation.

### Prepare, delegate and verify

1. Require a completed same-target native export and its receipt (task,
   environment, UTC acquisition time and exact ZIP SHA-256). The helper enforces
   a 24-hour acquisition bound, the exact two native members and all 33 columns.
   Refresh before preparation if concurrent changes are possible; do not refresh
   source facts after immutable approval and silently reuse that approval.
2. Supply intent JSON with an operations array. A create_copy contains exactly
   operation, source_name and name. An update or restore contains exactly
   operation, name and changes. A create_from_installed contains exactly
   operation, source_name, name and initial_values. Require explicit ProcessingOrder
   and StartDateActive; allowed initial fields/defaults are in
   ora_input_validation.md and ora_defaulting_rules.md. Updates remain limited to
   ExtensionDesc, EventTypeName, DefaultEventDescription and CostPlanTypeName.
   Require one exact source/current target and distinct identities. Never infer
   creation from an unsuccessful lookup. Native matching is BillingExtensionName
   through BillingExtensionVOAltKey and BillExtensionNameAltKey.
3. Unchanged copies retain every source value except name and PredefinedFlag N.
   New initialization reuses only source ProcedureName, creates all 33 columns
   with its own defaults and explicit initial_values, forces PredefinedFlag N
   and leaves flexfields blank. Neither operation deploys or runs procedure code. Updates
   retain all unchanged columns, including original blank cells; they never use
   blank as a preserve token. Explicit clearing or changes from original absence
   on existing records are held with MBE.EXECUTION_UNSUPPORTED. Partial columns,
   duplicate targets and source/target overlap remain rejected. JSON null and non-string changes are
   invalid inputs, reported as MBE.FIELD_INVALID. New-record optional blanks are
   initial values, not update clears. A diagnostic produces no executable
   artifact; do not submit a package from an earlier preparation attempt.
   Validate selected references independently and actual editability separately.
4. Event changes require the explicit final description in the eventual reviewed
   preview. A description from the reference may be proposed, not assumed to be
   copied automatically by the importer. Prepare through the helper's prepare
   command with --baseline, --receipt, --environment, --intent and a fresh
   --output-dir. Retain billing-extensions-test.zip and expected-state.json under
   the project. Never hand-edit a prepared artifact.
5. Full-flow tests require a genuine active Run Book through core.runbook; honor
   the user's existing prevalidation choice. Delegate the native ZIP to
   core.data-loader using its documented preflight workflow and task context.
   Its ASM marker selects FSM; no DAT conversion or private import adapter.
   After the final immutable preflight, use the Data Loader Task Hook, evaluate
   every returned rule and retain the preview before any upload approval.
   MBE_READY is a validated handoff, not approval, submission or a test PASS.
6. Follow core.data-loader's exact-artifact approval and submission contract.
   Submit the approved bytes once. Initiation is terminal for that request;
   retain identifiers and use the owning status workflow on a subsequent
   authorized status check. Never promise whole-package rollback, retry an
   uncertain write or treat initiation as successful import.
7. After native terminal success, acquire a separate authorized same-target
   populated export. Require its process to differ from the baseline and its
   acquisition to follow terminal import. Run verify with --manifest,
   --after-export, --after-receipt and a fresh --output file. It compares all 33
   columns on every intended and previously captured unchanged row. Missing,
   ambiguous or mismatching rows and changed package/baseline/expectations block
   saved-state success. Retain loader/export timing to prove correct ordering.
8. Show native status and independent comparison separately. Pause for user
   review of the saved values. Only after explicit confirmation prepare a new
   restore operation from fresh current data using saved nonempty originals;
   repeat the same owning validation/approval/status/readback workflow.
   Keep both new customer records. No billing calculation job is part of this
   task. Clearing, delete and partial-column routes remain unsupported.

Local helper tests establish preparation/comparison behavior only. They do not
prove live import acceptance, reference eligibility, UI parity or merge readiness.

## Redaction

Redact credentials, access tokens, authorization headers, client secrets and
private keys from diagnostics and evidence. Never store them in the repository
or project workspace. Retain tenant setup values only in the private project
workspace; never copy them into reusable skill resources or public audit reports.
Delegate authentication storage and sanitized execution reports to the owning
core workflows.

## Consolidated blocker reporting

Use the task-authored error catalog in ora_error_handling.md and the reference
outcome rules in ora_reference_lookups.md. These are FSCR messages, not Oracle
native error codes. Preserve any actual native code/message separately.

Collect all established independent findings into one assessment. Do not stop
the explanation at the first missing value or ask repeatedly for facts already
available in the authorized context. This reporting rule does not continue a
blocked graph, authorize extra lookups, or relax any execution or approval gate.
If planning fails, use the planner diagnostics, source rules and already retained
evidence to explain the failure; do not run downstream nodes to populate a report.

| Reporting rule | Required behavior |
|---|---|
| Every finding | Record task error code, authoring category, governance failure class, stage, affected operation/case IDs, record, field, observation, evidence reference, owner, next action and user action. Preserve the supplied value. Keep credentials and private request details out of messages |
| Evidence boundary | Distinguish an observation from a known implementation gap and from historical evidence. Do not describe an unattempted lookup as a failed live request. Mark stale, unverified or dependent facts explicitly |
| Shared cause | Deduplicate only an evidenced common cause in the same target and scope; list every affected field, case and check. Two nodes pointing to the same unfinished source rule are one authoring blocker, not two invalid-reference errors |
| Independent findings | Keep separate input, lookup, eligibility, execution and verification findings when their causes differ. Preserve partial successes and an errors array without treating them as business-test completion |
| Dependent checks | Report Not assessed - blocked by the named cause. Do not report PASS, no match or ineligible for a check that could not run |
| Business choice | Ask the user only for a genuinely missing required business choice or discriminator. Do not ask for internal IDs, APIs or implementation work. An instruction to choose any other eligible LOV value already supplies that choice policy; resolve a different eligible value instead of asking again |
| Technical gap | State User action: None; implementation owner must complete the named capability. Distinguish a known original field value from an unresolved alternative; never label either as a missing user value because its lookup is unavailable |
| Preflight failure | Show all established blockers before returning the held assessment. Retain the incomplete readiness result; do not request an executable upload approval or a readiness override to hide an unsupported operation |

Present the concise table Problem / Affected fields or cases / Owner / Next
action / User action. Include the stable task error code in Problem. Follow it
with dependent checks marked Not assessed and the verified side-effect summary.
Keep technical evidence and source references in the private diagnostic record.
Do not dump only the registry's raw TBD or node IDs as the user-facing error.
An operation outside the implemented full-row route remains a developer-owned
MBE.EXECUTION_UNSUPPORTED finding; a Cost Plan Type lookup gap is a separate
reference finding only when established by its own evidence.

## Native package and runtime ownership

The template defines `PJB_BILLING_EXTENSIONS.csv` and
`ASM_SETUP_CSV_METADATA.xml`. The exact ordered headers and native types are
documented in input validation. The business key is BillingExtensionName.
Template metadata and catalog flags establish a schema and routing candidate;
they do not establish seed-setting migration, create/update merge, omitted
values, explicit nulls, partial persistence or an accepted import.

Task exports belong to
`shared.setup-export.task-level-export`, validation to
`shared.validation.setup-data-validator` and
`shared.validation.reference-data-validator`, and imports to
`core.data-loader` in FSM mode. Use those owning workflows and their approval
contracts. No direct core-function imports, hand-built REST executor, browser
runtime fallback or custom authentication are supplied by this skill.

For the Invoice prepayment fallback, reuse a qualified current Event Types
export or select shared.setup-export.task-level-export for
PJF_MANAGE_EVENT_TYPES after assessing REST field coverage. Complete that
owner's project, privilege and export-approval gates before acquisition; a
missing REST field does not itself authorize a live export. A header-only
template establishes the CSV mapping, not an event's current classification.
Keep exports and operational evidence private in their owning project workspace.
Never include credentials or private tenant data in reusable skill files.

## Preview, approval and completion

An eventual enabled mutation must bind the selected target, exact operation,
unique identity, complete intended delta, preserved settings and immutable
artifact to the owning execution approval. Design approval, generation intent,
a test plan or an offline registry does not authorize a live payload.

Persist and reconcile actual process/receipt identifiers through the owning
workflow. A timeout or lost response is an uncertain outcome, not permission to
resubmit. Whole-package rollback and partial success are not promised by this
draft. A saved-state success requires an independent complete comparison of
changed and preserved values.

Return task identity, status, current/terminal node, completed checks, missing
items, verified side effects and one safe next action. Use
`ASSESSED_NOT_EXECUTED` only for a completed local assessment; never use it as
business PASS.

## Happy-path qualification

The requested sequence is retained as planned, not executed:

1. Create FSCR Percent Complete Revenue similar to Percent Complete Revenue,
   if customer-definition creation and installed-procedure reuse are supported.
2. Create FSCR Current Fee Invoice based on the existing Percent Current
   Invoice Fee definition under the same creation qualification. Resolve that
   exact source name and its current settings; Current Fee Invoice is not a
   source-name alias. Do not copy IDs, audit values or the application-created
   marker. Do not modify the source definition.
3. Temporarily change a populated Cost Plan Type to another eligible LOV value
   on Percent Spent Revenue, and select another Revenue-only Event Type; save.
4. Apply the corresponding Cost Plan Type and Invoice-only non-prepayment
   Event Type change on Percent Spent Invoice; save. The SME-selected Event
   Type candidates for this case are Invoice Milestone and Invoice Fee. Select
   a candidate different from the freshly verified existing Event Type; if
   that value is Invoice Milestone, propose Invoice Fee. Confirm the selected
   candidate through the declared eligibility workflow before submission.
   If the original Cost Plan Type is blank, leave it unchanged in these two
   cases.
5. Pause after the saved updates and independent readback. Present the actual
   before/after values and leave the changes in place for SME verification.
   Restore the original Cost Plan Type, Event Type and Event Description on
   both Percent Spent definitions only after explicit user confirmation to
   revert, using the owning execution workflow. Save and independently compare
   the baselines. Retain both newly created FSCR records; no deletion is requested.

Before mutation, resolve exact target records and alternate LOV choices,
capture all original values, and complete the declared test/runtime workflow.
If no different eligible choice exists, report the affected case blocked.
Reconcile existing FSCR-named records rather than duplicating or overwriting.
Do not restore automatically after success or a later case failure. Preserve
the baseline and current outcome, disclose any failure, and wait for explicit
user confirmation to revert. Reconcile uncertain outcomes read-only before
proposing restoration; verify any subsequently approved restoration.

These scenarios use the full-row delegation above. Keep their status not-run
until native terminal success and independent readback succeed. Unsupported
clearing, deletion and partial-column updates remain held.

## Refusal rules

- Do not change Process Configurator Invoice or Process Configurator Revenue.
- Do not bypass read-only restrictions or set the application-created marker.
- Do not reset omitted existing-record fields, turn blanks into preservation tokens, or
  fabricate a reference match from a failed acquisition.
- Do not treat Invoice/Revenue Methods, Period Profiles or Spread Curves as
  prerequisites for defining an extension.
- Do not claim executable readiness, import acceptance, saved-state success,
  completed tests or final approval from generated content alone.

Use the parent Application Extensions skill for functional-area scope. Preserve
unrelated project decisions and account for runtime artifacts through the
manifest's workspace and token-usage policies.
