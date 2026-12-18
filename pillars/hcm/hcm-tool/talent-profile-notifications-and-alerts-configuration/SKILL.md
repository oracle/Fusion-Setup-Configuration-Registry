---
skill_id: "hcm.hcm-tool.talent-profile-notifications-and-alerts-configuration"
name: "Talent Profile Notifications and Alerts Configuration Implementation Guidance"
description: "Explain, inspect, and configure FSM-supported Profile Management notifications with a complete current-settings review, chat or CSV selection, and verified changes."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Talent Profile Notifications and Alerts Configuration"
functional_area_code: "CUSTOM_TALENT_PROFILE_NOTIFICATIONS_AND_ALERTS"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM hcm tool pillar team"
version: "0.5.3"
inputs:
  - "native_source_file"
  - "request_intent"
  - "implementation_objective"
  - "project_context"
  - "talent_profile_notifications_and_alerts_scope"
  - "talent_profile_notifications_and_alerts_requirements"
outputs:
  - "request_mode_result"
  - "blank_template_reference"
  - "draft_questionnaire"
  - "notification_inventory"
  - "notification_selection_csv"
  - "normalized_notification_selection"
  - "requirements_mapping_report"
  - "prepared_fsm_package"
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "other"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/runs/{run_id}/reviews/"
    versioning_policy: "append-only"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/talent-profile-notifications-and-alerts-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRT_MANAGE_TALENT_NOTIFICATIONS"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "May perform audited pillar-local Run Book recovery to bind a verified existing Run Book as active, or restore pending after not-sent evidence or explicit single-retry consent; the helper makes no Fusion calls."
  - "For inspect_current_settings or implementation, delegates approved required FSM export jobs and, only when explicitly requested for diagnostics, a bounded advisory REST capability check to core and shared services."
  - "Writes business review files and internal provenance in the active project run."
  - "Only for implementation, prepares an immutable package and delegates explicitly approved submission to core.data-loader; automatically monitors the accepted request under the status-continuation policy and verifies through separately authorized readback."
required_privileges:
  - "Manage Talent Notifications (HRT_MANAGE_TALENT_NOTIFICATIONS_PRIV) for optional REST diagnostics; diagnostic failure is advisory for FSM."
  - "FSM export privileges; Data Loader upload/import privileges only for implementation."
---

# Talent Profile Notifications

## Purpose

Help users understand current notifications and choose changes through:
**clarify → inspect → select → review and submit → verify**.

## Scope and request modes

Use this skill for existing delivered Profile Management notifications supported
by the current FSM export. It does not configure Goal Management, Performance
Management, Talent Review, Touchpoints, profile-update nudges, or Alerts Composer.
Use the existing project context; do not assume that a broad manager/employee
request means feedback. Ask a short product/event clarification only when the
answer materially changes scope. Broad requests can legitimately mean all
supported notifications. Do not recommend an enablement policy.

Classify intent before any project, authentication, or live operation:

| Mode | User intent | Result / boundary |
|---|---|---|
| `guidance_only` | Explain behavior, including “How can I disable…?” | `guidance_provided`; local guidance, no Fusion calls |
| `blank_template` | Request a blank requirements template | `blank_template_provided`; return the [existing workbook](assets/talent-profile-notifications-requirements.xlsx) unchanged |
| `draft_questionnaire` | Organize supplied requirements without inspection/change intent | `draft_questionnaire_provided`; user-supplied values only, missing values remain open questions |
| `inspect_current_settings` | “Show available notifications” or “Which are enabled in this environment?” | Approved exports and complete review; `inventory_ready`; no desired state required, package, or submission |
| `implementation` | Explicitly enable/disable/configure/apply supplied requirements | Inspect, resolve targets, obtain the Data Loader approval, submit once, verify on continuation |

Label drafts `UNVALIDATED DRAFT - no Fusion lookup or implementation has been
performed`. Do not call Fusion for the first three modes. Do not generate an
XLSX from conversational or non-XLSX input. Preserve uploaded files unchanged;
conversation, XLSX, CSV, DOCX, PDF, and plain text remain accepted.

