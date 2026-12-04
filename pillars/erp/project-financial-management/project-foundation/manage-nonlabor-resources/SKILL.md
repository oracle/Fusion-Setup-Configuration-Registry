---
skill_id: "erp.project-financial-management.project-foundation.manage-nonlabor-resources"
name: "Manage Nonlabor Resources Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Nonlabor Resources under the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_NONLABOR_RESOURCES"
task_name: "Manage Nonlabor Resources"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.5.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "business_date_context_when_resource_start_is_omitted"
  - "business_date_context_when_assignment_start_is_omitted"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "core.data-loader"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-nonlabor-resources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-nonlabor-resources/current/"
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
  - "Writes task-owned project plans, validation checkpoints, artifact registrations, state updates, skill-run records and token-usage records through the declared core project services."
required_privileges: []
---

# Manage Nonlabor Resources Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Nonlabor Resources` under `Project Foundation`.

## Supported behavior and execution route

Use this task to create or update reusable nonlabor resources and their
organization assignments. The supported execution route is a fresh target-native
FSM CSV package through `core.data-loader`; direct REST
mutation, FBDI, HDL, and standalone ESS routes are not supported by this task.

The source acceptance observations below used release 11.13.27.01.0. They are
historical evidence, not fresh 26.10 verification or a requirement to reuse
27.01 metadata. For a 26.10 target, acquire the exact task's current template and
populated baseline through the declared export workflow, validate their schema
and target binding, and preserve that target's ASM metadata unchanged. A missing
or incompatible target contract blocks preparation; never relabel source
metadata or infer compatibility from a completed local test.

