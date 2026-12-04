---
skill_id: "erp.project-financial-management.burdening.manage-burden-cost-base-types"
name: "Manage Burden Cost Base Types Setup Task Guidance"
description: "Prepare burden cost base type create batches from business inputs and a native baseline; validate, review, export and govern supported code changes through the owning FSCR capabilities."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_MANAGE_BURDEN_COST_BASE_TYPES"
task_name: "Manage Burden Cost Base Types"
parent_skill_id: "erp.project-financial-management.burdening"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.6.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "export_content (for export requests; explicit blank template or current setup data choice)"
  - "business_create_records (optional; code, name and supported business choices)"
  - "business_dff_values (optional; existing code and deployed business-label/text pairs)"
  - "business_update_fields (optional; existing code and explicit ordinary-field choices including explicit optional-field clearing)"
  - "business_parent_metadata (optional; explicit parent-update name/description/module/rest_access_secured)"
  - "business_context_values (optional; existing code, deployed context label and conditional text choices)"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "prepared_native_create_package_and_mapping_provenance"
  - "prepared_dff_value_patch_and_mapping_provenance"
  - "prepared_ordinary_parent_or_context_patch_and_mapping_provenance"
depends_on:
  - "core.project-mgmt.project-workspace-initializer"
  - "core.runbook"
  - "shared.validation.prevalidation"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.value-sets"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-base-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-cost-base-types/current/"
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
  - "Local preparation writes an original native create ZIP and mapping evidence under the selected project; it performs no network requests or imports."
  - "Read-only lookup discovery through the selected Apps Common capability."
  - "Approved lookup-code create, update, disable, or end-date actions are delegated to the selected Apps Common capability."
  - "Approved deployed DFF value updates on an existing code are delegated to the same Apps Common capability through the returned child item."
  - "Approved metadata-bound context/conditional text updates use that same returned DFF child and preserve global values."
  - "Explicit approved parent-update prepares Meaning/Description/Module/REST-access changes; Module references use the existing BOSS client, and mutations use Apps Common."
  - "Task exports may submit FSM jobs; approved native-package imports are delegated to Data Loader FSM execution."
required_privileges:
  - "Fusion privileges appropriate to the selected lookup read/write or FSM operation; enforced by the owning capability and Fusion."
---

# Manage Burden Cost Base Types Setup Task Guidance

## Executable Task Boundary

