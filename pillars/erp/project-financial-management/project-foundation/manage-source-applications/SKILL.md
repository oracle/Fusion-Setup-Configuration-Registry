---
skill_id: "erp.project-financial-management.project-foundation.manage-source-applications"
name: "Manage Source Applications Setup Task Guidance"
description: "Manage Source Applications using FSM by default, REST for one record with DFF values, or FSM creation followed by REST DFF updates for multiple records."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_SOURCE_PRODUCTS"
task_name: "Manage Source Applications"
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
version: "0.3.4"
inputs:
  - "project_context"
  - "target_environment"
  - "operation"
  - "records"
  - "approved_spaced_codes_when_user_keeps_exact_codes_with_spaces"
  - "native_template_and_populated_baseline"
  - "complete_business_snapshot"
  - "active_task_context_for_live_import"
  - "integration_mapping_agreement_when_applicable"
  - "deployed_dff_metadata_and_context_evidence_when_dff_requested"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "original_fsm_input_zip"
  - "execution_result"
  - "diagnostics"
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
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-source-applications/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-source-applications/current/"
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
  - "Prepares an original native FSM CSV ZIP for one or many absent source-application codes."
  - "Delegates approved FSM upload and import to the supported Data Loader session workflow."
  - "For DFF-bearing requests, creates and verifies one base code through REST, then applies separately approved DFF updates through REST or updates explicitly requested DFF values through REST after approval."
required_privileges:
  - "Authorized standard lookup/DFF read access and task-specific setup maintenance privileges for PJF_PM_PRODUCT_CODE and requested deployed DFF values."
  - "Export Import Functional Setups User role and the privileges required by the owning Data Loader workflow, for FSM phases only."
---

# Manage Source Applications Setup Task Guidance

## Purpose and scope

