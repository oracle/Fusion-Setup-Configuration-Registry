---
skill_id: "erp.project-financial-management.application-extensions.manage-project-process-configurator"
name: "Manage Project Process Configurator Setup Task Guidance"
description: "Create and update Project Process Configurators through native FSM imports, and validate or export Invoice, Revenue, Burden and Asset grouping definitions with process-specific rules and preserved identities."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Application Extensions"
functional_area_code: "ORA_ASK_APPLICATION_EXTENSIONS"
task_code: "ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR"
task_name: "Manage Project Process Configurator"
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
version: "0.2.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "execution_result"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.rest-api-client"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/manage-project-process-configurator/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/manage-project-process-configurator/current/"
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
  - "Delegated reference workflows read the selected Fusion environment."
  - "Separately approved imports through core.data-loader can create or update configurators."
required_privileges:
  - "Selected-environment privileges to read process lookups, configurators and source LOVs."
  - "Task export/import privileges for the requested delegated operation."
---

# Manage Project Process Configurator Setup Task Guidance

## Purpose

Create, update, validate and export `Manage Project Process Configurator` setup
through native FSM imports. Resolve supported operations per record, apply the
process-specific rules, execute through the owning framework workflow and
verify saved state. This skill has no delete operation.

## Business workflow

Use one parent business record per requested definition. Resolve its operation,
exact Name and Business Process before its sources. A bulk request may mix
processes; do not apply one process code to the entire request. Keep source
assignments, aliases and filters attached to their own parent.

| Business Process Code | Meaning | Definition |
|---|---|---|
| PJB_BILLING | Project Invoice | Numeric formula, up to ten assignments and optional source-specific filters |
| PJB_REVENUE | Project Revenue | Numeric formula with its own source/filter inventory |
| PJC_BURDEN_GROUPING | Burden Cost Grouping | Nonempty distinct grouping selection; Transaction Number source |
| PJC_CAP_LINE_GROUPING | Asset Line Grouping | Nonempty distinct grouping selection from Asset sources |

### Rule loading and validation

Retain task context through core.data-loader and use its Task Hook after normal
native artifact preparation. Evaluate the process-specific business rules before
the Data Loader preview. A validation node does not dispatch a write. The compiled
[registry](ora-resource/ora_rule_registry.json) has six source resources:

1. [Input validation](ora-resource/ora_input_validation.md): required groups,
   per-record intent, size limits, formula/filter grammar and bulk isolation.
2. [Reference lookups](ora-resource/ora_reference_lookups.md): the sole owner of
   process, source, current parent/child, grouping-peer and filter/type resolvers.
3. [Defaults](ora-resource/ora_defaulting_rules.md): apply only conditional
   create defaults; preserve omitted saved values on update.
4. [Dependencies](ora-resource/ora_dependency_readiness.md): applicable readiness.
5. [Design enforcement](ora-resource/ora_design_enforcement.md): process policy,
   global uniqueness, immutable process, active peers and state preservation.
6. [Errors](ora-resource/ora_error_handling.md): consolidate blockers, distinguish
   unavailable evidence from invalid input, and retain safe completion outcomes.

Resolve source choices first from the selected process's JSON in `ora-resource`:
[Invoice](ora-resource/PJB_BILLING.json),
[Revenue](ora-resource/PJB_REVENUE.json),
[Burden](ora-resource/PJC_BURDEN_GROUPING.json), or
[Asset](ora-resource/PJC_CAP_LINE_GROUPING.json).
These references supply source codes, canonical Names, datatypes and allowed
source/filter relationships. A unique seeded source match resolves that reference
for FSM preparation; a successful live source LOV is not a prerequisite.
Use a live source lookup only for an unlisted source, a concrete target conflict,
or an environment-specific identity actually required by the selected operation.
Retain the seed release; the JSON is not a current environment export and cannot
override an observed target rejection. Keep current process eligibility, global
Name uniqueness, update baselines and required peer checks as live validations.

### Validation and preview boundary

Evaluate the non-write task graph before building the Data Loader preview.
PPC.EXECUTION_GATE checks readiness for preview, not an existing preview or
approval. Return ordered rule results at PPC.VALIDATION_DONE. Task Hook then
builds the preview, obtains approval and verifies the unchanged final archive.
Validate/export-only requests do not need an import artifact or write approval;
return their applicable evidence without dispatching an import.

### Existing identity, rename and preservation evidence