This task maintains customer-defined lookup codes under the fixed existing
standard lookup type `PJF_COST_BASE_TYPE`. It never creates or deletes the lookup type or changes its LookupType identifier.
A separate parent-update operation supports Meaning, Description, Module and REST Access Secured; use [parent reference resolution](ora-resource/ora_reference_lookups.md#parent-module-reference-acquisition) and [parent safeguards](ora-resource/ora_design_enforcement.md#parent-maintenance-and-saved-state-verification).
Predefined-code protection and the narrow `OTHER` Enabled-only Apps Common
maintenance exception are owned by [design rules](ora-resource/ora_design_enforcement.md#design-rules).

Supported operations are review, create, update of meaning/description/display
sequence/effective dates/Tag, disable, end-date, export, and import. Existing
deployed global text DFF values have a separate metadata-bound PATCH workflow
below; they are not represented in this task's native FSM package. `LookupCode`
is immutable after create. Delete is permanently **unsupported** by product scope. Return
`UNSUPPORTED_DELETE_OPERATION` at VALIDATE and end at DELETE_BLOCKED without
lookup, preview or executor. Do not add a usage-resolver enable path or suggest
manual UI deletion as a workaround.

The implementation has non-production evidence for parent lookup discovery,
child create, exact readback, description update, disable, and downstream use
when creating a burden cost-base row. It is evidence of the supported route,
not authorization for a customer mutation or delete.

## Framework workflow handoff

Use the framework's defined workflows and Codex directives. Never import or
call framework Python functions from this task's helpers or orchestration.

Normal task execution uses only the owning backend workflows for preparation,
reference resolution, mutation and saved-state verification. Never open or
drive Fusion UI, request a screen inspection, or start acceptance testing as
part of a business operation. Use exact readback and applicable native exports.
Missing backend evidence blocks the affected operation; it does not authorize
a browser fallback. Acceptance testing is a separately invoked activity.

For implementation work, enter through router.implementation-router. The
router and shared.validation.prevalidation own project initialization,
catalog-resolved planning and the accepted run-or-skip handoff. core.runbook
owns creation, active binding and its sequencing guard. Consume their actual
outputs; this task does not create a parallel readiness assessment, reimplement
their guards or maintain a second project lifecycle. An explicit skip stays
unverified and does not become an assessment Pass.

Before task work, require the selected project/environment, exact task context,
the owning workflow's accepted handoff and an active Run Book for the selected
target. For a new Run Book, let core.runbook deliver its required dashboard
before downstream work. Missing, uncertain, stale or mismatched evidence stops
the handoff at its owner; never set a binding manually or retry an uncertain
creation. Do not recreate an existing Run Book after a task-source revision.

Follow [Framework handoff and source revisions](ora-resource/ora_dependency_readiness.md#framework-handoff-and-source-revisions).
Source and graph evaluation uses the declared framework handoff or the Codex
node directives below. There is no task-owned source parser, readiness CLI or
direct compiler/authentication/Run Book function call. If a required framework
check has no supported workflow or output, report that contract gap instead
of accessing its implementation.

## Execution Route

Load the compiled [rule registry](ora-resource/ora_rule_registry.json) and linked source
rules before acting. A ready task plan authorizes only routing; it does not
replace the active project runbook, current target identity, capability
preflight, immutable preview, or exact-action approval.

Select this exact task code/name and validate the shipped graph against its
current sources before evaluation: require ready task and reachable nodes,
unique IDs, valid start node, supported actions, existing source headings,
resolved prerequisite and transition targets, and one definition for each named
resolver. A stale source, incomplete contract or ambiguous scope blocks; do not
repair or compile the graph at runtime or override readiness. Follow only the
observed node outcome after all its prerequisites pass; stop on an undeclared
outcome. Record sanitized node/evidence references and end only at a declared
terminal. A terminal grants no import approval or verified Fusion success.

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

| Request | Route | Boundary |
|---|---|---|
| Review/create/update/disable/end-date one code | `core.fusion-api.apps-common.lookups` | The selected capability owns OAuth, REST transport, request execution, and verification. This task supplies PJF scope and gates. |
| Export or blank template | `shared.setup-export.task-level-export` | Use task code `PJF_MANAGE_BURDEN_COST_BASE_TYPES`; resolve the export content choice under ora_input_validation.md before handoff. |
| Import a supplied native package | `shared.validation.setup-data-validator`, then `core.data-loader` | FSM only; no loose CSV or task-owned REST import. |
| Prepare a new create batch from business inputs | Task-local preparation below, then the same validators and `core.data-loader` | No candidate ZIP required at intake; current native baseline and exact live reference checks remain mandatory. |
| Set supported deployed DFF values on an existing code | Task-local DFF resolution below, then `core.fusion-api.apps-common.lookups` and its unchanged REST client | Exact deployed metadata, current child and value-set evidence required; no FSM column substitution. |
| Parent metadata update | Apps Common standard lookup parent PATCH; BOSS taxonomy reads only for Module | Explicit parent-update only; prepare_parent_update.py; preserve identity, omitted values and configuration level; Module/security follow the owning lookup, input and design resources. |
| Set context/conditional text values | Metadata-bound preparation then Apps Common | resolve_context.py; complete deployed LOV/subtype/current/value-set evidence; no FSM substitution. |
| Review translations | Documented exact-code translation GETs | Read only; no write route when item metadata advertises GET only. |
| Delete a code | No execution route | Permanently return `UNSUPPORTED_DELETE_OPERATION`. |

For supported code mutations, use Apps Common only after exact parent and code reads,
an immutable request preview, and explicit approval that binds the target,
method, endpoint, and body. Re-read immediately before the write. Submit the
mutation once; never automatically retry POST or PATCH. Verify the exact code
with GET, record sanitized outcome and final state, and stop on any mismatch or
uncertainty. Task lookup nodes delegate read-only requests to the selected core
route; no task node implements transport or performs a write.

For specific-row review or mutation identified only by business Meaning, use
`resolve_pjf_cost_base_type_meaning` before the existing exact-code workflow.
Its complete default-view body projection, per-code translations and subsequent
exact selected-item evidence must resolve one safe identity. Ambiguous or absent matches stop. A create
still requires a customer-supplied code; do not derive one from a name.

For lifecycle readiness use `verify_pjf_capability_preflight` as defined in the
reference rules: verify target/configured authentication, current resource,
operation metadata, input/design checks and the pending approval boundary. The
owning lookup skill defines no separate role probe or passed privilege receipt.
Do not invent one or hold an otherwise eligible update merely because it is
absent. A successful GET or advertised PATCH is not proof of write permission.
Preserve any explicitly configured privilege requirement or known denial; Fusion
authoritatively checks authorization on the single approved operation. A 401/403
stops execution and is not absence, success or permission to use another route.

Run the six resources in validation, dependency, lookup, defaulting, design,
and error/gate order. The registry is an assisted LLM execution contract, not
a standalone business-rule evaluator. APPS_COMMON_READY and FSM_READY mean
ready to build the owning capability's preview, **not approved or executed**.
For FSM, start Core Data Loader's `--interactive-session` with the selected
archive and exact task context. Follow `core/data-loader/references/session-protocol.md`:
submit ordered rule results using `rules`, request `preview`, then obtain the
single Data Loader approval before sending `approve` with that session's
current `previewId`. Keep the same live process and connection throughout.
The session binds the captured bytes, target, task, Run Book and rule results;
it uploads and initiates once. The file-based preview, approval and archive
verification commands are retired and must not be used. Do not require an
approval to build its preview or add another task-level approval. Approval
exists only in that live session; never persist or replay an approval envelope.
Changed inputs require cancellation, fresh validation, preview and approval.

### Apps Common Code Contract

| Operation | Allowed fields | Preconditions |
|---|---|---|
| Create | `LookupCode`, `Meaning`, `Description`, `EnabledFlag`, `StartDateActive`, `EndDateActive`, `DisplaySequence`, `Tag` | Parent is exactly `PJF_COST_BASE_TYPE`, code is absent, input/design gates pass, and preview is approved. Default `EnabledFlag` to `Y` only when absent. |
| Update | Only changed `Meaning`, `Description`, `EnabledFlag`, `StartDateActive`, `EndDateActive`, `DisplaySequence`, `Tag` | Code exists, current state has been read, and the design rule permits the requested field scope. OTHER accepts only an Enabled-only request. Never include `LookupCode`. |
| Disable/end-date | `EnabledFlag=N`, `EndDateActive`, or both | Code exists and the design rule permits the requested field scope; OTHER accepts only EnabledFlag changes, never an end-date or mixed delta. Existing cost-base use does not authorize delete; it may still require business impact review. |
| Parent update | Only changed Meaning, Description, resolved ModuleId and RestAccessSecured | Explicit operation, current parent, deployed PATCH metadata, minimal preview/approval and exact parent readback. |
| Delete | None | Permanently unsupported by scope; no executor. |

The underlying Apps Common standard-lookup route is the existing parent
`/fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE` and
its child lookup-code resources. It is a capability contract, not permission
to bypass its preflight or approval controls.

## Prompt-to-Approval Conversation Contract

Accept business-language requests; do not require requesters to know REST
paths, lookup internals, package member names, or approval hashes. First
resolve the operation, required business values, and current state. For a
write, present a preview and ask for explicit approval only at the final execution
gate. Accept an unambiguous contextual affirmative; the literal word `approve`
is not mandatory. Approval applies only to the exact current target, method,
body/package fingerprint, and verification plan; a later change requires a
new preview and approval.

| User intent | Expected interaction | Approval behavior |
|---|---|---|
| “Create burden cost base type LABOR BASE” | Ask only for missing code/meaning or material effective-date details; resolve the exact code as absent and show an Apps Common POST preview | Ask for approval before POST |
| “Show the burden cost base type LABOR BASE” | Resolve and return the exact current code state | Read-only; do not ask for approval |
| “Change LABOR BASE description” | Read current state; show a minimal PATCH body containing only Description | Ask for approval before PATCH |
| “Disable LABOR BASE” or “End-date it” | Read current state; show the one-field/two-field delta and business-effective-date impact | Ask for approval before PATCH |
| “Create LABOR BASE” when it already exists | Return the current row and explain that Create is not Update | Do not show a POST approval or upsert route |
| “Delete LABOR BASE” | Explain that delete is outside FSCR skill scope | Do not show approval or DELETE route |
| “Export this task” | Resolve the content choice under the input resource, then delegate to the existing task-level export workflow; no input ZIP is required | Follow the selected export workflow's execution gate |
| “Import this task” | Validate native FSM package identity and preview the selected immutable artifact | Use the owning Data Loader approval gate |

### FSM Package Contract

Before preview and again immediately before the owning session's approval,
obtain a new full setup-data export through `shared.setup-export.task-level-export`.
Compare it with the preparation baseline using the task-owned offline CLI:

```bash
python3 pillars/erp/project-financial-management/burdening/manage-burden-cost-base-types/scripts/verify_fsm_snapshot.py \
  --prepared-baseline <original-preparation-baseline.zip> \
  --current-baseline <fresh-owning-workflow-export.zip> --output <new-project-receipt.json>
```

Require `snapshot_matches` for every parent and child cell, including rows not
named in the business request. Requested-row GETs alone cannot satisfy this gate.
If any row is added, removed or changed, cancel the pending session before upload;
reacquire the independent baseline and reconstruct a new original candidate from
the complete business requests. Never repair captured bytes or silently restore
stale retained values. Persist both export identities, target/task context,
timestamps and hashes with each comparison. The owning Codex DESIGN and execution
directives enforce this gate; the CLI has no network or framework implementation
dependency and cannot establish target freshness or approval by itself.
Serialize coordinator writes from the final snapshot through submission. The
comparison is not an atomic Fusion lock: known concurrent external writers must
be quiesced or the import held. Never claim concurrency protection beyond this
observed window.

FSM is supported for create and update package import only. A valid immutable
archive has `ASM_SETUP_CSV_METADATA.xml`, `FND_APP_STANDARD_LOOKUP.csv`, and
`ORA_FND_APP_STANDARD_LOOKUP_CODE.csv` at its ZIP root, identifies task
`PJF_MANAGE_BURDEN_COST_BASE_TYPES`, preserves the parent row, and contains
the requested child deltas plus unchanged baseline rows. Protected seeded rows
may be retained unchanged; they must not be targeted by a delta. Compare every
row with a current native baseline and disclose the complete change set before
approval. Use the package resolver in ora_reference_lookups.md for the metadata,
header, duplicate, audit-column, and date checks. Do not construct or import loose CSV files;
do not use FSM to bypass a blocked delete.

## Business-to-native create preparation

For an FSM create request with business data, select `prepare_create` mode of
this task's existing graph. This is local preparation for the same import route,
not a new REST executor. At VALIDATE accept business records without a candidate
ZIP. At DEPENDENCIES require the active project/task binding and a fresh native
setup-data baseline obtained through `shared.setup-export.task-level-export`
for this exact task and target. A manual counterpart's comparison export is
never input authority. Retain export process identity, target, release, read
time and SHA-256; a template alone is not a current baseline.

At LOOKUP_TYPE/LOOKUP_CODE use the declared Apps Common read-only resolvers to
verify the fixed parent and confirm each requested code is absent. Do not
invent a code from a meaning; ask for the customer's business code when absent.
No selectable reference ID is required for these create fields. At DEFAULTS
apply the create defaults below, recording omission separately from explicit
blank/null. At DESIGN invoke [prepare_fsm.py](scripts/prepare_fsm.py), inspect
the complete resulting package using `inspect_pjf_cost_base_type_package`, and
reconcile current lookup evidence with the baseline. Any existing create code,
drift, ambiguous identity, unsupported field or failed check blocks the whole
batch; never silently change create into update.

The original package may include explicit existing-code description updates via
`--business-updates`, a JSON array such as
`[{"code":"EXISTING","fields":{"description":"Revised"}}]`. Only a
nonblank description of at most 240 characters is supported. Block clears,
other fields, protected or missing codes, duplicate targets and create/update
overlap. Each update requires an exact current GET and baseline comparison
before construction and again at the owning route's drift gate. Construct one
original ZIP from baseline and complete business inputs; never edit a prepared ZIP.

The helper accepts a JSON array with `code` and `name` required. Optional keys
are `description`, `enabled` (yes/no or boolean), `display_sequence` (JSON number or
blank; exact business decimals derive an integer), `start_date` and `end_date` (ISO dates or blank), and `tag` (text or
blank, at most 150 characters). It maps these to
LookupCode, Meaning, Description, EnabledFlag, DisplaySequence, StartDateActive
and EndDateActive respectively, and Tag. It fixes the parent from task scope, defaults
omitted enabled to Y, leaves omitted optional text/dates/sequence blank, and
serializes dates as YYYY/MM/DD. Explicit null is rejected; an explicit blank
enabled value is not omission. Zero sequence and equal start/end dates are
valid under the existing task policy. Audit fields are blank on new rows;
omitted Tag defaults to blank, and explicit Tag text is retained exactly.
All baseline child cells are preserved except explicitly requested supported
description updates; metadata and parent CSV bytes remain unchanged. Unknown
native child columns block preparation.

```bash
python3 pillars/erp/project-financial-management/burdening/manage-burden-cost-base-types/scripts/prepare_fsm.py \
  --baseline project/<project-id>/exports/<fresh-native-baseline>.zip \
  --business-input project/<project-id>/artifacts/<business-records>.json \
  --environment <selected-environment> --dry-run
```

After the dry run succeeds, use the same inputs without `--dry-run` and with
`--output-dir project/<project-id>/artifacts/<new-run-id>-base-type-create`.
The new directory contains `candidate.zip` and `mapping.json`; existing output
directories are rejected. These are original task input artifacts prepared
before Data Loader starts, never copies of a session's captured material.
Record source business inputs and updates, presence, field/default authority,
native values, baseline/candidate hashes and unchanged/modified row counts. Link
the separately obtained parent/code lookup evidence, matched identities/absence
and freshness context.
The helper reports `prepared_local_only`: it does not perform those live
lookups or establish readiness, approval, import success or parity.

Re-enter normal import validation with the prepared immutable candidate and
complete evidence, then the existing interactive Data Loader preview/approval.
Never edit a supplied ZIP or a previewed/captured archive to add defaults.
Changes require a new original candidate and full revalidation. Other updates,
disable and end-date retain their existing explicit delta, current-state and
supplied-package contracts.

After a terminal import, export independently through the same task route and
compare every requested field and all preserved baseline rows. Treat blank
versus N separately. Package generation, local tests and initiation receipts
cannot establish verified saved state. Acceptance parity is reported only by
the separately invoked acceptance activity.

## Deployed lookup DFF value workflow

Use the metadata-first approach of Manage Expenditure Categories, adapted to
the lookup resource. Do not copy that task's flexfield code, Foundation export,
AttributeCategory or Attribute1–15 CSV layout. This task's native export has no
DFF value columns. An FSM request containing DFF values is blocked as
`unsupported_native_dff`; never discard the values or claim a single-package
round trip. A new code must first be created and verified through its chosen
route before a separately previewed DFF value update can be proposed.

For an existing nonprotected code, accept `dff` as business-label/value pairs.
In the normal graph, VALIDATE checks shape; DEPENDENCIES records conditional
DFF readiness and applicability. LOOKUP_TYPE and LOOKUP_CODE establish the exact
parent/code and mutation eligibility before DFF acquisition. Then invoke
`resolve_pjf_lookup_dff_values` once for the requested values; DESIGN reconciles
that evidence and routes only the DFF PATCH to APPS_COMMON_READY. A request mixing ordinary field changes and
DFF values must disclose two separately approved, non-atomic operations; never
submit one while representing the whole request as atomic or fully completed.

The resolver uses fresh deployed `standardLookups/describe`, the exact code's
`lookupsDFF` collection, and the exact referenced `valueSets` definition through
the existing core capabilities. [resolve_dff.py](scripts/resolve_dff.py) checks
captured response hashes, target, aware timestamps, business-label matching,
native property/storage mapping, returned child identity, writable global text
metadata and complete value-set constraints. It emits a minimal PATCH and
mapping evidence, not an execution or authorization result. No DFF fields means
no DFF discovery. Omitted values and context remain unchanged; no defaults or
automatic truncation. Explicit clear, context change, contextual/nontext
segments, non-FORMAT sets, configured rules outside the released profile,
missing child, deployment or DFF configuration changes remain blocked in this
  global-only resolver. Context selection has the separate metadata-bound
  workflow below.

Persist the request and captured evidence contract described in
ora_reference_lookups.md, then run the local check before preview:

```bash
python3 pillars/erp/project-financial-management/burdening/manage-burden-cost-base-types/scripts/resolve_dff.py \
  --input project/<project-id>/artifacts/<run-id>-lookup-dff-input.json
```

Re-read exact code and DFF state immediately before approval/write; drift
invalidates the proposed action. Preview the exact returned item path and
minimal payload with the selected target and evidence hashes. Delegate the
approved PATCH once to the existing Apps Common REST client. Verify its own
child GET, including omitted values and context. This task's FSM export cannot
prove DFF saved state; do not replace the exact DFF readback with that export.
Report verified backend state separately from any acceptance result.

## Maintenance workflows

For ordinary default-view name changes and name-only lookup, use the stock
Apps Common read workflow in
[reference acquisition](ora-resource/ora_reference_lookups.md). Acquire the
complete code collection and separate complete translations collections for
every code. The task derives a unique body projection by matching each row's
Meaning AND Description to its returned translation Language values, preserving
null versus blank. Fresh selected translations and the exact current item must
agree. Repeat the complete acquisition before writing and hold any drift.
This restores the existing default-view code workflow without a response-header
extension. The result is `projection_language`, not HTTP Content-Language.
Missing, incomplete or ambiguous body evidence blocks; no locale is guessed.
Explicit named-language mutation, translation PATCH and all-language rename
remain unsupported. Do not modify core/shared, add client options, call internal
functions, duplicate HTTP transport or infer language from Accept-Language.
Other operations retain their existing operation-applicable workflows.

For numeric conversion, follow the released
[business numeric profile](ora-resource/ora_input_validation.md#business-numeric-profile).
Preparation retains exact business tokens and resolves fresh backend metadata.
It does not depend on a project's historical test artifacts or create them.

For ordinary changes, explicit optional-field clears, exact numeric input,
parent metadata and context values, load the owning resources:
[input contracts](ora-resource/ora_input_validation.md),
[reference acquisition](ora-resource/ora_reference_lookups.md),
[defaults](ora-resource/ora_defaulting_rules.md),
[design and saved-state safeguards](ora-resource/ora_design_enforcement.md),
and [failure handling](ora-resource/ora_error_handling.md).
Only the applicable sections are needed. Offline helpers prepare task-specific
business deltas; they perform no transport, authentication, submission, approval
or retry. The existing core capabilities own execution.

For fractional business sequence, read the
[business numeric profile](ora-resource/ora_input_validation.md#business-numeric-profile)
and its current-metadata resolver before original construction. Provide fresh
request/describe context with prepare_fsm.py --sequence-evidence. Both preparation
helpers retain the metadata authority, original numeric lexeme and exact
decimal-toward-zero derivation. Missing or incompatible current metadata blocks
preparation. Native sequence remains integer; supplied/captured archives are immutable.

## PJF Input Rules

- [Field validation](ora-resource/ora_input_validation.md#field-validation)
  owns new-code format, text limits, business/native enabled values, dates,
  Tag and allowed changes. Existing code identity remains distinct from
  new-code validation.
- [Business numeric profile](ora-resource/ora_input_validation.md#business-numeric-profile)
  owns exact decimal conversion; [numeric resolution](ora-resource/ora_reference_lookups.md#business-numeric-resolution)
  owns its current metadata authority.
- [Maintenance field presence](ora-resource/ora_input_validation.md#maintenance-field-presence)
  owns omission, explicit clears and zero. [Defaulting](ora-resource/ora_defaulting_rules.md#standard-defaults)
  owns create-only defaults; updates preserve omitted values.
- [Reference acquisition](ora-resource/ora_reference_lookups.md#default-view-body-projection-for-changed-meaning)
  owns default-view name resolution and collision checks. [Design enforcement](ora-resource/ora_design_enforcement.md#design-rules)
  owns protected records and saved-state preservation.
- [Export content selection](ora-resource/ora_input_validation.md#export-content-selection)
  owns template versus current-data intent before the existing shared export route.
- Target must be an explicitly selected non-production or approved environment;
  never persist credentials, bearer tokens, authorization headers, client
  secrets, or token-cache content in task artifacts or diagnostics.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Burden Cost Base Types` under `Burdening`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_BURDEN_COST_BASE_TYPES`
- task_name: `Manage Burden Cost Base Types`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Burden Cost Base Types` under `Burdening`.

## Setup Task Metadata

- Task name: `Manage Burden Cost Base Types`
- Task code: `PJF_MANAGE_BURDEN_COST_BASE_TYPES`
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
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Burdening`
- Setup task name: `Manage Burden Cost Base Types`
- Setup task code: `PJF_MANAGE_BURDEN_COST_BASE_TYPES`




## Inputs

Use the manifest's `inputs` as the complete contract. The operation-specific
required groups are defined in ora-resource/ora_input_validation.md; omitted
optional DFF, context or parent choices do not trigger their discovery.

## Outputs

Use the manifest's `outputs` as the complete contract, including prepared native
packages or minimal ordinary, parent and context deltas with their provenance.
Preparation and readiness outputs do not establish an executed or verified
Fusion change.

## Implementation Notes

Use the parent functional-area skill `erp.project-financial-management.burdening` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Reviewers: responsible PJF Pillar Lead/SME, FSCR A-Team/core reviewer, and QA.
Failure, approval, redaction, and recovery rules are in ora_error_handling.md.
Use the selected core executor's polling limits. On timeout report task, target,
process/request identifier, elapsed wait, last status, and a read-only next-check
route. A submission or completed plan is not verified success; retain partial
failures and process logs. Never automatically replay an import or uncertain
mutation, and never compensate without a separately approved action.
