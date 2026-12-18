---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-user-defined-formulas"
name: "Manage User-Defined Formulas Setup Task Guidance"
description: "Manage accounting formulas for an application and event class, resolve eligible references through read-only REST, and route approved changes through core Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "ORA_XLA_MANAGE_FORMULA"
task_name: "Manage User-Defined Formulas"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.7.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "formula_definition_and_identity"
  - "target_fusion_environment"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "data_loader_preview_or_result"
  - "formula_verification_and_consumer_impact"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-user-defined-formulas/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-user-defined-formulas/current/"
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
  - "Reads formula context, definitions, reference eligibility, metadata through the core REST client."
  - "Submits approved formula changes only through core.data-loader when current registration supports the operation."
  - "Formula updates can automatically invalidate related journal-entry rule sets."
required_privileges:
  - "Read access to selected application, event class, formula, eligible sources."
  - "Formula maintenance and Data Loader privileges for the approved operation."
---

# Manage User-Defined Formulas Setup Task Guidance

## Formula Identity

For creation, require FormulaCode matching `[A-Z0-9_]{1,30}` and a nonblank Name of at most 80 characters after derivation. The code may start with an uppercase letter, digit or underscore. Names have no model first-character or uppercase-code restriction; lowercase letters, spaces and digits are valid. Derive omitted identity fields under ora-resource/ora_defaulting_rules.md, preserve supplied values, and validate supplied and derived values before the application-wide duplicate review. Current operation/mutability/loader checks remain required; do not silently repair invalid supplied identities.

## Purpose

Manage accounting formula definitions for a selected application and event class.
Creating or updating a formula does not automatically assign it to Accounting
Attributes, Account Rules, or Journal Line Rules.

Supported operations are browse, search, retrieve, create, update supported
fields, change status, delete eligible formulas, and verify results.

## Read-Only Contract Discovery and Repair

When explicitly asked to resolve missing execution contracts, perform this stage
before formula preparation. This stage selects core.fusion-api.rest-api-client
and the owning core authentication contract. Confirm the configured target matches
the selected project's active Run Book. Verify read access by successful metadata
responses. Fusion enforces operation authorization during execution.

1. GET the describe resources for subledgerApplicationsLOV,
   accountingEventClassesLOV and accountingSourcesLOV under
   /fscmRestApi/resources/11.13.18.05/. These resource identities come from the
   existing Manage Sources contract and the requested formula-source LOV.
   Require exact returned resource names. Read supported attributes, queryability,
   finders and bind parameters from those responses before querying collections.
2. Resolve the target application ID from an exact match across all pages. Resolve
   event class before source selection: use the canonical existing target's class
   for an update, or validate/uniquely derive it for creation and ask if ambiguous.
   Resolve source references and construct the proposal before the complete
   application-wide existing-formula review; finish that review before submission
   preparation. Do not make class/source resolution depend on duplicate review.
3. Use the accountingFormulas read contract declared in this skill for duplicate
   review. Resolve loader business-object registration and fields through
   core.data-loader's discovery route and describe its registered resources.
   Do not guess alternate resource identities or import mappings.
4. For accountingSourcesLOV, require findFormulaSources in current describe
   metadata. Use its exact advertised bind names/types and the resolved context;
   do not substitute a generic source query for this finder. Retrieve every page
   until hasMore is explicitly false. A source is valid only when its matching
   application/type/code identity is returned for this configuration. When a
   findFormulaSources entry has SourceOriginCode null, treat its source-reference
   origin as S. Preserve non-null origins unchanged.
5. Inspect same-application formulas using only discovered supported read
   contracts; perform the complete name/code/expression review across all application
   entries after resolving the proposal and before submission preparation.
   Build quoted source references from the resolved identity and returned qualifiers.
   Apply the null-origin default before constructing qualified references. If the
   origin attribute is absent rather than explicitly null, retain the existing
   quoted-name fallback for a uniquely resolved eligible source. This source-LOV
   default does not change a stored formula's FormulaOriginCode or ownership.

Send REST-Framework-Version: 9 on every request. Keep filters/binds fixed during
pagination; verify response shape, returned context and forward progress. Failed,
partial, ambiguous or inaccessible metadata remains a blocker for dependent work.
Record redacted endpoint/parameter/schema evidence and diagnostics under the
project workspace. Metadata discovery does not resolve unrelated naming, syntax,
nesting, operation or mapping gaps, and never authorizes save/entity-validation,
direct REST writes, or loader submission. Preserve all existing loader capture,
Task Hook and authorization contract defined by core Data Loader.

## Creation Preparation and Existing-Formula Review

For a new formula:

1. Resolve application, event class, result datatype, and calculation. Use supplied
   values and declared lookups; ask for business information still unresolved.
2. Resolve referenced sources and construct the proposed expression.
3. Resolve the proposed name, code, and status using the defined defaults.
4. Check for an existing formula before preparing a creation submission.
5. Confirm submission of a new formula while an existing-formula match remains
   unresolved: present the matches and obtain an explicit decision to create a
   separate formula before preparing that creation submission. Do not assume that
   the original create request resolves a newly discovered match. This business
   decision does not replace core Data Loader's submission authorization.

Read every formula in the application across all pages, event classes, origins and
statuses. Compare proposed name/code/expression and present all matches with name,
code, event class, ownership, status, stored expression and match reason. Read all
applicable expression enclosures. Do not automatically change create into update.
An existing name/code collision must be resolved to a valid distinct identity;
confirmation cannot waive a collision, failed scan or other required contract.
Recheck matching when application/name/code/expression changes. Complete this
review and any match decision before loader source preparation.