Creating a runbook is not executing its configuration. Leave runbook creation
to the router and `core.runbook`; stop at that requested outcome. A later
explicit continuation can enter implementation using the recorded objective.
Inspection plus a filled selection file is also not implicit change authority:
require an explicit implementation request before switching from inspection.

## Proxy and Run Book recovery

For proxy/TLS failures or a failed initial Run Book creation, apply
[the pillar recovery route](../profile-types-and-content-section-configuration/references/proxy-and-runbook-recovery.md). Use bounded process-scoped proxy exclusions
with TLS verification enabled. Retrieve known Run Book IDs directly and reconcile
Core search, task-plan and FA UI evidence before another POST. Empty search results
do not prove absence; positive candidate evidence prevents creation. Bind a fully
verified existing Run Book as active through the audited helper. A confirmed
request-not-sent case or one explicitly authorized uncertain retry can permit
pending-state repair. Core owns login, creation and execution gates.

## Preparation and advisory evidence

Apply [preparation and advisory policy](../profile-types-and-content-section-configuration/references/preparation-and-advisory-policy.md) for optional
evidence, template reuse, local package construction, ordering fallback and
explicit selection of independent supported tasks. Only the normal executor
preview authorizes submission; local preparation needs no extra approval prompt.

## One approval for the complete workflow

Apply the [Profile workflow approval policy](../profile-types-and-content-section-configuration/references/workflow-approval.md).
One approval of the validated creation/import workflow and its declared
conditional ESS steps covers the complete execution. This skill-level exception
supersedes the repository's additional per-ESS approval prompt for this scoped
workflow. Carry the same approval into each Core ESS handoff without asking
again. Preserve Core validation, exact target/payload binding and retry rules.

## Automatic monitoring after submission

After an accepted configuration import or data-load submission, automatically
check the same request every 30 seconds for up to 1800 seconds through the
existing Core status helper. Announce the interval, limit and that the user can
say “stop”; do not ask them to trigger the first poll. Honor explicit
submission-only or stop instructions. Read [status continuation](../profile-types-and-content-section-configuration/references/status-continuation.md)
for timing, terminal results, diagnostics and timeout handling. This pillar
orchestrates separate status calls; Core submission remains unchanged. This
policy grants no retry, new submission, export or additional readback permission.

## FSM existing-record policy

For FSM setup imports, apply [existing records and import results](../profile-types-and-content-section-configuration/references/fsm-existing-record-policy.md)
before pre-import checks and when reporting the result. Do not export solely for
duplicate detection. Efficient REST duplicate checks are advisory; failures or
existing records do not block the ZIP. Offer continuing with the ZIP or optional
removal in the normal preview, explaining possible unchanged or updated records.
This supersedes older duplicate-only stop/zero-match/export requirements below
and in task resources. Preserve required payload identities and provider checks;
HDL and direct REST writes retain their own semantics.

## 1. Clarify the business request

Reuse known project, recipients, event scope, and explicit desired enabled state.
Ask only for missing or conflicting information. Do not ask for a quarterly
release, technical identifiers, or information available in the workflow.

Distinguish uncertainty about the user's intent from uncertainty about delivered
notification names. Clarify the former conversationally; resolve the latter from
a fresh export. Do not ask users to guess identifiers before inspection.

For implementation, retain original intent and an explicit enabled value. Accept
Yes/No, Y/N, true/false, Enabled/Disabled, and On/Off, case-insensitively. Keep
legacy intake aliases `Notification Identifier or Label`, `Business Intent`, and
`Desired Workforce Outcome`. Reject separate worklist/email enabled columns
with guidance to supply one `Notification Enabled` value; do not merge them.

## 2. Inspect current settings

For either live mode, use the initialized project and active authenticated
environment. Before validation, load the [execution contract](references/execution-contract.md),
all six [Ora Resource sources](ora-resource/ora_input_validation.md), and their
compiled registry through the existing rule planner. Follow only reached nodes;
guidance, template, and draft requests do not load live execution procedures.

