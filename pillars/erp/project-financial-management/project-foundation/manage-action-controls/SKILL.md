---
skill_id: "erp.project-financial-management.project-foundation.manage-action-controls"
name: "Manage Action Controls Setup Task Guidance"
description: "Plan and validate source-application action restrictions and effective periods, then hand supported native FSM packages to Data Loader with task validation and independent saved-state verification."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_ACTION_CONTROLS"
task_name: "Manage Action Controls"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.2.1"
inputs:
  - "project_context"
  - "target_environment"
  - "business_request"
  - "complete_current_reference_and_rule_snapshots"
  - "current_native_template_and_preserved_baseline"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "business_proposal_and_consolidated_blockers"
  - "execution_and_verification_outcomes"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-action-controls/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-action-controls/current/"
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
  - "Produces a task-local business proposal and validation evidence."
  - "Prepares an original native FSM ZIP from verified current originals; never uploads or initiates it."
  - "Delegates requested native template or setup-data exports to Task Level Export."
  - "Delegates an eligible approved native FSM package to Data Loader; accepted initiation is not business completion."
required_privileges:
  - "Authorized lookup read access for PJF_PM_PRODUCT_CODE."
  - "Manage Action Controls task access and applicable setup export/import privileges, verified by the owning workflows."
---

# Manage Action Controls Setup Task Guidance

## Purpose and scope

Restrict selected actions on financial-enabled projects imported from a source
application, and on their applicable financial tasks, for an inclusive effective
period. A row prevents the action; it does not grant permission. Projects enabled
only for execution are outside this control. There is no Business Unit or Project
Unit key. PFM and GMS share these rules; do not create duplicate offering copies.

Supported business intents are adding a restriction, setting or clearing its To
Date, and requesting another From Date as an additional period. Source Application
and Action are immutable on an existing rule. Delivered action definitions,
source-application creation, plan types, flexfields and control-rule removal are
outside this skill's writable surface. The delivered choice `Delete Financial
Task` remains a restriction choice.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_ACTION_CONTROLS`
- task_name: `Manage Action Controls`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Read order and execution discipline

Read this manifest, the compiled registry and the node execution guide supplied
by the installed Task Hook workflow. Then load all reachable source anchors in
`ora-resource/ora_input_validation.md`, `ora_dependency_readiness.md`,
`ora_reference_lookups.md`, `ora_defaulting_rules.md`,
`ora_design_enforcement.md` and `ora_error_handling.md`. These Markdown files own
their respective rules; the registry is generated from them. An incomplete plan
blocks preview and execution. A ready graph establishes a validation contract,
not a successful import or current target eligibility.

The packaged `references/native-contract.json` defines the 13 supported delivered
action codes/descriptions and this task's native schema. Match delivered choices
locally; native FSM owns environment-specific Action alternate-key/ID validation.
Do not treat a customer-supplied catalogue as a replacement for the profile.
Validate current template/baseline task, environment, release, headers, attribute
types and snapshot hashes on every preparation. Changed structure or context
blocks that run for review. Keep the original metadata unchanged.

The task uses native YYYY/MM/DD dates, carries all 19 reference cells unchanged
for same-key updates, and applies the explicit new-row reference mapping in
design enforcement. Batch results can be partial: retain each row's outcome and
reconcile independently. Full rollback is never promised and uncertain rows
are never automatically replayed.

## Business inputs and effective periods

Collect the exact environment/project, intent, existing Source Application and
delivered Action, and explicit From Date. Accept source/action codes or uniquely
resolved business labels; identifiers are looked up, not requested from the user.
Require real calendar dates. ISO YYYY-MM-DD is the business proposal format,
not an assertion about native CSV serialization.

| Business intent | Matching and resulting effect |
|---|---|
| Add restriction | Source Application + Action + From Date identifies the proposed row. An exact existing match is ALREADY_MATCHES; conflicting values require explicit change intent. |
| Set, end-date or reopen | Match the same source, action and exact existing From Date; change only To Date. A finite end is inclusive. Explicitly clearing the end opens the interval. |
| Change From Date | Retain the original row. Treat the requested From Date as an additional rule and validate it against the original and every other period. |

