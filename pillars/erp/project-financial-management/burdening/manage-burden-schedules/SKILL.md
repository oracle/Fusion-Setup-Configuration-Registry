---
skill_id: "erp.project-financial-management.burdening.manage-burden-schedules"
name: "Manage Burden Schedules Setup Task Guidance"
description: "Prepares supported native burden schedule imports, delegates business validation and compilation to Fusion, and checks standard status and exported configuration with explicit verification limits."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_MANAGE_BURDEN_SCHEDULES"
task_name: "Manage Burden Schedules"
parent_skill_id: "erp.project-financial-management.burdening"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.4.0"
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
  - "erp.project-financial-management.project-organizations.manage-project-organization-classifications"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-schedules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-schedules/current/"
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
    - "26.10 maintenance"
side_effects:
  - "Writes project-local validation, native preview and execution handoff artifacts."
  - "Reads standard setup exports and process status/error evidence through the selected owning workflow."
  - "A separately approved core.data-loader FSM import creates the bounded schedule and can trigger compilation of globally eligible versions."
required_privileges:
  - "Authorized target setup-task export and separately approved import access."
  - "Authorized read access to standard task export and process status/error artifacts."
---

# Manage Burden Schedules Setup Task Guidance

Required reviewers: ERP PPM pillar lead or product SME, FSCR A-Team/core reviewer and FSCR QA.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Burden Schedules` under `Burdening`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_BURDEN_SCHEDULES`
- task_name: `Manage Burden Schedules`
- parent_skill_id: `erp.project-financial-management.burdening`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Burdening`
- functional_area_code: `PJF_BURDENING`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Burden Schedules` under `Burdening`.

## Setup Task Metadata

- Task name: `Manage Burden Schedules`
- Task code: `PJF_MANAGE_BURDEN_SCHEDULES`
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
4. Evaluate the current task rules using standard native exports and available supported lookups. Delegate server-side eligibility, hierarchy validation and compilation to Fusion. Disclose verification limits and the importer's possible global build effects in the immutable preview. The owning Data Loader workflow retains validation and artifact-specific approval. No custom BI Publisher report, model, SQL, installation or report privilege is required.