The execution contract owns the optional diagnostic capability GET, environment
checks, validated native template reuse, fresh current exports, dynamic eligibility,
provider identities, and CSV validation. Skip the auxiliary REST probe on normal
inspection and implementation paths; diagnostic failures are advisory. A successful
REST response proves read capability only. Current settings and
identities come exclusively from validated FSM exports through
`shared.setup-export.task-level-export` and
`shared.validation.setup-data-validator`.

### Business-facing export consent

Preserve repository-required approval immediately before creating export jobs.
Keep `export-intent.json` and approval evidence internal. Show the exact target,
operation, and request values inline, without requiring the user to open JSON:

| Item | What the user reviews |
|---|---|
| Environment | Actual configured environment and host |
| Purpose | Retrieve current settings and, only when no valid native template is available, the Talent Notifications template |
| Template request, only if needed | `TaskCode=HRT_MANAGE_TALENT_NOTIFICATIONS`; `SetupTaskCSVTemplateExportProcess=[{TaskCode=HRT_MANAGE_TALENT_NOTIFICATIONS}]` |
| Current-settings request | `TaskCode=HRT_MANAGE_TALENT_NOTIFICATIONS`; `SetupTaskCSVExportProcess=[{TaskCode=HRT_MANAGE_TALENT_NOTIFICATIONS}]`; no filters |
| Effect | Creates one current-settings export job, plus one template export job only if needed, and downloads their results; notification settings stay unchanged |

Reuse a validated same-environment native template; age alone does not require
refresh. Show and approve only requests actually needed. Ask one concrete question
for those requests, such as “May I retrieve the current notification settings from
this environment?” Include the template in that question only when required. Bind
approval to those exact requests. Honor an existing approval of the same unchanged requests; do not ask
again. On readback, describe and approve only the required fresh current export.
If scope or payload differs, show its actual values, not this example.

## 3. Show the inventory and accept a selection

Show **every eligible notification relevant to the clarified scope**, numbered
in source order, with name, recipient, event, and exported enabled state. There
is no candidate-count cap. Group long lists if helpful without omitting rows.
Always state the total and the supported Profile Management boundary. Never
show an out-of-scope row as a candidate or offer “all” against an undisclosed set.

Use exported labels/descriptions to explain events and recipients, preserving
qualifiers such as “shared with manager.” Mark unclear context as not specified
instead of guessing. Keep provider identifiers, fingerprints, task codes, and
raw field names internal except where governing approval or a user request
requires them.

Provide both the complete table in chat and a linked
`notification-selection.csv`; either chat or CSV is sufficient. The
[offline review helper](references/selection-review.md) creates and validates
these artifacts. For broad requests, include all eligible rows. A narrower
review requires a recorded include/exclude decision for every eligible row,
with reasons grounded in the user's scope and exported evidence. Do not use
keyword-only matching or rank away matches.

The CSV columns are:

`Selection ID, Notification, Recipient, Event, Current Enabled, Selected, Requested Enabled`

- Leave `Selected` blank. Prefill `Requested Enabled` only from an explicit
  instruction. Inspection always leaves it blank.
- Accept Yes/No in `Selected`; blank or No leaves the notification unchanged.
  Selected rows require an explicit requested state.
- The first five columns are reference-only. Reordering and omission are valid;
  unknown IDs, edited references, duplicate/conflicting choices, or stale
  environment/export bindings require correction.
- Never upload the review CSV. Original exported rows supply import data.

### Conversational selection

Accept row numbers, unique exact names, explicitly identified event groups, or
“all listed notifications.” Resolve event groups against the displayed evidence
and normalize them to row IDs. Unique exact provider identities or labels from
the original request resolve automatically; a case/whitespace correction needs
confirmation. Semantic matches remain unselected until the user chooses.
An explicit selection is the confirmation: do not ask the same question again.

Use one focused question, for example: “Which rows should be disabled? Reply
with row numbers, ‘all listed’, or return the CSV with Selected set to Yes.”
A “Yes” confirms only one recorded concrete yes/no proposal. Following a
multiple-choice or open selection question, ask one brief clarification.
Never interpret it as the first option, all rows, or submission approval.