High-level omission of To Date preserves an existing finite value. A new row may
have no end. Native FSM omission/blank/null clears To Date, so preparing a native
update that retains a finite end must explicitly carry the saved value. Show the
resolved carry/set/clear effect in the preview. Explicit blank/null in the
business request expresses clear intent; it is never a literal native null token.

Require From Date on or before a finite To Date. Reject inclusive overlap for
the same source/action in saved state and across requested rows. Same-day periods
are allowed; consecutive periods must begin after the previous inclusive end.
Different sources/actions are independent. Reopening a period must also check
future restrictions. Preserve source/code case and exact identities. Display
lookup enabled/effective state without imposing an unreviewed active-only rule.

The UI's session-local current-date initialization does not establish a native
import default. Always carry the explicit intended From Date for FSM work.

## Offline business proposal

`scripts/plan_request.py` checks domain rules, prepares original native inputs
and compares independent saved-state exports. It has no network, credentials,
export, approval, upload or submission capability. For a business proposal:

```sh
python3 pillars/erp/project-financial-management/project-foundation/manage-action-controls/scripts/plan_request.py --project-root <selected-project> --request <request.json> --snapshot <snapshot.json> --output <proposal.json>
```

The request has `environment`, `operation` (`add_restriction`, `set_to_date`, or
`change_from_date`) and nonempty `records`. Each record has `source_application`,
`action`, `from_date`, optional `to_date`; `change_from_date` also needs
`original_from_date`. Snapshots contain the same `environment`, timezone-aware
`captured_at`, `complete: true`, `source_applications` (code, meaning, optional
status) and `rules` (source_application, action, from_date, to_date). Optional
`actions` may corroborate the packaged choices; it cannot add or redefine them.
The host must independently establish authoritative scope,
freshness, completeness and target binding using the declared resolvers; flags
in a JSON file cannot authenticate those facts. The helper cannot verify them.

Use BUSINESS_RULES_PASSED only for this offline result. `payload_prepared` is
false and `execution_status` is NOT_SUBMITTED even when every row passes. A
synthetic snapshot or local proposal cannot satisfy current native artifact
checks, Task Hook evaluation or saved-state acceptance.

To prepare the original native ZIP, add the following to the proposal command:

```sh
--template <current-template.zip> --baseline <complete-current-data.zip> --package-output <new-input.zip>
```

The proposal receipt is written to `--output`. The snapshot also carries
`native_template_sha256` and `native_baseline_sha256` bound to those
exact originals. Its rules must equal the complete parsed native baseline.
Native preparation also requires the task-owned acquisition evidence described
in `ora-resource/ora_reference_lookups.md`. Populate `snapshot.baseline_export`
with the selected environment, task code, positive string process ID, data
export kind, original `process_response`, `result_items`, `result_has_more` and
baseline archive SHA-256. Require the matching process's
`ProcessCompletedFlag: true` and a successfully read complete result collection
(`result_has_more: false`). Every returned result item must explicitly succeed.
An empty result array is supported only when the original native ZIP also has
one matching task/target/release metadata record and one `ProcessStatus` equal
to `COMPLETED`. A completion flag alone, missing collection or failed result
cannot establish a baseline. The proposal records which completion evidence was
used. The lookup resource owns candidate-download and acceptance sequencing.

Populate `snapshot.framework_evidence` with the configured Fusion base URL,
environment, FSCM context-root URL, original discovery response, selected
version, observation time, and the paths and framework headers of the source
parent, all code pages, export process, result and baseline download GETs. Use the
existing public REST client with `--header REST-Framework-Version=9` after
discovery confirms compatibility. The exact lookup and export paths remain
owned by the reference resource.
The baseline FileContent GET also requires `--header Accept=application/octet-stream`
and a new `--output` destination in the selected project's `exports` directory.

These records come from authorized owner reads and their retained run evidence.
The caller establishes their provenance. A caller-supplied JSON record alone
cannot authenticate that Fusion was read. Missing or inconsistent evidence
blocks preparation before a package is created.