On Update, keep ExistingConfiguratorId and OriginalName separate from
RequestedName. An ordinary Name-only update locator means OriginalName; a
rename must explicitly identify both the existing record and RequestedName.
Resolve the baseline by the existing identity, then independently check the
proposed global Name, excluding that identity. Never match the update by an
unused proposed Name or reinterpret a missing baseline as Create.

Before a preservation-dependent update, obtain a current populated native
export through the owning shared task-level data-export workflow, or use a
supplied export with verified target, task, release, timestamp and SHA-256
provenance. Apply Export artifact safety before delegated acquisition. This is
required update evidence, not a new payload format.
Retain all parent/source/translation rows for the selected original identity,
including nonempty Description, installed languages and SourceLang. A template
or REST parent/source read alone is insufficient. Treat unrequested native cells
as preserved evidence, never as an implicit clear. Compare native before/after
rows when REST does not expose the preserved values.

For a qualified rename, keep the original native parent linkage and unrequested
source/language rows; change only the requested translation Name using the
already qualified task-bound mapping. Do not replace every parent-link Name
with RequestedName. Require that mapping and before/after same-ID evidence to
be supplied or established by the owning workflow. If the target/template does
not establish this mapping, hold the rename; do not invent a new encoding,
recreate the record or require an unrelated live suite to qualify ordinary
unchanged-name updates. Existing reviewed native evidence remains applicable
only to its recorded variants and target/template compatibility.

### Batch consistency before preview

After per-record identity resolution and defaults, reconcile the entire pending
batch against saved state. Reject conflicting repeated ExistingConfiguratorId
values even when different locator forms were used. For each grouping process,
count pending distinct records whose effective Active is Yes, including Create
defaults; more than one is a conflict even when no saved active peer exists.
Never pick a winner or silently change another row to inactive. Keep Burden and
Asset scopes separate, and do not apply this restriction to Invoice/Revenue.

A batch must not rely on import order to deactivate one grouping definition and
activate another. Hold such a switch for separately approved, independently
verified stages through the owning workflow; do not promise atomicity. Preserve
independent valid rows as plans, but do not submit a combined conflicting ZIP.
Any revised user choice requires revalidation and a fresh bound preview.

### Create and update handoff

For Create, default omitted Active to Yes for Project Invoice, Project Revenue,
Burden Cost Grouping and Asset Line Grouping. Honor explicit Yes or No.
On Update, omission preserves the saved Active value. Show defaulted activation
and its origin in the Data Loader approval preview, and write the resolved
value into the FSM package. Resolve grouping activation conflicts before
preview. Create requires a globally unused Name.
Update resolves exactly one existing parent and its children,
keeps BusinessProcessCode unchanged, and records requested versus preserved
values. A no-change request returns already matching rather than creating a
duplicate. Missing update target is an identity issue, never create intent.

### Burden and Asset grouping inputs

For `PJC_BURDEN_GROUPING` and `PJC_CAP_LINE_GROUPING`, collect Name, process,
eligible selected sources and any requested Active change or supported text
change. Users select grouping sources; they do not supply an arithmetic formula,
formula alias or source filter. Explain inapplicable supplied inputs instead of
silently dropping them. Formula grammar, alphanumeric formula-alias rules and
source-filter grammar belong to Invoice/Revenue, not PJC customer input.

Numeric grouping aliases and the grouping representation are system-managed
artifact fields. Generate unique zero-based aliases for new assignments in the
prepared selection order; preserve existing source-to-alias mappings for retained
assignments on Update. Allocate an unused digit to a new source when needed,
within the ten-source limit. Validate these generated fields internally; do not
ask the user to choose numeric aliases. Compare the saved selection and mapping,
without promising identical serialized source order across native routes.

Before defaulted or explicit activation, check other active definitions of this
same grouping process, excluding the current saved identity on Update. If a peer
is active, report `PPC_ACTIVE_CONFLICT` before upload using this message:

> You can't have more than one active {BUSINESS_PROCESS} configurator.

Replace `{BUSINESS_PROCESS}` with the resolved business-process meaning and
identify the active peer separately. Report `PJB-2190814` only when Fusion
returns it. For Create, offer to create the new definition inactive and wait
for the user's choice. Never silently change Active to No or deactivate the
peer. If the user chooses inactive creation, revalidate the revised record
and include the choice in a fresh bound preview. An activation conflict on
Update leaves the saved definitions unchanged.

### Grouping operation matrix

Both grouping processes use FSM through core.data-loader for the supported
operations below. The recorded setup tests qualified these operations on
CPTEEHGQY with the task-bound `11.13.27.04.0` native package. Reconcile the current
target/template and requested delta before execution; that evidence is not a
universal release guarantee or a prerequisite to rerun the entire suite.