For updates, first resolve the canonical existing target and preserve omitted
fields; review application-wide matches against the resulting proposed identity
and expression before submission preparation. The target matching itself is
expected. Explicit blank expression is a comparison value; an omitted update
expression preserves stored content. Missing criteria are unassessed, and failed
or partial scans never prove no match. Task Hook reconciles review and any explicit
creation decision with prepared archive rows. Detailed comparison and pagination rules are
in ora-resource/ora_reference_lookups.md.

## Formula Context and Expression Workflow

1. Classify the operation. For creation, resolve application, event class, result
   datatype and calculation before constructing the proposed expression. Use
   declared lookups and defaults where applicable; ask for unresolved values.
2. Resolve eligible references and construct the expression, then resolve proposed
   name, code and status. Perform the existing-formula review described above
   before preparing the creation submission; confirm a distinct creation when a
   match remains unresolved. For updates derive context from the canonical target.
3. Resolve the canonical application/origin/code identity for existing records.
   Preserve update datatype and creation-only fields. Read-only retrieval uses
   the declared core REST client without loader submission.
4. Apply the defined datatype, source, function-signature and cycle checks to the
   logical expression. Resolve source and nested references in context, preserve
   requested meaning and keep logical construction separate from serialization.
5. For a new formula with a nonblank expression, include Status Active in the
   payload whether or not Status was supplied in the request. Disclose any change
   from a different supplied status during preparation, before core's final approval
   preview. For an update, omit
   Status when not supplied to preserve the existing status. A missing expression
   on an update preserves the existing expression; an explicit clear is blank.
   Never submit Status Active with an effective blank expression. For a blank new
   formula, do not apply the Active default; omit Status if absent or Active, and
   retain an explicitly supplied non-Active status. Exclude supplied Active for a
   blank expression and disclose it before preview; do not substitute Inactive or add
   a mandatory Status question/separate confirmation for this defined exclusion.
   Follow core Data Loader's current preflight and approval contract, including its authorized exceptions.
   If clearing an existing Active formula would preserve an invalid Active/blank
   state, resolve that specific conflict before submission. A request to activate
   a blank formula cannot be reported as fulfilled without a nonblank expression.
6. Verify datatype intent, registered writable fields and keys. Recheck changed
   comparison criteria and use the normal core loader preflight. Fusion enforces write authorization and
   parser/model validation during approved processing.
7. Only on a later explicit status or verification request, obtain the matching
   load outcome through core Data Loader. After terminal success, read back the
   canonical identity, context,
   datatype, returned status and actual expression. An unexpected blank
   expression is a verification failure; an intentionally blank expression is
   allowed. Do not claim activation merely because Status was omitted.

## Formula Execution Workflow

Use read-only REST through `core.fusion-api.rest-api-client` and core
authentication for resolution and validation evidence. Confirm environment,
identity and read contracts before external calls. Prepare and submit
changes only through `core.data-loader`. Its current file-based preflight and approval
contract, including authorized same-request exceptions, is authoritative; do not
add a task-level approval gate.
Confirm current loader support for the exact operation before preparing changes.
Never substitute a direct REST write, UI save, or entity-validation call.

Core owns authentication, redaction, session lifecycle, final preview formatting,
approval, submission, initiation reporting, status monitoring and retry/recovery
policy. Present formula-specific duplicate reviews, defaults, exclusions and
impact disclosures during preparation, before requesting core's final preview.
Display that returned preview verbatim without adding formula details or another
approval question. Return core's accepted-initiation report immediately. Do not
automatically poll or perform semantic readback in the initiation request.

Load the task resources before evaluation:

- [Input validation](ora-resource/ora_input_validation.md)
- [Reference lookups](ora-resource/ora_reference_lookups.md)
- [Defaults and derived fields](ora-resource/ora_defaulting_rules.md)
- [Design enforcement](ora-resource/ora_design_enforcement.md)
- [Errors, preview and verification](ora-resource/ora_error_handling.md)

Evaluate the compiled [task registry](ora-resource/ora_rule_registry.json) through
core Data Loader's Task Hook. The provided requirements do not specify every API,
finder bind, function signature, naming rule or loader mapping.
The owning resources cover context and identity, Number/Character/Date results,
source qualification, conditional expressions, verified function signatures,
dates/comparison literals, nested formulas, meaning preservation,
transport and persisted-result verification. The numeric source-times-literal
create is a verified execution baseline, not a restriction on formula design.
Use the declared lookup and loader contracts for preflight checks. Fusion validates
parser acceptance, operation authorization and model restrictions during approved
processing; surface its errors. Persisted-result verification follows step 7
above, after a later explicit request and matching terminal success.

The generated FSM metadata below records the catalog default; it does not prove
operation support or authorize a different import route.

## Setup Task Skill Contract

- task_code: `ORA_XLA_MANAGE_FORMULA`
- task_name: `Manage User-Defined Formulas`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage User-Defined Formulas` under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Manage User-Defined Formulas`
- Task code: `ORA_XLA_MANAGE_FORMULA`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

Use this catalog transfer workflow only when explicitly selected. An export is
not a prerequisite for read-only formula resolution or maintenance. Formula
mutations remain subject to the operation-specific gates above.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage User-Defined Formulas`
- Setup task code: `ORA_XLA_MANAGE_FORMULA`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `requested_operation`
- `formula_definition_and_identity`
- `target_fusion_environment`
- `execution_approval`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `data_loader_preview_or_result`
- `formula_verification_and_consumer_impact`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
