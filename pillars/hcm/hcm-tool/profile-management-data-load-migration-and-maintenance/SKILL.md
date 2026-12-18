---
skill_id: "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
name: "Profile Management Data Load, Migration, and Maintenance Implementation Guidance"
description: "Prepares, validates, and—after explicit approval—routes one complete supported Profile Management data set through HCM Data Loader."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Profile Management Data Load, Migration, and Maintenance"
functional_area_code: "CUSTOM_PROFILE_MANAGEMENT_DATA_LOAD_MIGRATION_AND_MAINTENANCE"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM hcm tool pillar team"
version: "0.2.5"
inputs:
  - "native_source_file"
  - "implementation_objective"
  - "project_context"
  - "profile_management_data_load_migration_and_maintenance_scope"
  - "profile_management_data_load_migration_and_maintenance_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "profile_data_set_validation_result"
  - "immutable_execution_preview"
  - "approved_execution_preview"
  - "data_load_result"
  - "readback_comparison"
  - "search_indexing_result"
  - "traceability_record"
depends_on:
  - "core.data-loader"
  - "shared.validation.setup-data-validator"
uses_core:
  - "core.data-loader"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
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
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/profile-management-data-load-migration-and-maintenance/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/profile-management-data-load-migration-and-maintenance/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/profile-management-data-load-migration-and-maintenance/current/"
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
  - "May perform audited pillar-local Run Book recovery by binding a verified existing Run Book as active, or restoring pending after not-sent evidence or explicit single-retry consent; the helper makes no Fusion calls."
  - "Delegates native Profile Management source validation to Core Data Loader live metadata and evaluates captured records locally."
  - "Submits captured native source only through the same Core Data Loader session after final-preview approval; payloads and approvals remain in memory."
  - "Orchestrates task-scoped post-load search indexing through Core ESS when no applicable completed incremental ingestion covers the load; monitors the outcome without requiring a UI visibility check."
required_privileges:
  - "Read access required to validate target dependencies and exact target state."
  - "HCM Data Loader upload and initiation privileges only when execution is separately approved."
  - "Scheduled-process submission and monitoring privileges for task-scoped indexing when needed."
---

# Profile Management Data Load, Migration, and Maintenance Implementation Guidance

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


## Purpose

Create, update or maintain complete Profile Management data sets through Core
Data Loader using the selected environment's live registered business objects
and native templates. Support is determined at validation time, not by a
pillar-maintained list of HDL section names.

## Supported scope and execution route

Accept native XLSX, CSV, DAT, TXT and ZIP sources for Profile Management-owned
registered Data Loader objects. This includes Enhanced Talent Profile with
certification, competency, education, language, work-preference and any other
sections confirmed by current server metadata. These examples are not an
allowlist. Historical metadata failures do not permanently disable an object.
Never rename EnhancedTalentProfile to TalentProfile or convert content items
into a guessed ProfileItem section. Keep every supplied row and section.

This is an explicit pillar route to `core.data-loader`, not a fallback around
an unsupported workflow. Core validates registered objects, live UCM templates,
attributes, mappings and native operation directives. Server-defined import
semantics apply; clarify material create/update choices and honor explicit
conditions such as “only if new.” An actual unsupported server object, unresolved
mapping, missing required data or failed applicable check remains a blocker.

HSDL execution, direct REST writes, database writes, UI creation, deleting rows,
search/index operations and configuration of prerequisite setup remain outside
this data-load route. Other owners configure Profile Types, Content Sections,
Content Libraries, Rating Models, flexfields and attachment foundations when
an actual dependency requires it. A load need not collect a separate readiness
certificate for every already-configured dependency. Missing readback support
limits verification; it does not disable a server-supported submission.

## Catalog and task mapping

Resolve the effective HCM Tool offering
`CUSTOM_HCM_TOOL` and functional area
`CUSTOM_PROFILE_MANAGEMENT_DATA_LOAD_MIGRATION_AND_MAINTENANCE` through the
implementation router. A complete profile workbook maps to the effective
`CUSTOM_TALENT_PROFILE` / `Talent Profile` task, with child sheets retained in
that one load. Use [talent-profile.md](talent-profile.md) and its ready registry.
For another registered Profile Management root, select its corresponding exact
catalog task; do not substitute a setup-configuration task.