| Operation | Burden Cost Grouping | Asset Line Grouping | Interface and qualification |
|---|---|---|---|
| Create | Select Transaction Number | Select 1–10 distinct eligible Asset sources | FSM; create/readback verified; apply the Active rules above |
| Rename | Retain Transaction Number and its mapping | Retain selected sources and mappings | FSM Update; inactive and active rename/restore verified using native translation Name while preserving parent linkage; preserve unrequested language rows |
| Change Sources | Only Transaction Number is currently eligible; a different-source replacement is unavailable, and removing the sole source is invalid | Replace/add eligible selections while retaining unaffected assignments | FSM Update; Asset Contract-to-Expenditure Type replacement with Billable Indicator retained verified; qualify any additional removal pattern separately |
| Activate | No different active Burden peer | No different active Asset peer | FSM Update; activation/readback verified; same-process peer guard applies and excludes self |
| Deactivate | Retain source and identity | Retain sources and identity | FSM Update; deactivation/readback verified for both processes |
| Delete | Excluded | Excluded | This skill has no delete route; do not delete/recreate to implement an update |

### Grouping UserConfiguration through FSM

Omitted grouping UserConfiguration at the business-request level is normal:
the user selected sources, and the native grouping representation is generated
internally. Do not request an arithmetic formula to fill this field.

| Input or artifact state | Required handling | Qualification boundary |
|---|---|---|
| Business input omitted on Create | Prepare the selected sources, generated aliases and the verified native blank UserConfiguration cell | Grouping creates with a present header and blank cell were imported and read back successfully |
| Business input omitted on Update | Preserve unrequested saved behavior; prepare the qualified native encoding with the retained/revised source set | Blank-cell grouping updates, including source replacement, rename and Active changes, were verified; omission is not a request to remove sources |
| Blank native CSV cell | Retain the required header and task-bound package structure; use native derivation from selected sources | Verified for the recorded grouping create/update variants; do not manufacture an arithmetic or comma-separated formula in the cell |
| Explicit null in logical input, literal null marker, or omitted native column | Do not silently equate these with omission or a blank cell; hold the affected request for an established mapping/qualification | These distinct FSM encodings were not established by the blank-cell tests; do not infer REST setter behavior for FSM |
| Nonempty customer grouping formula or filter | Explain that it is inapplicable and retain the user's request for correction | Customer arithmetic/filter authoring is outside the grouping input contract |

### FSM create and update

Use FSM for both single-record and bulk create/update requests. Resolve each
record's process, identity and requested delta independently; record the route
as FSM in setup_data_routing. Do not use Process Configurator REST POST/PATCH,
convert CSV rows to REST writes, or offer REST mutation as an update fallback.
Read-only REST reference resolution and saved-state verification remain allowed
through the declared core client; they do not create or update configurations.

Invoke **core.data-loader through its current documented workflow** with project,
target, task code, FSM mode and the current task-bound native artifact. Data
Loader owns conversion, source review, immutable artifacts, Task Hook, preview,
approval, submission and diagnostics. Preserve its applicable gates; a material
payload change requires a new bound preview. For updates, establish native
matching, preservation and any requested clear/replacement semantics. If FSM
cannot express the requested change safely, hold that operation with the exact
limitation; do not delete/recreate or substitute another write route.

After the owning workflow reports completion, independently read the same
parent/children through the declared reference workflow. Compare expression,
active state, source/alias/filter mapping, language-specific values when the
channel exposes them, peers and preserved siblings. A successful import job
alone does not establish the requested business state. Keep uncertain outcomes
for reconciliation rather than automatic replay.

### Export artifact preflight

Apply Export artifact safety in ora_error_handling.md before any delegated
export, log/receipt persistence or result download. Use the existing public
shared.setup-export.task-level-export workflow with its supported output options.
Select a fresh empty uniquely named run directory under the selected project's
exports folder and stop only the affected handoff if its safe destination cannot
be established. Supplied current exports may be reused after provenance and
freshness checks; they are not the only acquisition route. These assisted checks
follow the Manage Event Types and Manage Invoice Methods pattern. They do not
replace the shared writer or claim an atomic/race-proof provider guarantee.

### Native CSV contract

Use a supplied current task-bound template after verifying its ASM task,
environment/release, provenance and native members, or acquire it through
shared.setup-export.task-level-export after Export artifact safety passes.
A template supplies schema; a separately authorized populated export supplies
configured task data. A template alone cannot establish saved values or language
preservation. Preserve the returned ASM metadata and member relationships. The
following headers are documented for `11.13.27.01.0` and observed in a native
template for `11.13.27.04.0`:

