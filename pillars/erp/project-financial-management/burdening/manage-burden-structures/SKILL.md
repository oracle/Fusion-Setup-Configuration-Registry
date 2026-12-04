---
skill_id: "erp.project-financial-management.burdening.manage-burden-structures"
name: "Manage Burden Structures Setup Task Guidance"
description: "Create a new burden structure with cost bases, burden cost codes and expenditure types through governed FSM CSV import; hold unproven existing-row operations."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
task_code: "PJF_MANAGE_BURDEN_STRUCTURES"
task_name: "Manage Burden Structures"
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
version: "0.1.3"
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
  - "core.runbook"
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-structures/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/manage-burden-structures/current/"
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
  - "Read-only setup exports and reference lookups through the owning capabilities."
  - "Creates a burden structure and requested child associations only through approved task-routed core.data-loader execution."
required_privileges:
  - "Authorized Manage Burden Structures setup access and task export/import privileges in the selected environment."
---

# Manage Burden Structures Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Burden Structures` under `Burdening`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_BURDEN_STRUCTURES`
- task_name: `Manage Burden Structures`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Burden Structures` under `Burdening`.

## Setup Task Metadata

- Task name: `Manage Burden Structures`
- Task code: `PJF_MANAGE_BURDEN_STRUCTURES`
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
- Setup task name: `Manage Burden Structures`
- Setup task code: `PJF_MANAGE_BURDEN_STRUCTURES`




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

## Supported Scope

Create one previously absent structure and its complete requested hierarchy. Read/export existing structures for comparison and independent verification. Existing-name requests, updates, renames, end-dating, deletes, copy, child removal/replacement and explicit-null changes are held; do not turn a create into an upsert. Full matching existing state may be reported without a write, but does not authorize modification. This skill does not configure multipliers, build schedules, assign project schedules or calculate transaction burden.

At INPUT inspect the original business request before projecting child hierarchies. If it requests more than one structure, hold the whole request before artifact calls and do not silently split it into separate requests. Ask for a revised single-structure scope.

Complete the applicable hierarchy in one governed setup operation. Every base needs an expenditure type. After independently resolving its native type, an OTHER base accepts expenditure assignments but no burden cost codes; each other eligible base needs at least one code and expenditure type. At INPUT do not reject omitted codes before resolving the base type. Enforce type-dependent completeness at DESIGN, ask for missing or incompatible business values, and retain any incomplete draft locally; do not preview or write partial usable setup. A complete OTHER expenditure-only branch is not a partial burden-calculation draft.

Use native structure meanings, not internal type codes. Additive applies each burden code to raw cost; Precedence applies codes to the running subtotal. Multipliers belong to burden schedules. Existing cost bases of other types are also valid structure components. Independently resolve each requested base and its actual native CostBaseType, verify the corresponding enabled/effective lookup, and preserve that type in the assignment; never replace it with INDIRECT COST. For native OTHER, do not prepare burden cost-code children: the UI prevents that action with PJF-2235640, while allowing expenditure assignments. Do not silently remove requested codes; return the incompatibility and ask for a compatible business request. If a name identifies several eligible base/type combinations, ask for the business type choice. This does not permit creating, changing or enabling prerequisite definitions.

For fractional precedence, ask the user to supply a whole number and retain the original value in the local clarification record. Do not round it, propose a replacement as already selected, prepare an import or resume without the user's supplied whole number. Expenditure-type names are globally unique according to the confirmed business rule; reference-set linkage does not create separate expenditure identities with the same name. Still fail closed if a complete authoritative export contains genuinely conflicting parent identities.

## Read Order and Rule Execution

Read the shipped registry and its six current Markdown sources under ora-resource.
Select this exact task code/name and supported scope. Require ready task and
reachable nodes, unique IDs, a valid start node, supported actions, existing
source headings, one definition per named resolver, and resolved prerequisite
and transition targets. Stop on stale or incomplete sources; do not repair or
compile a graph at runtime or override readiness. Start at the declared node,
require all prerequisites, apply its owning source rule and follow only the
observed declared outcome. Stop on an undeclared result, retain sanitized
node/evidence references and finish only at a declared terminal. The graph
returns validation results; a successful terminal is not approval or import success.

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

The owning runbook supplies current task and dependency FSM exports as the authoritative artifact sources for these rules. Do not substitute a template-only export for current data or reuse an export from another target. Live type resolution uses core.fusion-api.apps-common.lookups. These task rules inspect prepared artifacts and return results; external calls and writes belong to their declared core/shared capabilities.

## Create Workflow

1. Bind the implementation project and exact Manage Burden Structures task in core.runbook. Preflight environment, privilege, live task identity and CSV eligibility through the owning export capability.
2. Obtain fresh native template and populated task exports. Obtain owning-task exports for requested cost bases, burden cost codes and expenditure types; resolve types through the shared lookup capability. Complete all pages and classify failed reads separately from absence. Collect structure name, calculation type, start date and requested hierarchy.
3. Execute the task rule plan: validate input shape, inspect artifacts and prove the name absent, resolve active references, apply disclosed create defaults, then enforce hierarchy and business rules. Stop on any held operation or unresolved reference.
4. Prepare the complete new hierarchy with the native metadata and exact members/headers below. Import required values explicitly, including defaults; do not rely on omitted-column importer defaults. Use UTF-8 CSV quoting, preserve native date representation, and include only requested new rows. Reject unexpected fields, internal IDs, translation or DFF payloads.
5. Use the normal core.runbook Task Hook and task-routed core.data-loader preflight. Preview target, task, exact rows, supplied/defaulted values, preservation expectations and SHA-256 of the final ZIP. Obtain explicit approval bound to that immutable artifact through the owning workflow. Any changed bytes invalidate approval.
6. Submit once through core.data-loader. Persist its durable receipt and returned request/process/content IDs before polling. Follow the owning status/log contract to terminal state; acceptance or In Progress is incomplete. Unknown outcomes and partial failures require reconciliation before any later attempt; do not retry automatically or switch routes.
7. Independently export PJF_MANAGE_BURDEN_STRUCTURES again. Compare the new header and every requested child by exact keys, explicit values and normalized dates. Verify all pre-existing header/child rows unchanged. Require terminal success plus matching readback to mark create passed. Report partial/mismatched outcomes as failed or blocked with retained logs and IDs.

### Local checks and native-artifact handoff

Use `scripts/validate_local.py` as a nonmutating task-owned check at the reached node. The `hierarchy` check accepts a JSON object with `bases`, each containing `name`, `codes` and `expenditure_types` lists; an empty or missing group returns clarification. The `flags` check consumes the already-defaulted `override_flag`, `default_override_flag` and `existing_default_names` from the verified complete current export; it does not establish export freshness or authority itself. The `native` check reads an original native ZIP and the intended `structure_name`, validates the four exact CSV headers and repeated native parent columns without modifying them, and blocks conflicting or detached rows. This is an artifact-validation handoff: it does not introduce customer ID fields, create a ZIP, select a new external route or prove an import succeeds. For original supplied artifacts, retain the original bytes and inspect them before any transformation; never repair a conflicting parent silently. All other input, source, lookup, package, approval and readback rules remain mandatory. The checks return local findings only, never `PJFBS.FSM_READY` or authorization.

Invoke `python3 scripts/validate_local.py --stage input --input <local-json>` only at `PJFBS.INPUT`, or `--stage design` at `PJFBS.DESIGN` for the flags check. For the native check at `PJFBS.DESIGN`, use `--stage native` and a JSON descriptor containing exactly `structure_name` and `original_native_zip`. Inspect only a permitted original supplied native artifact or prepared artifact, never captured Data Loader session material. Unknown keys are rejected, not discarded. These narrowly scoped checks do not validate the metadata's authority or replace any other graph action.

For request-level scope checking, pass `structure_names` as the complete list of names from the original request alongside `bases`, for example `{"structure_names":["Structure A"],"bases":[{"name":"Labor","codes":["Overhead"],"expenditure_types":["Professional"]}]}`. Zero or multiple names block before hierarchy inspection. Existing `bases`-only inputs remain supported as partial hierarchy checks; they do not establish the original request's master count or authorize a split.

For a supplied code order at INPUT, use `python3 scripts/validate_local.py --stage precedence --input <local-json>` with exactly `{"precedence": <supplied value>}`. This partial check preserves the supplied value and reports a whole-number clarification for a fraction; it does not choose a replacement or establish any other input, reference or execution prerequisite.

At DESIGN, use the partial `--stage hierarchy-design` check with `{"bases":[{"name":"Business base name","resolved_type":"<independently verified native type>","codes":[],"expenditure_types":["Business expenditure name"]}]}`. `resolved_type` is evidence from REFERENCES, not a new customer technical input. OTHER requires expenditure assignments and forbids code children; other verified eligible types require both groups. The check does not resolve types or prove their lookup eligibility. Retain all requested lists unchanged on rejection. Native packages still contain all four CSV members; a complete OTHER-only structure has a header-only cost-code CSV.

At `PJFBS.DESIGN`, check explicitly supplied business parent-name statements without creating a native artifact using `python3 scripts/validate_local.py --stage association --input <local-json>`. The exact descriptor is `{"structure_name":"Structure A","associations":[{"base_name":"Labor","child_structure_parent":"Structure A","child_base_parent":"Labor"}]}`. Each association requires `base_name`; either child parent key may be omitted when not supplied, but an explicit blank or null is invalid. Compare supplied names exactly and retain omissions; conflicting statements block and must never be rewritten. This is a partial check, not readiness or an external route. If an original native artifact is supplied, also inspect its original bytes using the separate `native` check; this business check does not replace it.

## Native FSM Contract

Retain ASM_SETUP_CSV_METADATA.xml unchanged from the current native template. Exactly four root CSV members are required; hierarchy references and repeated parent fields must agree.

| Member | Exact ordered columns |
|---|---|
| PJF_BURDEN_STRUCTURE.csv | IndStructureName,Description,IndStructureTypeMeaning,DefaultOvrSchFlag,OverrideSchFlag,StartDateActive,EndDateActive |
| ORA_PROJECT_COST_BASE_ASSIGNMENT.csv | PJF_BURDEN_STRUCTURE.IndStructureName,CostBase,CostBaseType,IndStructureName |
| PJF_COST_BASE_COST_CODE.csv | PJF_BURDEN_STRUCTURE.IndStructureName,ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase,CostBase,IndCostCode,IndStructureName,Precedence |
| PJF_COST_BASE_EXPENDITURE_TYPE.csv | PJF_BURDEN_STRUCTURE.IndStructureName,ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase,CostBase,IndStructureName,ExpenditureTypeName |

Header identity is IndStructureName. Base identity is structure/base/type; code identity adds IndCostCode; expenditure identity adds resolved expenditure type. The importer resolves names into internal IDs. Never insert generated IDs into CSV. Start/end dates use YYYY/MM/DD; API dates, when present in lookup evidence, normalize only for comparison. A blank end date on a new record is open-ended. Blank/null instructions for existing records remain held.

FSM plus CSV is the selected import/export route. REST transports exports/imports and type lookups; no direct structure CRUD route is selected. No task-specific FBDI, HDL or standalone ESS import/export contract is established; refuse requests through those routes rather than inventing jobs or payloads. A read-only business-object registration does not authorize a write. No structure DFF/translation columns are exposed by this native contract.

## Diagnostics and Recovery

Read ora-resource/ora_error_handling.md before preview or live execution. Classify invalid input, catalog mismatch, authentication, authorization, transport, Fusion API errors, process failure, timeout, artifact persistence and approval blockers using governance/error-handling-guidelines.md. Persist redacted findings, operation/task/environment identity, external IDs, last status, elapsed wait and safe next action under the project workspace; never persist credentials, tokens, token caches, secrets, private keys, full base64 payloads or sensitive customer details.

Use the owning core/shared capability's bounded read retry and polling limits; record its wait_seconds and interval before execution. On timeout stop, retain the receipt and last status, and request an explicit later status check. Failed or unknown imports require fresh-export reconciliation; no automatic resubmission or assumed atomic rollback is permitted.

## Simple Happy Path

Create a unique additive structure starting on the intended application date, with one existing INDIRECT COST base, one existing burden cost code and one active raw expenditure type. Use documented defaults for optional flags and additive precedence. Resolve actual references afresh in the selected sandbox. Execute the normal preview/approval/import/readback flow above; authoring checks and a prepared ZIP are not a passed sandbox test. Keep exhaustive edge/update/delete testing separate.

## Product Guidance

[Oracle 26D: Example of Defining Burden Structures](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/implementing-project-financial-management-and-grants-management.pdf#page=125) explains the prerequisite definitions, structure hierarchy and schedule-owned multipliers (PDF pages 125–127; printed pages 113–115).