All checks finish before any ZIP is produced. Preserve the native members,
physical headers, CSV encoding/newline and template ASM bytes. Include changed
and new rows only; all-no-op returns ALREADY_MATCHES with no ZIP. The receipt
records PREPARED_FOR_DATA_LOADER, hashes and per-row intent. Preparation does not
construct the Loader's protected upload artifact or grant approval.

For later authorized verification, compare independent saved state:

```sh
python3 pillars/erp/project-financial-management/project-foundation/manage-action-controls/scripts/plan_request.py --reconcile <proposal.json> --baseline <original-data.zip> --after <independent-current-data.zip> --environment <selected-environment> --project-root <selected-project> --output <new-verification.json>
```

The comparison checks every requested key/end and every prior protected row,
including all 19 reference cells. It returns per-row VERIFIED/MISSING/MISMATCH
and aggregate VERIFIED/PARTIAL/MISMATCH/UNKNOWN. Known successes are retained;
missing or conflicting effects require reconciliation before a new correction.
Every mode requires `--project-root` and `--output`. Select an initialized FSCR
project with a matching `state/project-state.json`. Supply paths under that
project's `artifacts`, `exports`, or `baselines` directories and use existing
directories under `artifacts` for distinct new output files. Use real directory
paths with no symlinks or traversal. The helper checks ownership and write
permissions on the project directories and holds directory handles for file access.
Run the file CLI on native Windows, macOS or Linux. On Windows, select an
initialized project on a local fixed drive. Project directories must be owned
by the current user and grant write access only to that user, SYSTEM or
Administrators. New outputs use a protected Windows ACL granting access to
the current user and SYSTEM. On macOS and Linux, the helper uses
descriptor-relative, no-follow file operations and creates private output
files with mode `0600` or more restrictive permissions. The caller owns
acquisition provenance and the selection of the project.

If local output persistence fails, leave any reported files in place and
retry with fresh names for every requested output. Only hand off a ZIP with
its successfully written matching proposal receipt.

## Framework workflow and native-package handoff

Preflight must establish inputs, exact target/task identity, privileges, catalog
flags, original artifact integrity, supported native schema and every applicable
task rule before external effects. Redact credentials, tokens, private keys,
opaque URLs and sensitive payload values from diagnostics; retain only the
business findings and framework-owned evidence references needed for follow-up.

The explicit upfront source gate is MAC.SOURCE_LOOKUP, a reference_lookup step
immediately after input validation. Invoke the Apps Common standard-lookup
workflow through its supported REST client for the selected target:

```text
GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PM_PRODUCT_CODE
GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PM_PRODUCT_CODE/child/lookupCodes
```

Read all code pages and require one exact LookupCode match, or one distinct code
for an exact Meaning. Keep the resolved code's case, enabled flag and effective
dates. A missing match, real ambiguity, access/service failure or incomplete
collection stops before defaults, native export acquisition, ZIP preparation
and preview. Report the distinct source error; do not create a source or infer
an active-only membership rule. The local planner consumes this verified result
as its source_applications snapshot; it does not perform HTTP or authenticate a
snapshot by itself. Later nodes reuse this validation-cycle evidence. Approved
artifact continuation retains the Loader's integrity-only policy rather than
repeating reference checks after approval.

1. Confirm exact project, environment, task, privileges and catalog eligibility.
   Select `core.fusion-api.apps-common.lookups` for standard lookup reads and
   `shared.validation.reference-data-validator` for reference validation. Use
   only the source/match contracts in the canonical lookup resource. Do not
   substitute an invented direct Action Control REST endpoint or browser route.
2. Select `shared.setup-export.task-level-export` for a fresh task template. Use
   its populated-data workflow only when a current-state export is explicitly
   authorized. Bind it to this task and retain original ZIP, process status,
   logs and release metadata under the current project's exports. A header-only
   template cannot establish saved state. Complete current rules must include
   historical, future and open-ended periods, not only rows active today.