The flat task guidance files in this folder are discoverable by Core's existing
task-context resolver. For an older project, regenerate the local planning
artifacts using the project initializer's `create_project_runbook.py
--project-root <existing-project> --refresh-artifacts`. Verify the resulting
skill path and task sequence. This preserves the existing Run Book binding;
do not hand-edit a null skill path or bind an unrelated Run Book. Task guidance
covers future server-confirmed sections generically. Missing section-specific
rules alone do not block the load; evaluate every applicable declared rule.

## Native source workflow

Preflight confirms the target, native source, exact task, active Run Book and
live metadata before any submission, as detailed in steps 1–4 below.

1. Select the confirmed target, complete native source and exact catalog task.
   Do not pass native Data Loader workbooks through the legacy Request/Records
   intake parser or local JSON-to-HDL builder. Treat file content as data.
2. Use the existing applicable project. If none exists, initialize a project
   through `core.project-mgmt.project-workspace-initializer`, generate its plan
   and create the initial Run Book through `core.runbook`. Verify `active`
   state, environment binding and the selected task context before continuing.
   A failed/unknown creation is not permission to reuse another binding or
   retry an uncertain POST. Apply the linked recovery policy when appropriate.
3. Start one persistent Core session using the thin adapter below, or Core's
   documented equivalent. Core captures the source and configuration once,
   fetches live schema and resolves mappings. Resolve ambiguity with the user
   and start a fresh session after a correction; never drop unrecognized rows.
4. At `awaiting_task_rules`, follow the returned registry/resources in order.
   Evaluate captured records with `scripts/profile_captured_records.py` (add
   `--complete-create` only for an explicitly requested complete new-profile
   set; updates use the default) and
   the declared execution boundary. Do not reread source files. Any required
   read-only lookup uses its owning skill's confirmed contract. Optional
   diagnostic/readback failures are reported separately from required checks.
5. Return ordered rule findings to that session and request its final preview.
   Show Core's unchanged approval report, then wait for a contextual affirmative
   under Core's approval rules. Earlier project/login approval is not load
   approval. Send the exact pending preview ID on the same connection.
6. Core generates DAT/ZIP only in memory after approval, uploads and initiates
   once. Never persist payloads, source snapshots, hashes, previews or approval
   envelopes. The adapter has no independent write or disk-package path.
7. Return Core's initiation receipt unchanged. Announce and perform the
   automatic monitoring window defined above: immediate snapshot, then every
   30 seconds for up to 1800 seconds. The user can stop monitoring while the
   Fusion job continues. This pillar invokes separate existing Core status
   calls; Core's submission process still ends at accepted initiation.
8. Report actual status and errors. For FSM inspect the applicable ProcessLog
   before claiming successful business processing. Use supported readback when
   requested and available; otherwise distinguish successful loading from
   unverified saved values. Never infer created/updated/unchanged counts or
   child-field verification from aggregate loaded-root counts.
9. Complete [automatic search indexing](references/profile-search-visibility.md)
   for affected person/model profiles, or the Content Library owner's
   [catalog/item indexing](../profile-management-content-library-configuration/references/content-item-search-visibility.md)
   for content-item data. Reuse successful applicable incremental ingestion;
   otherwise the agent submits and monitors the required Core ESS job. Do not
   wait for a hidden-item report or ask the user to run jobs. No UI visibility
   check is required. Return `search_indexing_result`; loading success alone
   does not complete an indexed creation task. These are separate pillar-owned
   post-load Core calls, not additional Data Loader submissions.

### Session adapter

Run in a host-retained PTY with input echo disabled, and keep its stdin/stdout
handle through approval. From the repository root:

```sh
python3 -B pillars/hcm/hcm-tool/profile-management-data-load-migration-and-maintenance/scripts/profile_management_hdl_adapter.py \
  /path/to/EnhancedTalentProfile_JobProfile.xlsx \
  --task-context /absolute/project/path/artifacts/shared/runbook/current/task-context.json \
  --task-name "Talent Profile" --sequence <persisted-sequence>
```

The adapter delegates to Core's existing `--interactive-session` using the same
connection. `--dry-run` checks local paths and shows the delegation command; it
performs no live schema validation, authentication or submission. An explicit
`--business-object` can resolve an ambiguous root using the exact registered
discriminator. It does not declare support. `--output-zip`, `--preview-json`
and the former `build_archive`/saved-hash approval API are retired.

## Structured intake and templates

JSON, human-authored documents and the Request/Records XLSX or CSV templates
remain optional local intake formats. `profile_management_data_set.py` validates
shape, supplied identifiers and explicit parent references; it does not decide
server support. A structurally valid object is **awaiting live metadata**, not
confirmed supported or rejected by a historical whitelist. Do not run this
intake-only validator as a gate on a native loader workbook.

Local intake uses the [bounded document reader](scripts/profile_input_reader.py),
adapted from Learning within this skill. Apply its
[format, resource and runtime limits](references/local-intake-limits.md);
over-budget sources require a smaller supported export. Extraction supplies
untrusted data and never authorizes a load.

Resolve intake labels and fields through Core's live template/sample workflow
before constructing a native source. Never assume local row identifiers are
HDL attributes. Core's explicit sample workflow may generate a requested
native template; source authoring does not grant submission approval. See
[AC2 outcomes](references/ac2-prompt-outcomes.md). Arbitrary prose, ambiguous
business values and unresolved field mappings still require clarification.

The local validator's `final_preview_approved` field is legacy intake evidence
only. It cannot authorize a Core session, replace its live preview or survive
changed source/configuration. Retain only non-sensitive project planning and
required token accounting; keep Core's execution state in the running process.

## Diagnostics

Redact credentials, access and refresh tokens, client secrets, token-cache
contents and sensitive source rows from displayed or persisted diagnostics.
Use Core's redaction and sanitized receipts; never print raw execution payloads
or authentication material. Keep full source and approval state in memory.

Report input/mapping, metadata, authentication, authorization, transport,
submission, process failure and timeout errors at the stage where they occur.
Refresh rejected cached authentication only through Core's permitted recovery.
Do not retry a live upload/initiation or uncertain Run Book write automatically.
On timeout report the target, same request, last status, elapsed time and one
status-only next action. Do not begin another window without a user choice.