Create one or many absent customer-defined source-application codes under the
existing `PJF_PM_PRODUCT_CODE` lookup, validate a proposed batch, or return
exact existing-state no-ops. Explicitly requested deployed DFF values and an
existing enabled context can also be set through the selected REST phase.
This task identifies originating applications;
it does not configure integrations, credentials, transaction sources, projects,
tasks or `SourceProjectReference`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_SOURCE_PRODUCTS`
- task_name: `Manage Source Applications`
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

## Selected route and read order

Choose the route from normalized business intent before exports or any write:

| Requested intent | Route |
|---|---|
| No DFF or context change, any record count | Existing native FSM route |
| DFF or context values on exactly one requested record | REST base create/save/verify, then separately approved REST DFF update |
| DFF or context values anywhere in a multi-record request | FSM for absent records, then REST for requested DFF values |

Count the original validated records, including no-ops; do not change the route
when only one row remains to create. A mention such as "leave DFF unchanged"
is not DFF write intent. A named DFF value, context selection, or unresolved DFF
change must never be discarded to obtain the FSM route. Resolve vague fields
first. No silent fallback between routes after an error.

Select `core.fusion-api.apps-common.lookups` and its standard-lookup workflow
for the lookup REST phases; it uses `core.fusion-api.rest-api-client` for the
declared calls. The task supplies the exact PJF parent/code scope, resolved
metadata, preservation checks and separately approved phase proposals; the
owning Core workflow retains preflight, authentication, execution and retry
controls. The DFF route,
metadata evidence, supported field types, exact write contracts, approvals and
partial-success recovery are defined in [DFF routing](references/dff-routing.md);
load it whenever DFF intent is present. `scripts/plan_request.py` provides an
offline proposal after deployed metadata resolution and before any native ZIP
preparation. It splits FSM business inputs from retained DFF intent; it
never calls Fusion or grants approval. Ordinary requests keep using
`scripts/prepare_fsm_input.py` unchanged.

Select `shared.setup-export.task-level-export` and `core.data-loader` only when
an FSM phase has absent records to create. Native catalog metadata above remains
FSM; this task-local branch does not change that catalog. DFF requests use no
FSM DFF columns, modified metadata, APPLCORE endpoint, browser writes, arbitrary
HTTP or private core adapters.

Load the task-node execution guide returned by the planner, this manifest, the
compiled registry and each reachable source anchor. `ora_input_validation.md`
owns request shape, `ora_defaulting_rules.md` defaults,
`ora_reference_lookups.md` all lookup mechanics,
`ora_dependency_readiness.md` dependencies, `ora_design_enforcement.md` policy
and `ora_error_handling.md` failures and preview terminals. A ready validation
plan is permission to prepare a preview, not proof that an import succeeded.

## Business inputs

Require the selected project/target, `operation=create|validate|update_dff` and a
nonempty `records` list. For create/validate, require exact `LookupCode` and
`Meaning`; optional
fields are `Description`, `EnabledFlag`, `StartDateActive`, `EndDateActive`,
`DisplaySequence` and `Tag`. For create/validate, each row may additionally
contain a nonempty `dff` object with resolved writable segment API names, including
`__FLEX_Context` when requested. For `update_dff`, require existing `LookupCode`
and nonempty `dff`; supplied standard fields are equality assertions only,
Meaning is optional, and omitted EnabledFlag is not defaulted. Tag is optional
nonblank text of at most 150 characters; preserve its exact value without trimming or interpreting it. For
integration use, obtain the originating system and owner agreement on the exact code mapping. No automatic identifier correction.

Preserve lookup-code case and exact characters; uppercase is not required.
For a code containing spaces, explain Oracle's recommendation to use underscores
with a strong practical nudge and ask for confirmation of the underscore-separated
replacement. Use this user-facing wording, substituting the actual code:

> **Strongly recommended:** Replace spaces with underscores and use
> `MY_SOURCE_APP`. Spaces may cause API access or update problems. DFF and
> Context Segment updates on spaced codes are unsupported by this skill.
>
> Please confirm the revised code.

Keep testing/environment details out of this user-facing prompt. This is an
advisory with a user decision, not a claim that Oracle universally rejects spaces.
Do not offer keeping spaces in the initial nudge. If the user explicitly insists
on retaining the exact spaced code, accept that decision for supported operations.
Only after explicit approval to keep a code, include that exact string in the
top-level `approved_spaced_codes` list and retain the user's decision in the
project record. The helpers stop for the decision when it is missing. Do not
silently trim, uppercase, replace spaces, or treat this acknowledgment as
approval to submit data. Blank/overlength codes and control characters remain
invalid. Revalidate the whole request after any user correction.

DFF or Context Segment writes on a code containing spaces are currently
unsupported by this skill. Keeping spaces does
not waive this limitation.
Before any base creation or batch submission, hold the whole request if it
would write such values. For a new code ask for an underscore-separated
replacement; never silently rename an existing code, discard DFF intent or
create a partially configured batch. Approved spaced codes without DFF changes
remain supported through FSM; matching existing DFF values may return a
read-only no-op. This is a current skill capability limit, not an Oracle-wide
prohibition. See [DFF routing](references/dff-routing.md).

When a supplied Display Sequence is negative or fractional, ask the user for a
positive whole number, such as 10 or 20, and wait for the corrected input before
preparing a preview. Never round, take the absolute value, or invent a sequence.
Describe positive values as this skill's guidance: Oracle documents an integer
field, but not a nonnegative-only rule. Existing saved negative values remain
unchanged when not requested; zero handling and omission behavior are unchanged.
See the evidence and input rules in `ora-resource/ora_input_validation.md`.

Accept one operation for the whole batch. Reject duplicate request identities,
conflicting codes and duplicate exact meanings across the request and current
state. Existing codes matching every supplied/defaulted field are no-ops;
omitted optionals impose no change. Any conflicting or invalid row blocks the
whole request. Never reinterpret create as update. Standard-field updates, existing-code
end-dating/disabling/rename/delete, audit inputs, parent/security changes,
translations and children other than the declared DFF route remain unsupported.
Under create, differing existing DFF values are conflicts too. Only an explicit
DFF-update intent may normalize to update_dff; this never permits standard-field
updates. Null/blank DFF clears, context definitions/deployment, and unsupported
DFF value-set/type contracts block before any write.

## Preflight

Before external work select the route and confirm the selected environment
identity, exact task and lookup scope, authorized export/read/maintenance privileges, project paths and
native catalog flags for an FSM phase. DFF routes additionally require fresh
deployed metadata, context options, complete DFF state and the exact approved
REST effects described in the reference. Active project Run Book/task identity
is required for every live route; no configuration edits to force acceptance.
Before package preparation check genuine export results
and logs, compatible release/schema, complete current business reads, protected
parent/rows, every input and the original-source mapping. Unknown or failed
checks stop the affected step. Before upload require the routed active Run Book,
exact task context and the owning Loader's completed validation and approval;
an export, local receipt or design approval does not satisfy those checks.

## Original exports and preparation

This section applies only to the FSM phase. For a hybrid request, prevalidate
all DFF intent first, retain it separately, and pass only the planner
`fsm_request` to the unchanged FSM helper. It contains standard fields for absent
rows only. Never pass DFF keys to native CSV preparation or Loader validation.

1. Bind exact project, environment and task. Use the shared exporter to acquire
   a fresh exact-task template and an authorized populated baseline. Store both
   ZIPs and their available ProcessLogs under the current project's `exports/`.
   Inspect process results and logs; a download or completion flag alone is not
   a business-success result. Keep export ProcessId, metadata sentinel ProcessId
   and underlying ESS request distinct. Do not invent or rewrite metadata.
2. Execute the declared parent and fully paginated code GET resolvers. Retain
   the complete protected business snapshot. FSM exports can omit seeded rows;
   missing export rows do not establish absence. Require consistency between
   native baseline rows and current business reads. Failed/incomplete reads
   mean unknown. Require exactly one existing extensible parent. The proposed
   package needs its native parent row unchanged; if that row is unavailable,
   stop rather than manufacturing it or switching routes.
3. Validate/default the whole request and classify no-ops. Prepare the original
   ZIP with `scripts/prepare_fsm_input.py`. Its required CLI is `--template`,
   `--baseline`, `--snapshot`, `--request`, `--environment`, `--project-id`,
   `--output` and `--receipt`; `--dry-run` validates without writing files.
   Template/baseline paths must be under this project's exports; snapshot and
   request under artifacts/baselines; new ZIP/receipt under artifacts. Reject
   unsafe paths, symlinks and overwrite conflicts. This helper is offline: it
   cannot authenticate export provenance, assert fresh live reads, run rules
   for the host or grant execution approval.
4. Snapshot JSON contains `environment`, timezone-aware `captured_at`, the
   actual `parent` GET object, combined `items` from every collection page and
   `hasMore=false` only after verified pagination completion. The host owns
   acquisition, source authority and fresh target binding. The business request
   contains `operation`, `records`, optionally `approved_spaced_codes` for exact
   user-approved space-containing identifiers, and optionally `integration_usage` with
   `system` and `owner_agreement`. Never feed invented observations to the helper.
5. Keep exactly the native members: `FND_APP_STANDARD_LOOKUP.csv`,
   `ORA_FND_APP_STANDARD_LOOKUP_CODE.csv`, `ASM_SETUP_CSV_METADATA.xml`.
   Preserve the baseline parent CSV and original template metadata bytes.
   Output only absent requested child rows; derive their fixed parent join.
   Do not change native headers or drop a member. Optional new-row fields use
   empty CSV cells; map supplied Tag to the existing native Tag column without
   changing headers or metadata. New audit cells remain empty and Fusion-managed.
   Disclose explicit `EnabledFlag=Y` when omitted. Convert valid ISO dates to native
   `YYYY/MM/DD`; preserve integer precision without floating-point conversion.
6. All-no-op returns `ALREADY_CONFIGURED` without a ZIP/import. Validate returns
   `VALIDATED_FOR_PREVIEW` without import or a prepared submission ZIP. Mixed
   no-op/new requests report every row and package only new children. Local
   preparation is not schema approval by Fusion or business completion.

## Data Loader handoff

For live work, the routed project workflow must have a genuine active Run Book
and the exact task context/sequence. Resolve prerequisites through their owners;
do not edit configuration or create a substitute Run Book to force acceptance.

Delegate the original ZIP unchanged to the current `core.data-loader` workflow.
Its documented entry point is `scripts/upload_and_initiate.py
--interactive-session` from that skill folder, with task context, exact task
name and sequence. Do not pass a Data Loader business-object override for FSM.
No task adapter may import core functions or reproduce its approval plumbing.

The owning session captures source bytes once. Evaluate its captured records,
nativeSources and taskValidation through every applicable task-rule node;
compare against the independently verified business request, native originals
and complete baseline in memory. Do not reread the ZIP or return a blanket Pass.
Reconcile current state before the session's final preview; drift cancels the
proposal. Original-input receipts cannot stand in for live checks.

Display the owning Loader's business preview and obtain its contextual approval
on the same retained process. Its own approval workflow is authoritative; do
not add a second task approval for the same import. Do not persist or reconstruct
Loader payloads, previews or approvals. After changes, expiry, lost handle or
restart, use a fresh session and approval. Upload/initiate once; no automatic
retry or direct-record REST fallback. Return accepted initiation as specified
by Data Loader; acceptance is not completed source-application setup.

## Status, independent verification and recovery

For a requested status/result check, use the owning Loader's status workflow
and retrieve its errors and available FSM ProcessLog. Preserve partial results
and external identifiers; do not poll automatically outside that workflow.
For a new REST record, save and independently verify the base before planning or
submitting any DFF PATCH. Never include DFFs in the initial POST. Retain pending
DFF intent and report partial configuration until the second phase is verified.
For REST results use independent item and complete collection/DFF GETs instead
of a Loader status lookup. For a hybrid run, verified FSM creation is the
prerequisite for the separate approved REST DFF phase; import acceptance is not
that prerequisite. The task remains partially configured until all requested
DFF values are verified.
A separately authorized saved-state export may supplement the complete parent
and lookup-code GET baseline. For an approved spaced code with no DFF change,
a fresh successful FSM setup-data export plus complete parent/collection reads
can independently verify standard fields when its returned item URL is unusable.
Require the exact code once, matching requested/defaulted fields and preserved
parent/prior rows; retain the export and ProcessLog. This does not verify DFFs
or waive the temporary spaced-code DFF-write hold. Require every newly requested code exactly once,
all requested/defaulted fields (including supplied Tag) matching, unchanged
parent business controls and every pre-existing business row unchanged, except
exact approved DFF changes for update_dff. Compare business values, not volatile
links/audit timestamps. Report actual omitted optional values and availability.
Do not claim end-to-end integration or project import success.

Timeout, response/receipt loss, partial import or persistence failure stops
writes. Classify uncertain results `UNKNOWN`, retain known identifiers and
reconcile the original request through supported reads/status. Never blindly
replay, assume rollback, delete fixtures or use another execution route.
Any corrective FSM write needs a new supported session and its normal approval.
Any corrective REST write needs a new exact preview and approval; never replay
the parent create after a DFF-only failure.

## Controlled acceptance gate

Before production rollout, verify native parent presence, omitted-field behavior,
both rows of a two-record create, repeat no-op and preservation in an isolated
sandbox through this route. Use unique synthetic codes and obtain the owning
Loader approval for live submission. If observations differ, stop rollout and
revise the affected design before another write. A checksum-only test, local
unit pass, ready graph or accepted job does not satisfy saved-state acceptance.
Include supplied and omitted Tag, exact repeat no-op, and changed-Tag conflict
in task-local regression checks. A controlled native FSM test on 2026-11-10
saved supplied Tag values on both new test rows, confirmed by complete collection
readback; all 21 existing records remained unchanged. Its appended context
column did not persist, so this evidence expands only Tag support. This observation
does not claim a new full acceptance campaign or UI parity. Independent UI/export
parity and current merge audit remain separate developer acceptance gates.
The controlled acceptance gate also applies to staged REST base-create/save/verify
then DFF update, context-specific value writes and the combined multi-record
FSM/REST workflow. Assess applicable completed acceptance evidence against the
supported scope; offline tests and metadata support alone do not satisfy this gate.

## Durable outputs and result

Use the manifest's project artifact locations for original input/mapping,
validation, diagnostics and run records. Exports stay under the current
project's exports directory. Register artifacts and update the relevant project
state through the declared project services. Track token usage. Keep sensitive
setup data untracked; credentials and token caches remain outside the repository.
Original workflow input artifacts are distinct from Loader's private in-memory
submission material.

Return JSON with task_code, environment, status, per_code_outcomes,
requested_values, observed_values, availability, original_input_ref,
verification_status, preservation_status, artifact_refs and next_action.
Include selected_route and separate base_state, dff_state and pending_dff per
code; never mark the whole task complete from base creation alone.
Use CREATED / UPDATED_DFF / PARTIALLY_CONFIGURED / ALREADY_CONFIGURED / VALIDATED_FOR_PREVIEW / BLOCKED / FAILED /
UNKNOWN / VERIFICATION_PENDING as observed. Diagnostics carry stage,
failure_class, redacted message, known external IDs and errors array. Separate
accepted initiation, terminal process status, business verification and Run Book
state; never complete the business task from a proposal or acceptance alone.

Owner/reviewers: PPM Pillar Lead/SME, FSCR core owner and QA/automation reviewer.

## Public product guidance

Use the latest available public
[Applications Common documentation](https://docs.oracle.com/en/cloud/saas/applications-common/),
[native CSV package rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
and [task import process/results](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Task_CSV_Import.html).
Public Applications Common documentation currently resolves to 26D; a target
reporting a later native release needs independent target tests. Public generic
import documentation does not establish same-task matching or omission parity.