| Member | Headers in CSV order |
|---|---|
| ORA_PJF_PROJECT_PROCESS_CONFIGURATOR.csv | Name, ConfigurationType, Description, UserConfiguration, Active, BusinessProcess |
| ORA_PJF_PROJECT_PROC_CONFIGURATOR_SOURCES.csv | ORA_PJF_PROJECT_PROCESS_CONFIGURATOR.Name, Alias, EnteredLanguage, UserFilter, SourceName |
| ORA_PJF_PROJECT_PROCESS_CONFIGURATOR_TRANSLATION.csv | ORA_PJF_PROJECT_PROCESS_CONFIGURATOR.Name, Description, Language, Name, SourceLang |

CSV carries the resolved **BusinessProcess meaning**, not a BusinessProcessCode
column. Resolve that code/meaning per parent; SourceName belongs to this process.
Source and translation members link through the parent's Name. No operation or
numeric identity columns occur in these headers. UserFilter is carried in the
sources member; do not invent a separate filter CSV merely because metadata
registers filter migration objects. Preserve installed-language text on update.

If the task-level template wrapper encounters a local metadata discovery
error before submitting an export, delegate to the
[shared FSM task-code template workflow](../../../../../shared/setup-export/fsm-csv-export/SKILL.md).
Use task `ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR` in template-only mode.
Confirm task CSV support and apply the same Export artifact safety checks for
the selected project and its fresh export directory. If Fusion already
returned a `ProcessId`, resume that export through the same workflow. If
submission is uncertain, reconcile it before starting another export.

### Create without a populated export

Apply this create path to Project Invoice, Project Revenue, Burden Cost Grouping
and Asset Line Grouping on both empty and populated targets. Use the task-bound
template for the package schema, including its headers and ASM metadata. Do not
request a populated export or a saved example to prepare a create. A data export
with only headers can supply no field values and does not block creation.

Use the declared current REST reads for global name availability and process
eligibility, and use the process seed references for source validation. A
complete read with zero matching names establishes name availability. A
matching name blocks a create. For active grouping creates, a complete peer
read with zero same-process active records passes the peer check. A different
active grouping peer blocks that create under the Active rules above. If an
export is empty or denied, apply these same checks. A partial or denied REST
read leaves the affected check unresolved. Continue to require the native
preservation baseline above for preservation-dependent updates.

1. Apply the task's Active default and serialize the resolved state in the
   parent CSV as `Y` for Yes and `N` for No. Check the Active rules before
   preparing the package, including the same-process peer check for active
   grouping definitions. The `11.13.26.10.0` native importer source accepts
   the supplied lookup code directly and expects a supplied Active value.
   Independent create readback on `11.13.27.04.0` verified both `Y` and `N`
   across all four processes. Confirm the mapping against the target release
   and task template before use.