For import, follow the installed `core/data-loader/SKILL.md` with the exact
native archive and project/environment/task context. Complete task rules and
current package/reference checks and the verification-limit disclosure on the final immutable upload artifact before preview and
approval. The Loader owns its persisted artifact, preflight/Task Hook envelopes
and single artifact-specific approval. Do not substitute task-owned approval
files or require a retained process. After approval, the owner verifies its
saved artifact/context without rereading the original source or rerunning task
rules. Missing or changed protected state requires fresh validation and approval;
known impact drift invalidates the proposal before submission.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Burdening`
- Setup task name: `Manage Burden Schedules`
- Setup task code: `PJF_MANAGE_BURDEN_SCHEDULES`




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

Use the parent functional-area skill `erp.project-financial-management.burdening` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Readiness and supported scope

Before evaluating the shipped registry, select this exact task code/name and
check ready task/reachable-node status, unique IDs, start node, supported actions,
source headings, one definition per named resolver, and all prerequisite and
transition targets against the current resources. Stop on stale or incomplete
sources; do not repair or compile the graph at runtime or override readiness.
Follow the observed declared outcome only after all prerequisites succeed,
record sanitized node/evidence references, and stop on an undeclared outcome.
Only a declared terminal ends the graph; its readiness result is not approval
or proof of a Fusion change.

Source validation must compare the compiled nodes and resolver bindings with
current source tables, not trust stored ready flags. Prerequisites are an AND
join. Apply only the reached action: validate_input checks supplied shape and
required values; resolve_dependency checks prerequisite evidence; reference_lookup
uses its one declared source/request/match/mapping contract; apply_default applies
only its documented condition and override policy; design_enforcement applies
the owning policy; evaluate_result classifies prior evidence; execution_gate
checks readiness and exact approval boundaries; error_handler classifies failures
and returns the safe next action; terminal returns only its declared result.
Lookups remain read-only unless a separately declared operation authorizes a
write through its owning executor. No graph action grants mutation permission.
Keep a sanitized task-local record of request fingerprint, current/completed
nodes and outcomes, evidence references, resolver/default findings, missing
facts, preview/approval fingerprints and safe resume stage. Uncertain prior
writes require reconciliation; never infer success, retry or start another task
from a readiness terminal.

**Execution release (0.4.0): standard native execution without custom reports.**
The existing operation scope remains: new standard Firm schedules with complete
nonoverlapping versions and multiplier rows; one new Provisional schedule with
one ready Y version and one multiplier; one description-only update to an
existing standard Firm schedule; and the held Actual-copy extension below.
Other updates, transitions, deletes, renames, independent translation/DFF
changes, no-hierarchy variants and standalone builds remain outside scope.
Multi-row Firm creates retain readiness Y. The existing single-version 0.10
case may explicitly use N; preserve that requested hold. The dependent 0.25
child fixture retains its one-code, ready-parent and no-child-override limits.
Do not generalize a historical fixture or claim broader lifecycle coverage.

Use current native shape, required-field, date, decimal, duplicate-name and
parent/child checks. Use supported standard exports/lookups for reference facts
they actually expose. Known invalid or ambiguous references block preparation.
A server-only eligibility fact unavailable through those routes is delegated
to Fusion business validation and recorded as not independently verified; it
does not create a custom-report prerequisite. Do not invent a reference,
silently substitute an organization or treat an empty failed lookup as absence.

Fusion owns business validation, eligibility, rate calculation, inheritance,
rounding and compilation. Do not reconstruct a compiled grid as a condition
of preview, submission or completion. No custom report or independent global
compiled-state reader is required to execute the supported native workflow.
Standard task export still cannot independently prove compiled flags, dates,
active compiled rates, complete pending-build scope or unrelated build effects.

For a description-only update, require one exact standard Firm baseline
header, only the requested description changed and seven header-only child
members. Retain the existing translation-description compatibility check and
disclose Fusion's possible propagation to matching translation descriptions.
Compare the standard post-export with the baseline; accept only the intended
exported changes and expected new-row bookkeeping.

At PJFBSC.HANDOFF, use the revised contract and current evidence. A draft-only
request returns prepared; a supported candidate with passed local checks,
available references and disclosed verification limits returns ready for the
normal Loader preview/approval. Missing custom reports or unobservable compiled
state must not cause a block. A failed mandatory standard export, known
reference error, invalid package or unsupported operation still blocks.
A readiness terminal does not submit data or establish Fusion success.

An old pre-submission report-related block is resume context. Preserve it, reuse
the active project/Run Book and exact requested name, reload this version and
the regenerated registry, and validate afresh. If a prior submission is possible,
reconcile its original request first. Never assume a clean retry.

## Required rule resources

Load the task-node execution guide returned by the planner, then these sources in order:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and execution handoff](ora-resource/ora_error_handling.md)

## Native package and channels

Use the current target's original ASM metadata and exact native headers. Preserve all eight members: PJF_BURDEN_SCHEDULE.csv, PJF_BURDEN_SCHEDULE_REVISION.csv, PJF_BURDEN_SCHEDULE_TRANSLATION.csv, PJF_BURDEN_SCHEDULE_RATE_MULTIPLIER.csv, ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL.csv, ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_REVISION.csv, ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_PROVISIONAL_REVISION.csv and ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL_RATE_MULTIPLIER.csv. For a released Firm or Provisional create only the normal header, revision and multiplier members carry new data; for description-only update only the header carries a row. Other members retain their native headers and no requested mutations. Do not invent a rate-set CSV or add internal IDs. A metadata entry without a corresponding exported member is not permission to create that member.

| Channel | Import | Export or readback | Boundary |
|---|---|---|---|
| FSM | Task-routed Data Loader for released creates and description-only updates after all gates | Current task template and populated export | Native task route; terminal process plus independent readback required |
| CSV | Inside the complete FSM ZIP only | Eight native members | No independent CSV upload or schema invention |
| REST | No standard burden-schedule write route selected | burdenSchedulesLOV provides header identity only | Award-project override Versions expose BuildStatus but cannot verify the global schedule population |
| ESS | No standalone build selected | Owning FSM export process receipts | Importer-triggered compilation is part of the import's side effects |
| FBDI | Not selected | Not selected | No task-specific contract established |
| HDL | Not selected | Not selected | No task-specific contract established |

## Compilation and completion

Native import can commit configuration before compilation and can compile
other eligible schedule versions, with commits per version. A single-schedule
ZIP or ReadyToCompileFlag N does not guarantee isolated build effects.
Before approval, disclose that execution relies on Fusion's business layer and
that global pending builds and collateral compilation are not independently
enumerated. Retain exact artifact/target approval; do not claim zero collateral
builds. If the user requires proven isolated effects or independently verified
compiled rates, state that this report-free route cannot satisfy that request.

Submit once through the installed core.data-loader workflow. Use its supported
status/error retrieval with finite polling and correlate the original
request/process/content IDs. Do not infer success from accepted/running status,
an unknown wrapper status, or absence of an error file that was not retrieved.
Use actual authoritative terminal receipts and available processing/row errors.

After terminal success, obtain a fresh, complete standard task export bound
to the same target/task. Compare the exact requested header, versions, raw
multipliers, supplied/defaulted values and relationships against the approved
archive. Compare all other exported records against the baseline, accounting
only for documented bookkeeping and the description-translation effect.
Observed mismatches or processing errors fail the case and require
reconciliation. Missing/failed/truncated readback leaves configuration unverified;
it must not become a pass or an automatic resubmission.

Report each outcome separately:
- Native process: succeeded, failed, warning, in progress or unknown, with IDs
  and the actual status/error artifact references.
- Exported configuration: verified, mismatched or not verified, with the fresh
  export and comparison evidence.
- Unrelated exported configuration: preserved, changed or not verified.
- Compilation/build results: delegated to Fusion; not independently verified
  by the standard export/status route.
- Global pending scope and unrelated compiled effects: not independently
  verified. Do not equate native configuration preservation with build preservation.

A successful native process plus matching export can finish the supported
setup execution as completed_with_verification_limits. Never label it a
fully independently verified compilation, rate calculation or zero-collateral
build. For a requested N version, report the requested hold and saved exported
fields; actual held/uncompiled state remains unverified by this route.
The optional local scripts/execution_result.py classifier enforces these
outcome labels after the owning workflow has evaluated the actual receipts
and exports; it performs no network call or evidence verification.

## Simple sandbox happy path

Use one new disposable name with existing structure, hierarchy, organizations
and cost codes. Preserve every supplied multiplier and date; a test is not
limited to a single 0.10 multiplier. Export a fresh native baseline, validate
shape/inputs and available standard references, and prepare the exact ZIP.
Preview business-layer delegation and possible global build effects alongside
the values and immutable hash. Obtain the owning workflow's approval, submit
once, review terminal status/errors and independently compare a fresh native
export. Report compiled rates/global effects as not independently verified.
A draft-only request ends at draft_prepared, without submission. Live acceptance
requires an actual approved import and post-export; local preparation is not
live test evidence.

## Error, Retry and Diagnostic Policy

Apply the standard failure taxonomy in `governance/error-handling-guidelines.md`. The owning client may refresh cache-managed authentication once for an authorized read; never replace an explicit token or replay an uncertain mutation. Data Loader returns after accepted initiation; later status checks belong to a separately selected owning workflow. Require finite wait/poll limits before any export/status polling, and on timeout report target, task, operation, process/request ID, last status, elapsed wait and safe next action. Persist sanitized diagnostics and partial-success errors in the declared project artifacts. Never print or persist credentials, authorization headers, token caches, private keys, full Base64 payloads or sensitive customer details.

## Actual-copy execution extension (0.3.3)

This explicit exception to the earlier Actual scope hold permits creating one
new Actual version linked to one existing dated Provisional version, with an
explicit unchanged copy of its complete raw multiplier set. It does not permit
reassociation, replacement of an existing Actual, multiple source versions,
changed rates, normal-member updates or building the new Actual version.
These other cases remain untested scope holds.

Use `validate_actual_copy` on captured native records and the complete fresh
native baseline after native-shape checks. Require the selected existing
schedule to be Provisional, a new Actual name, one source with valid start/end
dates and no existing Actual association, exact organization identities, T for
asmFlag (SME-provided EO default), one parent/revision/association hierarchy and
an exact multiplier copy. All normal CSV members must contain headers only.
Apply current package checks and available standard reference evidence before
the normal Data Loader preview/approval. Source-only eligibility is delegated
to Fusion. Treat copied dates as readback expectations. Disclose that Fusion
initializes Actual readiness N, while independent held/compiled state is not
available from standard exports.

Submit the exact approved archive once, retain its original IDs and review
status/errors. Independently export the task after terminal success and verify
the new Actual hierarchy, copied multiplier rows and intended Provisional link.
Compare all other exported values with the baseline, allowing only documented
association and object-version/update-time bookkeeping. Unexpected changes or
uncertain results require reconciliation, never automatic retry or unlinking.
Report compiled/held state and broader Actual lifecycle behavior as unverified;
this extension does not release other Actual operations.

## Public references

- [Standard schedule header LOV](https://docs.oracle.com/en/cloud/saas/project-management/26b/fapap/op-burdenscheduleslov-get.html)
- [Award-project override version API and BuildStatus](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-awards-awardid-child-awardproject-awardprojectid-child-awardprojectoverrideburdenschedules-burdenscheduleid-child-versions-versionid-get.html)
- [General version extract fields](https://docs.oracle.com/en/cloud/saas/project-management/26d/fabpm/bo_oraErpCoreProjectRatesSetup_ProjectBurdenScheduleVersion.html)