Chat and CSV normalize to the same selections. If both conflict, clarify; do
not silently merge or prefer the latest channel. A user-explicit replacement
may revise prior choices without losing unrelated confirmed rows. Keep
`candidate_selection_required` or `mapping_confirmation_required` resumable.
Inspection ends at `inventory_ready` even if a selection file is returned;
implementation authority must be established separately.

### Completed requirements workbook or CSV

For an implementation request with a completed requirements workbook, use
[`notification_intake.py build`](references/requirements-to-fsm.md) to map every
supplied row against the verified same-environment current export. It reads this
skill's own XLSX or two-column CSV, resolves unique exact notification identifiers
or labels, and delegates minimal native FSM package construction to the existing
review helper. Do not pass the requirements workbook directly to Data Loader.

Business-intent phrases, ambiguous labels and case/whitespace corrections remain
`mapping_confirmation_required`; use the full inventory and conversational
selection above to resolve them. Do not drop unresolved rows or prepare a partial
package. The helper records all input row mappings, preserves the original files,
and creates no ZIP when all selected settings already match. Local preparation
does not grant implementation authority, tenant validation or import approval.
Standalone blank-template and questionnaire requests retain their earlier modes.

## 4. Review changes and submit

For implementation only, compare every confirmed row with the desired state.
Show the business change list (notification, current → requested, changed or
already matching). If all match, return `exact_match_no_change`; create no
package and request no import approval. A deliberately empty selection means
`no_selection`, not a completed configuration.

Preserve the [minimal FSM package contract](references/execution-contract.md#minimal-fsm-upsert-contract).
The helper can prepare it offline from the original immutable export and the
validated selection; it cannot upload or import. Keep unselected rows unchanged,
include only changed rows, preserve other serialized values and required members.

Delegate final validation, Task Hook, immutable preview, and submission to
`core.data-loader`. Return its mandatory reports **unchanged**. Include required
provider-key fallback, archive, task, scope, and notification-delivery verification evidence in
the internal preview inputs; never suppress required Data Loader output.
Use Core's current approval question and live-session behavior unchanged; its
approval is the only notification-persistence gate. Do not copy, reword or persist
the Core preview or approval state as a resumable approval artifact.

Export consent, candidate selection, a filled CSV, and runbook creation are not
this approval. An ambiguous or stale approval never submits. Respect the
selected core workflow's explicit auto-approval contract when applicable; this
skill does not create additional approval gates or grant auto-approval itself.

## 5. Monitor and verify

Route a saved pending_readback continuation directly through the resume node;
do not repeat intake, capability preflight, template/current exports, or selection.
Validate the saved target, runbook binding, approved archive, and execution
reference before checking status.

After accepted initiation, save `pending_readback` and preserve the exact Data
Loader initiation report. Core submission ends at its receipt; the pillar then
automatically monitors that same request every 30 seconds for up to 1800 seconds
under the linked status-continuation policy. Announce the limit and stop option;
honor submission-only or stop instructions. Monitoring never replays submission.
Keep `pending_readback` after import success until the separately authorized
fresh saved-settings export matches. A monitoring-window timeout retains pending
state and offers the policy's next-check choices; it does not establish load failure.
An explicit continuation reuses the same run and existing execution reference.
Return `verified` only when every requested row matches the same provider key,
scope, and approved state. A failed or uncertain load/readback returns
`readback_failed`; do not resubmit or auto-correct.

## Internal records and failure handling

Live inspection and implementation persist source intent, environment, export
receipts, scope decisions, local review provenance, selections, permitted
execution references, and run state under the existing project/run location in
the execution contract. Core submission previews and approval state remain only
in their live session. Resume monitoring through the persisted execution
reference; never reconstruct or replay approval from saved local review files.
Register durable artifacts and record estimated token usage as required. Keep
audit JSON, raw CSV fields, hashes, process IDs, and internal state labels out
of routine business conversation. Show concise status, useful review files, and
the next business action; reveal diagnostics only when needed or requested.

Keep the existing failure classes, timeouts, redaction, and no-replay rules.
Translate blockers into their business consequence and one actionable next step.
Do not bypass shared export, validation, authentication, or Data Loader routes.
Optional Alerts Composer requirements remain `not_requested`,
`ready_for_handoff`, or `deferred`; this skill never configures alerts.