2. Use [the target language catalog](ora-resource/ora_reference_lookups.md#create-language-evidence)
   for native language codes. Resolve a supplied source language by its
   installed identity, otherwise use the sole target base language when a
   code is needed. For the tested `11.13.27.04.0` create package, Fusion
   accepted the target's resolved base-language code in `EnteredLanguage`
   on each source row. Validate this field independently of the translation
   member. Blank values and explicit non-base language codes require their
   own task-native evidence.
3. Prefer a header-only translation CSV when the target-compatible create
   evidence establishes that Fusion generates the required translation rows.
   If task evidence shows an explicit source translation is required, use the
   qualified fallback: add one linked source translation row per new parent
   with `Language` and `SourceLang` both set to the resolved source code, the
   parent Name and the same Description. Do not duplicate source text across
   additional languages as authored translations. This is package preparation,
   never an automatic retry. If a controlled test of the first form was
   submitted, reconcile saved state before considering a new package and
   obtain fresh Data Loader validation, preview and approval for changed bytes.
   On the tested multilingual `11.13.27.04.0` target, native after-export
   confirmed that Fusion generated rows for the installed languages, linked
   them to the base language, and retained the source text. Verify this
   separately on Starter release `11.13.26.10.0` and for other unqualified
   language configurations before relying on the same translation strategy.
4. Bind the native field evidence and translation strategy to the task,
   process scope, release and template headers before customer execution. If
   evidence is missing, report the exact unresolved field and use the
   controlled qualification below to establish it on an eligible test target.

For an explicitly requested qualification in a test environment, prepare a
candidate under the create happy path with a task-bound template and fresh test
definitions. Include active definitions only when the requested test covers
activation. Apply the same-process active peer check to each active grouping
fixture before preview. Resolve the selected processes and sources, the
proposed names and the applicable language catalog before preparing the archive.
Record the candidate field values and language strategy as test assertions,
validate the package structure and source intent, and show the candidate and
verification limits in the ordinary Data Loader preview before approval. No
prior successful run is needed for this bounded qualification. Confirm the
mapping only after the terminal result and readback. A candidate package,
template metadata or another task's behavior cannot qualify a customer import.

After the terminal load result, independently verify the inactive/active
state, sources, expression where applicable and the actual saved language rows
through the task's available readback channels. Compare languages and source
relationships against the target catalog and compare the saved text separately.
Report any language dimension the readback cannot establish. Treat
single-language and multilingual coverage as separate observations.

### Operation readiness

Live process and parent/child reads are established. Source selection, datatypes
and allowed filters resolve from `ora-resource/{BusinessProcessCode}.json` first.
When a live source lookup is needed, use an existing contextual link and keep
missing context explicit. A failed optional source LOV does not invalidate a
unique seed match; a concrete environment conflict requires reconciliation.

Do not import framework Python functions or write another HTTP, OAuth or
importer implementation. Use the public owning workflow interfaces.

For FSM, check task CSV export/import support and use the task-bound native template
through the supported FSM workflow. A fresh-name create with resolved active
state and applicable formula and source/alias values proceeds through normal Data Loader
validation and approval. Its successful import and independent readback are
the happy-path test's assertions, not a prerequisite requiring a previous test
to have passed. Unrelated update/null/clear cases do not block this create.
For an actual update, retain its exact identity, preservation and applicable
blank/null/source-replacement checks; header presence alone does not establish
those semantics. If CSV is unsupported or cannot preserve the requested update,
hold that operation with its native contract limitation. Do not infer support
or a product failure from an unexecuted test or silently use REST mutations.

Template acquisition, read-only export and local explanation do not prove
create/update acceptance. Formula syntax validation does not run Invoice or
Revenue processing. Invoice current-run sources can skip when no regular invoice
transactions exist; do not apply that branch to Revenue. Burden changes are
consumed by Generate Burden Costs. Asset grouping is site-wide for opting
project types, additive to standard Project/Task/CIP grouping, and takes effect
in later asset processing. These jobs are separate operations.

### Examples

- Create an inactive Invoice definition using the process's Funding source,
  alias Funding and formula `"Funding" * 0.10`; resolve its exact source Name.
- Update only the existing Revenue formula: preserve parent and assignment
  identities, active state and filters, then independently read them back.
- Validate an Asset grouping with Billable and Contract sources: use distinct
  eligible sources and numeric aliases; inspect active peers in Asset scope.

## Setup Task Skill Contract

- task_code: `ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR`
- task_name: `Manage Project Process Configurator`
- parent_skill_id: `erp.project-financial-management.application-extensions`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Application Extensions`
- functional_area_code: `ORA_ASK_APPLICATION_EXTENSIONS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to create/update through FSM, or to plan, export and validate
this task's setup data under `Application Extensions`.

## Setup Task Metadata

- Task name: `Manage Project Process Configurator`
- Task code: `ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

For a selected FSM stage, `CSVExportImportSupportedFlag` is `Y`; use:

1. Apply Export artifact safety, then export through `shared.setup-export.task-level-export`, or verify a supplied current native artifact.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Application Extensions`
- Setup task name: `Manage Project Process Configurator`
- Setup task code: `ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `execution_options`: FSM batch/stage scope; create/update uses FSM only

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `execution_result`: per-record route, operation, confirmed state, verification and safe resume point
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.project-financial-management.application-extensions` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

### Preflight, failure and redaction

Preflight the selected target, operation, references, requested fields and
baseline before preview; apply the task-bound native template requirements.
Fail closed on unresolved identity, privileges or unsupported fields. Follow
the owning Data Loader workflow for all create/update submissions.

Classify failure as input, metadata, auth/privilege, transport, Fusion API,
process timeout/failure, artifact persistence or approval. Retain sanitized
status, stage, confirmed effects and a safe resume action under the project.
Do not replay a dispatched write or switch channels on an uncertain outcome;
reconcile status/readback first and report partial progress honestly.

Redact credentials, tokens, Authorization headers, private keys and token-cache
contents from prompts, diagnostics and artifacts. Use the core authentication
workflow and approved external cache. Apply the repository's
`governance/error-handling-guidelines.md`; neither this skill nor its references
change core/shared security or approval controls.