For live preparation, follow the execution discipline and existing-record
preparation below. After import, follow [Saved-state verification](#saved-state-verification)
and its evidence limits.
Delete cases are excluded. Missing target configuration, unverified evidence or
a local preparation guard alone does not prove an FSM defect. Report native
capability limitations with the actual contract, import and saved-state evidence;
do not claim that a skill-only change fixed Fusion. Existing guards remain in force.

The package uses business alternate keys, not surrogate IDs: `NlrName` for a
resource and `NlrName` plus organization `Name` for an assignment. The loader
resolves `ExpenditureTypeName` and organization names internally. Callers
must supply exact names; do not accept or emit IDs as business inputs.

Supported import operations are native create-or-update by alternate key.
Resource rename/replacement is intentionally excluded from this skill's agreed
support scope. Reject that intent before ZIP generation and explain the scope
policy; do not present rename as a pending implementation requirement. This
does not establish that native FSM cannot rename. Do not emit a new key as an
update or infer a product bug from this guard.
Delete remains excluded. Accept partial updates for mapped editable
fields, including description, equipment classification, resource dates,
assignment dates and configured writable DFF values; do not impose a blanket
non-key update prohibition. Fusion still enforces field-specific
business restrictions. Before every live create, update, ensure or unqualified
upsert, acquire the current native setup-data baseline through the workflow
below and resolve the exact resource identity. Only a complete same-target
baseline with no match establishes a genuinely new resource eligible for create
defaults. An existing match uses a baseline merge, and explicit create-another
intent is rejected. A missing or ambiguous baseline blocks the affected live
candidate; never default a potential existing row or ask for unchanged fields.
The native package has no delete-operation field. Deletion remains unsupported.
Distinguish an omitted update field (preserve the baseline) from an explicit
request to clear an optional field (prepare an empty native cell and verify that
the saved field actually cleared). Never invent a null sentinel. Required fields
cannot be cleared. A successful job that retains the prior value fails the clear
request; report the field-specific native limitation without another write route.

An organization assignment uses NlrName plus Name as its native key. Adding a
new organization is supported while retaining existing assignments. Replacing an
existing assignment's organization cannot be represented as an in-place key
update by these CSV columns; do not silently turn replacement into an addition
or delete the old assignment. Report that native-format limitation separately
from the accepted non-key updates.

Expenditure Type is a create-time reference on the verified native target.
Retain ExpenditureTypeName on an existing resource: a requested different value
is a native capability gap and blocks that affected update before ZIP generation.
The native 11.13.27.01.0 test returned success but retained the old expenditure
type. Do not silently discard the request, apply only its other changes, use a
technical-ID column, or delete and
recreate the resource. Explain this additional target limitation separately from
the user policy that Nonlabor Resource itself is immutable. Other supported
non-key updates remain available.

Verified optional clearing on this native route uses empty cells for Description
and resource/assignment EndDateActive, with verified inherited description rows
cleared consistently. No #NULL or other importer-specific marker is required.
This does not prove every configured optional DFF can be cleared; acquire its
actual required/value constraints and verify the requested saved result.

Descriptive flexfields are optional. On create, leave unrequested DFF columns
empty. For requested DFFs, independently acquire current Foundation DFF metadata,
and complete applicable value-set constraints through the read-only
handoff in ora-resource/ora_reference_lookups.md, or validate supplied verified
target configuration under ora-resource/ora_input_validation.md.
Prefer segment names as business inputs; direct Attribute columns are accepted
only with that same complete mapping. Distinguish supplied configuration from
independently acquired target metadata. On update, carry forward unchanged native DFF values from the
baseline without reinterpreting their segment mapping. Requested DFF changes
still require the resolved scoped mapping and constraints. Do not assume blank or omitted input
preserves existing values; prepare an explicit baseline merge instead.

For independently acquired DFF metadata, run `scripts/resolve_dff.py --dry-run`
using the row-scoped contract in
`ora-resource/ora_reference_lookups.md#offline-dff-resolver`. Run it separately
for the resource and each requested organization assignment. Merge returned
cells only into the exact returned native member and row key. Any blocked result
holds the whole affected resource candidate before ZIP/approval; never import
the non-DFF remainder of an unresolved request. This helper performs no export,
network call, ZIP writing, import or deployment. Its preparation result is not
saved-state evidence. The existing supplied verified configuration
path remains available with explicit provenance; do not manufacture an export
receipt to pass it through the acquired-metadata reader.

Existing DFF contexts may change or be explicitly cleared through the bounded
offline resolver contract. It validates the selector and old/new column ownership
and requires explicit final intents for every affected contextual field; it never
carries an old value into a new context implicitly. See the transition inputs and
limits in `ora-resource/ora_reference_lookups.md#offline-dff-resolver`. Saved native
export readback is still required; helper preparation alone does not establish
that Fusion accepted the requested change.

Source: retained FSCR Design Review notes for Manage Nonlabor Resources, reviewed 2026-09-27.

## Independent preparation contract

Skill execution uses no Fusion UI navigation, browser controls or acceptance-test
observations. Acquire references only through the declared non-UI owning
workflows or validate complete supplied verified configuration. Never copy
resolved values from comparison records.

Native FSM owns final business-name resolution and target validation. Preserve
exact business names in the ZIP. The optional expenditure reference handoff can
establish identity and Usage linkage and obtain native CostRateFlag evidence;
it does not prove organization eligibility or all importer checks. Follow
ora-resource/ora_reference_lookups.md and disclose checks still unevaluated.

For a genuinely new resource or assignment, resolve an omitted business start through
[scripts/resolve_from_date.py](scripts/resolve_from_date.py) and the canonical
[Business Start Date resolution](ora-resource/ora_defaulting_rules.md#business-start-date-resolution).
Use the established workflow business IANA timezone and one captured aware instant
per batch, as in Expenditure Categories; serialize the resolved date explicitly.
A supplied valid date wins. This local helper performs no Fusion acquisition or
framework calls. Equipment
Resource may be explicit or resolved by resolve_nlr_equipment_default from
verified same-target owning-task export evidence. The expenditure REST LOV does
not establish that flag. If its native authority is unavailable, request Yes/No;
do not infer classification from a type label or always default to No.

Resolve each new assignment independently of the parent start, including additions
to an existing resource. Existing-key omissions preserve baseline dates and
classification. Validate resolved intervals without adjusting them.

Requested DFF values require current scoped mappings and complete constraints
through the declared handoff or complete supplied target configuration. A separate
deployment receipt is optional for preparation; known deployment failures or
in-progress configuration changes still hold the affected request. Missing
metadata/constraint authority remains a blocker. This task does not deploy
metadata. Preparation never establishes saved DFF acceptance.

## Required FSM package shape

Build a UTF-8 ZIP with exactly these members:

1. `ASM_SETUP_CSV_METADATA.xml`
2. `PJF_NON_LABOR_RESOURCE.csv`
3. `PJF_NON_LABOR_RESOURCE_TRANSLATION.csv`
4. `PJF_NON_LABOR_RESOURCE_ORG.csv`

The metadata imports resource data before organization data and uses batch size
500. Preserve the native headers exactly. Required native resource values are name,
expenditure-type business name, equipment classification, and start date. Fusion
validates reference eligibility and applicable rate rules during native import;
do not infer eligibility from the expenditure-type label. Business
intake may omit classification when its declared native reference evidence is
available; omitted new resource/assignment starts use the declared business-date
resolvers. An organization assignment is recommended; its resolved start is
required in the native row. Dates serialize as `YYYY-MM-DD`.

Native headers, in order:

```text
PJF_NON_LABOR_RESOURCE.csv
NlrName,Attribute1,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,AttributeCategory,Description,EndDateActive,EquipmentResourceFlag,StartDateActive,ExpenditureTypeName

PJF_NON_LABOR_RESOURCE_TRANSLATION.csv
PJF_NON_LABOR_RESOURCE.NlrName,Description,Language,NlrName,SourceLang

PJF_NON_LABOR_RESOURCE_ORG.csv
Name,NlrName,Attribute1,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,AttributeCategory,EndDateActive,StartDateActive,EffectiveStartDate,EffectiveEndDate,SysEffectiveDate
```

## Offline FSM draft route

Use this route only when the user explicitly asks for an offline draft,
example, or template. It creates native-shaped CSV members (and, when the
native metadata is supplied, a ZIP) from the values supplied by the user.

- It accepts supplied business names verbatim and performs no REST, target
  read, reference, existing-state, organization-eligibility, or DFF lookup.
- Require an explicit `Equipment Resource` Yes/No value; do not derive it from
  the expenditure type in this route.
- Keep all DFF columns blank. Named customer DFFs are outside the offline
  route.
- Validate only local shape: supported operation, required supplied fields,
  date syntax/order, and exact native member/header order.
- Resolve omitted resource/assignment starts with the same local business-date
  helper and established timezone; without that context, hold the affected draft.
  Do not derive a child start from its parent or an implicit host timezone. A live conversion
  independently reacquires the complete baseline and applicable evidence.
- Label every result `OFFLINE DRAFT — NOT VALIDATED FOR IMPORT`.
- Never call `core.data-loader`, request approval, upload a package, or claim
  that the supplied names exist or are eligible in Fusion.

An offline draft becomes a live candidate after native template inspection,
local package validation, immutable preview, and Data Loader approval. It uses
the declared non-UI preparation handoffs only where applicable. Do not fabricate
native XML metadata.

## Execution discipline

Invoke framework capabilities only through their documented workflows or Codex
directives. The named preparation resolvers in ora_reference_lookups.md are
assisted instruction contracts, not framework Python functions. Do not import
framework implementation modules, call their internal functions, or bypass a
missing supported workflow with a custom wrapper. The task-owned DFF dry-run CLI
and local business-date helper are this task's script interfaces; neither replaces
framework acquisition, validation, approval or execution workflows.

1. Read input validation, defaulting, dependency readiness, design enforcement,
   and error handling in `ora-resource`. Mark the candidate ready only after
   the applicable preparation evidence and local checks below are complete.
2. Select a project, target environment, and active Run Book before any
   target read or Data Loader operation.
3. Use the baseline preparation workflow below for every live candidate before
   acquiring defaults or evaluating the candidate. Acquire complete current
   setup data through `shared.setup-export.task-level-export --data` and resolve
   new versus existing keys. Obtain the native template/spec through the same
   service, or inspect a supplied native artifact. Preserve native XML and
   headers; do not reconstruct XML from the design-page summary. Template
   acquisition is not reference validation, and a template cannot establish
   saved identity or preservation values.
4. After identity resolution, acquire only the applicable preparation evidence.
   When DFF values are requested, acquire the existing Foundation DFF definition
   and constraints through the read-only service handoff in reference lookups;
   do not ask for native column answers that the supported metadata supplies.
   Resolve omitted new resource/assignment starts together through the declared
   batch CLI before captured-candidate evaluation. Bind returned dates to exact
   scope/keys and record supplied/defaulted/preserved provenance. Resolve an
   omitted new-resource Equipment choice through the declared owning expenditure
   workflows and resolve_nlr_equipment_default, or request Yes/No. Keep the business
   input, exact reference, source workflow, target, scope, capture time, hashes,
   derived flag and ZIP mapping together. Existing updates retain baseline
   required fields and prior assignments; do not request unchanged parent dates.
   Acquire only applicable receipts before local rule evaluation; the graph's
   NLR.CHECK_EVIDENCE node checks those captured results without external calls.
   Apply create defaults only to keys established absent; merge the complete
   baseline for existing keys. An unqualified upsert is not a create default.
   For parent/assignment date changes, apply the date-transition planner in
   ora_design_enforcement.md against current as well as desired intervals.
   A consistent final package can still fail because native FSM imports the
   parent before children. Prepare ordered immutable stage packages when needed;
   never reorder the target metadata or repeat the same key inside one package.
   A partial business update is valid intake; the merged native row must contain
   all required fields. Apply local task rules and prepare an immutable FSM ZIP. Show supplied names,
   supplied dates and supplied or reference-derived equipment flag, target, and native create-or-update semantics.
   State that Fusion validates reference existence/eligibility during import.
5. Complete the task-owned durable handoff below for the preparation result
   before passing it to `core.data-loader`. Hand off for preflight, exact-artifact approval, upload
   and initiation. Its approval workflow is authoritative; do not add a second
   approval or custom task polling. When status/results are requested, use its
   status workflow and ProcessLog. Initiation alone is not verified creation.
   Reconcile partial/unknown results before a separately approved correction;
   never replay successful rows automatically.

For a staged date update, disclose every intermediate and final value before
approval. Submit one stage through Data Loader, wait for its terminal result
through the requested status workflow, and independently export and verify its
saved state before preparing/submitting the next stage. Preserve fresh baseline
and source hashes at each boundary. Stop on a failed, partial, unknown or
unexpected intermediate state. A new approved correction uses reconciled current
state and excludes previously successful unrelated resources; it is not a retry
of the original package. Do not silently widen validity dates as a workaround.

Never use a direct REST write as a fallback. Never delete a resource or infer
DFF mappings, name matches, organization eligibility, or dependency absence.

## Existing-record and preservation preparation

This task authorizes the preparation host to acquire current setup data through
shared.setup-export.task-level-export with --data for the selected task, project
and environment for every live candidate's identity resolution. This is a
saved-state baseline, separate from optional expenditure reference evidence.
Template-only exports cannot establish current values. Store the
original export under the selected project's exports directory and bind its
process reference, scope, time and SHA-256 to preparation evidence. Use the
supported unfiltered task export when no verified NLR export criterion exists;
select only the requested resource records locally using find_nlr_baseline in
ora_reference_lookups.md. Acquire this baseline independently; comparison evidence
or another record's resolved answers are not preparation inputs.

For an existing key, copy the complete native resource row, its translations and
all its organization rows into a task-scoped candidate; exclude unrelated
resources. Overlay only explicitly requested non-key changes. Preserve original
native columns, opaque DFF/context values and child associations. Convert exported
date values to the documented import format without changing their calendar date.
For a base description change, independently establish the intended source-language
identity from the native Language/SourceLang provenance and operation context;
never assume a fixed language or infer inheritance from equal text alone. Change
the requested source description and only verified inherited rows whose SourceLang
identifies that source. Equal prior text is a consistency check, not inheritance
authority. Preserve independently localized descriptions even when they equal the
old base text. Missing, conflicting or ambiguous source/inheritance evidence blocks
the affected description change before package approval; obtain clarification or
authoritative evidence without guessing. Retain all Language/SourceLang keys and
compare descriptions against a fresh native export. This merge procedure does not
claim that importer omissions are safe.

Oracle's [SourceLang field definition](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25c/oessc/ideatranslation-d27977e240270.html)
explains the language in which translated text originates. This is field-meaning
support, not NLR-specific import proof. Each request still needs its independently
acquired NLR baseline and post-import verification. Where baseline and context
establish one source identity, classify the matching source row and rows explicitly
referencing that source separately from independently localized rows. Several
independent source identities require clarification of the intended language;
description equality must never choose one.

An existing assignment is updated by its unchanged composite key; a new named
organization adds an assignment while retaining all existing assignments. Apply
create defaults only to genuinely new rows. An ensure/no-op request may yield an
unchanged scoped native package with a documented zero business delta; verify
the actual import and final state rather than claiming no-op from preparation.

Reject an explicit create-another request if the exact key already exists;
explain the duplicate identity and do not silently convert it to an update.
Reject repeated keys within one request separately. Resource-name changes and
deletion are intentionally excluded from skill support.
Assignment-key replacement remains a native-format
limitation, not a general ban on reference/non-key changes. Explicit optional
clearing is update intent distinct from omission and needs saved-state
verification. A missing,
incomplete or ambiguous baseline, unsupported field representation or uncertain
earlier write blocks only the affected request. A complete baseline merge is
not blocked merely because generic blank/omission semantics are unverified.

Retain the existing identity guard for the intentional rename exclusion.
Support editable mapped updates subject to the verified native
expenditure and assignment-key restrictions above, and exclude delete. Validate
through native FSM and saved state. This task-level workflow changes no Core
service or approval mechanism.
The same request authorizes inspecting existing DFF definitions; the task's
read-only metadata handoff reuses Core/shared services without modifying them
or creating/deploying flexfields. Require current configuration and constraint
evidence under that handoff. Apply its optional deployment-state policy without
requiring a separate receipt merely to prepare values. Do not infer deployment
from an export or a response with no job; verify saved values after native import.

## Saved-state verification

ZIP generation, an initiation receipt or a successful import status does not
establish the requested business result. Use the Core Data Loader result workflow
for terminal results, row/object diagnostics and ProcessLog. Independently export
the saved records through shared.setup-export.task-level-export and compare all
requested and preserved fields, translation identities, assignments and child
keys against the independently prepared candidate and current baseline.

Keep exact native equality separate from business equivalence, including blank
versus N and date representation changes. A requested value retained at its old
value is an unsuccessful change even when the job reports success. Preserve
known committed results, stop automatic replay, and reconcile current state
before a separately approved correction through Core Data Loader. A documented
staged date update can satisfy the business outcome; do not imply atomicity
across stages or claim a separately requested single-submission outcome.

### Technical-date evidence limits

The native assignment columns EffectiveStartDate, EffectiveEndDate and
SysEffectiveDate are distinct from business assignment dates. Their names and
transport types do not establish whether values are persisted, export-derived
or query-context dates. Preserve them from the independently acquired current
baseline on updates; leave new technical cells blank for native derivation.
Never replace them with the host date or another task's business-date default.

A cross-day comparison requires raw exports of the same unchanged records,
exact keys, headers, row multiplicities and all cells. Retain any technical-date
difference without normalizing it away. Meaning across days remains unverified
until authoritative field semantics, the applicable date/timezone context and
controlled evidence establish the interpretation. Same-day equality cannot
close that question or prove either data corruption or harmless query context.
These limits do not change the preparation contract or authorize another writer.

### Saved-state outcomes

A prepared cell that differs from the requested value is a preparation defect.
A correct cell that imports but retains its old saved value is an unsuccessful
change; retain the native result and independent export before diagnosing an
import capability limitation. A rejection before submission establishes no FSM
result. Missing configuration/evidence remains a prerequisite blocker.

Retain the request, target/release/time, independent baseline, reference and
default provenance, candidate hashes, typed submission identifiers, terminal
diagnostics and verification exports in the project workspace. Report verified
results separately from blocked or unexecuted checks. No result is successful
merely because a ZIP exists, a job started or a local rule returned ready.
Resource rename and deletion remain excluded.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_NONLABOR_RESOURCES`
- task_name: `Manage Nonlabor Resources`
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

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Nonlabor Resources` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Nonlabor Resources`
- Task code: `PJF_MANAGE_NONLABOR_RESOURCES`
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
3. Import setup task data with `core.data-loader`; native FSM owns reference
   resolution and business validation. Preparation evidence uses only the
   declared owning workflows before local validation.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Nonlabor Resources`
- Setup task code: `PJF_MANAGE_NONLABOR_RESOURCES`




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

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task-owned durable handoff

Apply this handoff when this task produces or revisits a setup plan, routing
decision or validation checkpoint, including an offline draft or a blocked
preparation result. Save the preparation outcome before downstream execution;
record later execution and saved-state evidence only when actually obtained.

Invoke each named project service below as its documented skill workflow or
Codex directive, using its declared inputs and outputs. These names are not
Python callables. Do not import framework modules, call internal Python functions
or build a wrapper to perform this handoff. An unavailable workflow is a blocker;
follow Persistence failure and recovery rather than substituting an internal API.

1. Resolve one selected `project_id` from `project_context` and the active
   workflow; reuse prior task artifacts. Follow repository project initialization
   when none exists. Conflicting project identity is `input_validation`; stop
   rather than selecting another project. Resolve destinations under the selected
   project and reject traversal, escaping symlinks and unconfirmed overwrites.
2. Save `setup_task_plan` and `setup_data_routing` as task-owned configuration
   blueprint content, and `validation_checkpoints` as validation-result content,
   at the manifest's task artifact location. Retain task identity, requested
   resource/assignment scope, actual preparation outcome, unresolved checks and
   references to independently acquired evidence. Offline drafts remain
   `OFFLINE DRAFT — NOT VALIDATED FOR IMPORT`; a local ready result does not prove
   submission or saved-state success. Reference export-service-owned files in
   the project's exports directory without copying or overwriting them.
3. Use `core.project-mgmt.artifact-version-manager` for existing versus candidate
   outputs: create a new version for major changes, require confirmation before
   replacing an existing artifact for a minor change, and reuse unchanged outputs
   on a no-change revisit. Use `core.project-mgmt.artifact-registry-manager` to
   register new or changed outputs under `schemas/project-artifact.schema.json`,
   retaining producing skill, location, version, timestamps and actual review
   status. Saving an output does not approve it. Apply checksum metadata only
   where the artifact's owning workflow permits it.
4. Use `core.project-mgmt.project-state-manager` to link the saved artifacts and
   causing run through existing schema-supported state fields within this task's
   declared categories. A saved `setup_task_sequence` is a planning proposal for
   the active workflow to adopt under its gates; this task cannot change the
   active Run Book, current step, execution route or approval state. Preserve
   unrelated project and parent-owned outputs; do not invent state fields.
5. Record `skill_run_record` under `project/{project_id}/state/runs/` using
   `schemas/skill-run.schema.json`: task skill ID, timestamps, input/output and
   artifact references and actual run status. Record a successful no-change
   revisit too. A completed preparation run can report a blocked candidate;
   retain that distinction in its checkpoint and `notes` rather than claiming
   live completion. Append `token_usage_record` at the manifest's shared log
   through the project-state service's token-usage guidance and include the same
   estimate and log reference in the run's supported `token_usage` fields.
   Return saved output, run and outstanding-check references to the caller.

This handoff persists task-owned planning and evidence summaries. Core Data
Loader's captured sources, internal hashes, validation reports, previews and
approval state remain governed by its in-memory session contract; do not serialize
them as project records or restore an old approval. Retain only references and
status/log outputs that their owning workflows permit. Never print or persist
credentials, tokens, token-cache contents, private keys or sensitive payloads.

## Persistence failure and recovery

If saving, versioning, registration, state update, run recording or token logging
fails, stop the affected durable handoff with `artifact_persistence`; do not
claim it completed or continue submission from an incomplete preparation handoff.
Keep safely written outputs and existing state. When writable, record a failed
run using schema-supported `notes` and `artifact_refs` for the failed stage,
redacted cause, intended destination, completed writes and recommended action.
If that record cannot be saved, return those details without claiming persistence
or silently switching projects.

These local writes are not atomic. On recovery, inspect existing versions,
registrations, run references and state; reconcile completed writes and resume
only the missing local work under the original versioning/confirmation rules.
Do not delete partial artifacts, duplicate registrations or replay Fusion loads
to repair bookkeeping. A failure after a load may coexist with committed Fusion
changes: retain known submission identifiers and reconcile through the owning
status and saved-state workflows before any separately approved correction.
If a required service or supported contract is unavailable, report that workflow
gap instead of substituting a custom writer. Persisted plans and run records
grant no external-operation or approval authority.
