---
skill_id: "erp.financials.general-ledger.manage-statistical-units-of-measure"
name: "Manage Statistical Units of Measure Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Statistical Units of Measure under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_STATISTICAL_UNITS_OF_MEASURE"
task_name: "Manage Statistical Units of Measure"
parent_skill_id: "erp.financials.general-ledger"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-statistical-units-of-measure/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-statistical-units-of-measure/current/"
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
side_effects: []
required_privileges: []
---

# Manage Statistical Units of Measure Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Statistical Units of Measure` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_STATISTICAL_UNITS_OF_MEASURE`
- task_name: `Manage Statistical Units of Measure`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Statistical Units of Measure` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Statistical Units of Measure`
- Task code: `GL_MANAGE_STATISTICAL_UNITS_OF_MEASURE`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Accept a successful, complete exact-key BOSS check for assignment presence or absence; use full-data export only after BOSS fails.
2. Obtain the compatible native FSM template through `shared.setup-export.task-level-export`; template-only export remains required when no eligible template exists.
3. Validate setup task data with `shared.validation.setup-data-validator`.
4. Validate reference data with `shared.validation.reference-data-validator`.
5. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Statistical Units of Measure`
- Setup task code: `GL_MANAGE_STATISTICAL_UNITS_OF_MEASURE`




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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Task contract

This task assigns a statistical unit to a natural-account segment value within
one chart of accounts. The composite chart/account identity is the key;
UnitOfMeasure and Description are attributes. Chart/account creation, SCM unit
classes or conversions, and journal posting require their owning workflows.

Owner: ERP financials pillar team. Reviewers: General Ledger SME/Pillar Lead,
FSCR A-Team/core and QA. Keep this skill generic. Target names, account values,
approvals, process IDs, source snapshots and test outcomes belong only in the
active ignored project. Derive references from the selected target and request;
examples and prior-run receipts do not establish current references.

## Sources and evidence boundaries

| Source | Supports | Boundary |
|---|---|---|
| CATALOG: knowledge/setup-task-catalog/effective/setupTasksAll.json and offering-functional-area-task-catalog.json | Exact task, hierarchy and CSV/FSM routing | Routing flags do not prove native processing or current privileges |
| TABLE: [GL_STAT_ACCOUNT_UOM, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glstataccountuom-10071.html) | Composite account/chart key; required account/unit lengths 25; optional description length 240 | Storage constraints inform FSCR preflight, not native CSV headers or multibyte semantics |
| BO: [StatisticalUnitOfMeasure, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreGeneralLedgerSetup_StatisticalUnitOfMeasure.html) | Assignment fields and read-optimized extraction view | Does not establish a writable assignment API or replication latency |
| COA: [chartOfAccountsLOV GET, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html) | Chart lookup and distinct structure-instance/chart identifiers | Numeric identifiers are not the native CSV chart code |
| VALUES: [value sets, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html) and [value children, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-valuesets_id-child-values-get.html) | Value-set metadata, account membership and eligibility attributes | An account value or combination is not an assignment baseline |
| METADATA: [ADF describe contract, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html) | Resource discovery, attributes and child navigation | Discovery is read-only and does not authorize mutation |
| Native FSM profile and FSCR policies in the resources below | Full CSV layout, reference mapping, safeguards, defaults and acceptance | Require compatible task/target template context; never present process counts as independently read field values |

Public documentation, the native import profile and conservative FSCR policies
have different roles. Do not invent an Oracle diagnostic from a preflight
failure or generalize compatibility to arbitrary releases, accounts or CSV
variants. Keep actual observations and unresolved target-specific behavior in
project evidence. The public documentation release is not the target build ID.

## Resource read order

1. [Input validation and native FSM profile](ora-resource/ora_input_validation.md)
2. [Reference lookups and read contracts](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Default handling](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling and validation exit](ora-resource/ora_error_handling.md)
7. [Compiled task registry](ora-resource/ora_rule_registry.json)

Read every complete source resource before interpreting its nodes. Each resource
owns its task-local rules; the graph owns their sequence and transitions.
Parent/project workflows own cross-task order. A clean compile is authoring
readiness, not completed rule evaluation or import success. Incomplete canonical
fields block the default planner; preserve the normal load approval gate.

## Implementation and validation workflow

1. Enter through router.implementation-router and select the project's objective,
   exact task, target and state. Confirm catalog flags, effective privileges and
   reference access. Route all actual loads through an active Run Book and
   core.data-loader; a role document does not establish effective user access.
2. Collect explicit create/update intent, chart identity, literal account, desired
   unit and optional description. Resolve one chart and distinguish its number,
   instance ID and native code through the owning lookup resource.
3. Obtain a fresh exact-task/same-target template-only export through
   shared.setup-export.task-level-export when no explicitly compatible template
   exists. Complete its gates and record native completion, context and checksum.
   Preserve the original ZIP under project/{project_id}/exports/.
4. Resolve chart/account references and assignment state through the lookup
   resource. Successful complete BOSS evidence is sufficient without a watermark
   or separate freshness proof. Use full-data export only after a recorded BOSS
   request, response-contract or pagination failure and its permitted recovery.
   A needed template export is independent; never bundle a full-data export by
   default. Failed/partial reads do not establish absence.
5. Apply the owning input, dependency, default and design rules. Reject duplicate
   input keys, create-existing, update-missing and implicit key changes; preserve
   literal values and unspecified update attributes. Return a proven no-change
   result without loading.
6. Prepare the full native profile from the compatible template. Preserve native
   metadata bytes, exact header and serialization, blank audit cells and immutable
   artifact integrity. Do not manufacture headers or add operation columns.
7. Let core.data-loader perform file validation, processing-limit checks and
   persisted preflight before core.data-loader.task-hook data-load. Use its
   returned rule plan, evaluate every applicable read-only node, and build the
   preview only after checks pass. An incomplete contract is a blocker, not an
   approval request. Do not invoke Task Validator directly or forge envelopes.
8. Let core.data-loader own final artifact/preview approval, archive verification,
   UCM upload and FSM initiation. Changed artifact bytes or approval-bound context
   restart the required lifecycle. Do not write assignments through direct REST,
   SQL or a browser shortcut.
9. Return the Data Loader helper's initiation report unchanged. Initiation is not
   completion. When status/results are requested, use its separate status workflow
   and available ProcessLog. Accept terminal native success only when every
   submitted row was processed successfully and none failed. For bulk FSM use
   detail-row counts, not aggregate object counts alone. Explicit field-level
   reconciliation uses BOSS first, with qualified full-data fallback only after
   BOSS failure. Never open or instruct UI/browser verification.
10. Register safe project evidence, failures, external IDs, durable run and token
    estimates through core project services. Keep credentials, configuration and
    managed external OAuth caches out of source artifacts and diagnostics.

## Generic decision scenarios

These are expected contract decisions, not claims about a particular execution.
The linked resources own their conditions and mechanics.

| Input or state | Expected decision | Owner |
|---|---|---|
| Create with a valid account and established absent assignment | Continue through remaining checks and normal load gates | Reference lookups, dependencies, design enforcement |
| Create with an existing key, even with a different unit | Block implicit overwrite | Design enforcement |
| Same-key update with explicit new unit text | Preserve the key; no SCM unit catalogue prerequisite | Input validation and design enforcement |
| Update a missing assignment | Block implicit creation | Design enforcement |
| Description omitted on create/update, or explicitly blank | Apply the operation-specific description policy; retain the full native row | Default handling |
| Desired state already present | Return no change; avoid unnecessary submission | Design enforcement |
| Repeated input key, or equal account text in different charts | Reject repeated composite keys; resolve different charts independently | Design enforcement |
| Successful complete BOSS zero/one result without a timestamp | Accept absence/baseline; no full-data fallback | Reference lookups |
| Successful BOSS result with multiple exact matches | Block ambiguity; no full-data fallback | Reference lookups |
| Failed BOSS check after permitted recovery | Qualify the full-data export fallback | Reference lookups |
| Qualified complete full-data fallback with zero rows | Accept absence; apply create/update intent separately | Reference lookups |
| Incompatible template/serialization, invalid input or unresolved dependency | Stop before preview/upload | Input, dependency and error resources |
| Initiated, pending, failed or partially successful native process | Do not claim full completion; preserve status/errors and reconcile before retry | Error handling |

## Failure, retry and support boundaries

Before side effects validate target, task/catalog support, effective privileges,
compatible template, exact native schema, safe artifact paths, immutable bytes
and the owning route's approval. Load ora_error_handling.md before preview or
execution. Core authentication owns its single eligible read renewal; do not
repeat denied requests per row or automatically retry a mutation.

On timeout retain process/request ID, last native status, elapsed wait and the
supported next-check path; do not initiate another process. On partial or failed
loads preserve errors and affected keys before a reviewed corrective load.
No automatic rollback is defined. All setup creation/update and verification
stay on the declared API/Data Loader paths; the UI is not a verification route.

Only the full compatible native profile is in scope. Omitted columns, material
uncertain multibyte boundaries, ineligible accounts and arbitrary serializations
require their owning checks; never infer support from generic parsing or an
unrelated successful load. Process acceptance does not prove stored-field
clearing, atomic create-only enforcement, replica latency or concurrent-writer
safety. Current references, source context and actual outcomes belong in the
project, while this skill retains only reusable contracts and source citations.