3. Validate/default the whole business request, classify no-ops and consolidate
   blockers. Before original-package preparation require the declared delivered
   profile, native serialization, reference preservation and current-context gates.
   Retain the native PJF_CONTROL_ACTION_RULES.csv and
   ASM_SETUP_CSV_METADATA.xml contract. Preserve native member/header order and
   metadata; map attributes by name, never by XML position. Do not manufacture a
   separate delivered-Actions CSV or blank an existing row's 19 reference attributes. Rules
   omitted from an import are not requests to remove them.
4. After readiness is established, delegate the native ZIP, validated business
   request, exact task identity and preserved originals to `core.data-loader`
   through its installed FSM workflow. FSM has no Data Loader business-object
   override. `shared.validation.setup-data-validator` supplies setup-data checks;
   none replaces task-specific validation of the final immutable artifact.
5. Let Data Loader own its normal source preparation and supported Task Hook
   validation, preview, immutable artifact, approval binding, upload and
   initiation. Evaluate every applicable task node against that exact final
   artifact before its approval report. All failures block preview. Follow the
   owner's single approval workflow; a business proposal is not load approval.
   A live import also needs the routed active Run Book/task context. Do not
   manufacture a Run Book, approval or framework result.
6. Continue an approved intact artifact through the owner's integrity-only
   continuation. An artifact/context change requires fresh validation and
   approval. Submit once; no direct API fallback or automatic replay. Return
   initiation acceptance separately from completion.

## Result verification and recovery

For a requested result check, use Data Loader's status/errors workflow and retain
available FSM ProcessLog and per-row errors. After terminal success, obtain a
separately authorized task-bound populated export through Task Level Export and
compare each requested source/action/From Date/To Date, original rows and
unrelated rules. This is independent readback, not reuse of the submitted ZIP.
No-op means saved business values already match; it needs no import.

If a row fails, retain its native message separately from the FSCR error code.
Preserve successful, failed and unknown row outcomes. A completed process does
not prove every rule saved. On timeout or lost response, retain known process
identifiers, stop writes and reconcile using supported status/readback. Never
infer rollback, replay the whole batch or claim that a restriction was removed.
A corrective write is a new validated proposal through the owning workflow.

Collect all established independent blockers in one report. Deduplicate a shared
cause, list every affected field/row/check and mark dependent checks
**Not assessed**. Use the task error codes in the error resource to distinguish
missing business choices, unavailable/incomplete lookups, no match, ambiguity,
proven ineligibility, unavailable verification and unsupported execution.

| Problem | Affected fields/cases | Owner | Next action | User action |
|---|---|---|---|---|
| Established cause and task error code | All affected rows and checks; dependent checks Not assessed | Business owner for a missing choice; implementation owner for technical gaps | One concrete supported next step | Ask only for a genuinely missing business choice; otherwise none |

## Outputs and acceptance

Persist proposals, validation, source mapping, diagnostics and verified results
under the manifest's project artifact locations. Keep original exports under
the project's exports directory. Use the declared project services to register
artifacts, record runs/state and track token usage. Credentials remain in the
authentication owner's approved storage outside the repository.

Return task identity, environment, status, current/terminal Rule ID, completed
path, per-row requested/proposed/observed values, consolidated errors, verified
side effects, preservation status, artifact references, next action and safe
resume stage. Distinguish BUSINESS_RULES_PASSED, ALREADY_MATCHES, BLOCKED,
ACCEPTED, VERIFICATION_PENDING, VERIFIED, PARTIAL, FAILED and UNKNOWN. Only
independent matching saved-state evidence can establish VERIFIED.

Offline checks do not establish live import compatibility, saved-state
preservation, financial-project enforcement or independent UI parity. Qualify
create, same-key end change, explicit clear, changed-From additional period and
two-row behavior against the intended release before rollout. Keep any unrun
acceptance case visible. Source Application creation belongs to its own task.

Owner/reviewers: PPM Pillar Lead/SME, FSCR core owner and QA/automation reviewer.

## Native CSV guidance

Oracle's [native CSV package guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
specifies preservation of original formats and YYYY/MM/DD for Date attributes.
Applications Common currently publishes 26D guidance; later target releases are
checked against their own current native metadata and this exact task profile.
Those structural checks do not assert that a live acceptance test was run.
