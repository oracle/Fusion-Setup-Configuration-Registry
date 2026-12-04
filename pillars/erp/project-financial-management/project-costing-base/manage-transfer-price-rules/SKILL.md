---
skill_id: "erp.project-financial-management.project-costing-base.manage-transfer-price-rules"
name: "Manage Transfer Price Rules Setup Task Guidance"
description: "Plans and validates create-only transfer price rules through native FSM CSV, with explicit calculation inputs, reference checks, immutable approval and independent readback."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJF_MANAGE_TRANSFER_PRICE_RULES"
task_name: "Manage Transfer Price Rules"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-transfer-price-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-transfer-price-rules/current/"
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
  - "Reads approved target rule and reference state and prepares a native FSM package."
  - "Creates new rules only through core.data-loader after its exact-artifact approval."
required_privileges:
  - "Privileges to export PJF_MANAGE_TRANSFER_PRICE_RULES and read its references."
  - "Applicable Data Loader and setup import privileges when the exact create is approved."
oracle_supplied_guidance_status: "Create-only task guidance; existing-record, raw-presence, replay and DFF variants are unsupported."
oracle_supplied_guidance_files:
  - purpose: "Input validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Defaulting"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "References"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Dependencies"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Design enforcement"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Error handling"
    location: "ora-resource/ora_error_handling.md"
---

# Manage Transfer Price Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transfer Price Rules` under `Project Costing Base`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_TRANSFER_PRICE_RULES`
- task_name: `Manage Transfer Price Rules`
- parent_skill_id: `erp.project-financial-management.project-costing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Costing Base`
- functional_area_code: `ORA_PJC_PROJ_COSTING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Transfer Price Rules` under `Project Costing Base`.

## Setup Task Metadata

- Task name: `Manage Transfer Price Rules`
- Task code: `PJF_MANAGE_TRANSFER_PRICE_RULES`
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
- Functional area / Setup Object: `Project Costing Base`
- Setup task name: `Manage Transfer Price Rules`
- Setup task code: `PJF_MANAGE_TRANSFER_PRICE_RULES`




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

Use the parent functional-area skill `erp.project-financial-management.project-costing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Reviewers: ERP PPM pillar lead, product SME and FSCR QA.

## Supported Scope

Create new transfer price rules for Labor or Nonlabor using Raw Cost, Burdened Cost or External Recognized Revenue. Support Basis Only, Apply Burden Schedule and Apply Rate Schedule subject to their field and reference rules. An identical existing rule is a read-only no-op; a conflicting existing name requires a separate change request. This skill does not update, rename, end-date, reactivate or delete existing rules, create prerequisite schedules, change transfer price schedules, recalculate transactions, or write flexfield values.

Only normalized new-record input is supported. Materialize all ten native fields before packaging. Raw omitted-column, explicit-null, clearing, deletion-marker and same-name replay variants are refused. Do not use a test or existing fixture as permission to widen that boundary. Type and Basis must be explicit even though the product initializes Labor and Raw Cost. Require a supplied From Date unless the target database calendar date is independently established and disclosed; never use the workstation date as a substitute.

## Read Order and Task Validation

Read this manifest's Task Rule Execution Contract, then these task-local resources and the current compiled registry:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Defaulting](ora-resource/ora_defaulting_rules.md)
3. [Reference lookups](ora-resource/ora_reference_lookups.md)
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Rule registry](ora-resource/ora_rule_registry.json)

For a selected FSM import, consume Data Loader Task Hook's current exact-task rule plan under core/data-loader/references/task-rule-registry-execution.md. Read-only reference/export branches retain their existing owning workflows. A successful validation terminal means ready for the Data Loader preview, not approved, submitted or persisted.

## Task Rule Execution Contract

Before the start node, validate exact task/environment identity, supported
operation and inputs, current registry readiness ready without override, graph
start/terminal nodes, every reachable node/source anchor/resolver, prerequisites
and transition targets against the task's current Markdown. Reject missing,
stale, ambiguous or inconsistent facts; do not repair a graph at runtime or
invent an outcome, resolver or external route.

Start at start_node and follow only transitions for the actual declared
outcome. All comma-separated prerequisites must pass together (AND); they are
not alternatives. Evaluate applies_when before the node and retain any skipped
check with its reason. Apply these action semantics:

| Action | Required behavior |
|---|---|
| validate_input | Check operation-required fields, scope, presence/null intent and supported prepared representation. |
| resolve_dependency | Confirm each applicable prerequisite from its declared current evidence; missing or unsafe evidence follows the declared failure path. |
| reference_lookup | Use only the selected workflow's declared read-only source; apply its exact match/paging/mapping rules and retain provenance. |
| apply_default | Apply a documented default only when its condition holds and the user has not supplied a competing value; preserve existing state as required. |
| design_enforcement | Enforce the task's protection, compatibility and operation restrictions against resolved input/state. |
| error_handler | Classify and retain the failure, partial successes and safe next action; never turn missing evidence into a successful lookup. |
| execution_gate | Check the source-defined preparation handoff; it does not replace the owning executor's later exact-action approval. |
| evaluate_result | Compare the actual evidence with the source-defined expected result and preservation requirements. |
| terminal | Stop at the declared validation outcome; never infer import/deployment success from a ready plan or passed rule path. |

Retain each reached node ID, source file/heading, evidence provenance,
input/default/change facts, declared outcome, failure and skipped-check reason.
Require the selected plan's node/source/resolver facts to match the current
registry and Markdown. Return ordered per-resource ruleResults with source,
status, issues and changes to the owning workflow. Preserve blockers and
original external identities for reconciliation. A generic execution guide
does not expand this task's allowed lookups, waiver policy or write routes;
missing readiness is not waived here.

For a selected FSM import only, Data Loader owns captured-source validation,
Task Hook handoff, preview, single approval and one-attempt submission under
its published session contract. Other declared API/read/export operations keep
their existing owning workflow and approval gates. Never use a validation
terminal as approval, switch transport after failure or automatically retry an
uncertain write. Retain sanitized diagnostics and resume/reconcile the original
request through its selected route; business completion needs independent
readback of requested and preserved state.

## Native FSM Contract

Obtain the current task template and an explicitly authorized complete current-rule export through shared.setup-export.task-level-export. Bind environment, task, process identity, terminal export result and original package hashes before inspecting rows. Keep every header and the original ASM metadata. The rule CSV has this exact order:

```csv
TpRuleName,CalcMethodCode,Description,EndDateActive,MarkupCalcBaseCode,PercentageApplied,RuleTypeCode,StartDateActive,RateScheduleName,IndSchName
EXAMPLE_TP_LABOR,A,,2027/12/31,C,100,L,2027/01/01,,
```

Package PJF_TRANSFER_PRICE_RULE.csv together with the current original ASM_SETUP_CSV_METADATA.xml. Use UTF-8, correct CSV quoting and one row per unique new name. Customer dates use YYYY-MM-DD; native dates use YYYY/MM/DD. Preserve decimals without rounding, scientific notation or locale separators. Empty Description and To Date mean no optional value requested for a new record; inactive schedule columns are empty. IDs are generated/resolved by Fusion and are never customer CSV columns. Reject extra members, unknown fields, DFF fields, missing headers, duplicates and task-mismatched metadata. Do not synthesize a different package from a DAT or generic loader example.

FSM + CSV is the selected create/export route; ESS supports its process. Direct rule CRUD REST, standalone ESS import, FBDI and HDL are unselected because no same-task contract is established. Generic lookup and rate-schedule REST are read-only reference routes and do not authorize rule writes.

## Execution and Completion

1. Collect the target/project, exact new name, explicit Type and Basis, From Date, optional method/percentage/description/end date and the conditional schedule name.
2. Resolve defaults and current codes, inspect the complete current-rule baseline, and validate conditional references. For a burden reference, use the current standard schedule header dataset defined by its resolver; a project-actual schedule member is not eligible.
3. Produce a no-op or validate every new row. Construct one immutable native package and persist its intended target, values, applied defaults, baseline and durable receipt location before any submission.
4. Route imports through core.data-loader. Complete its source/API checks and Task Hook validation for the exact upload bytes. Its normal immutable-preview and approval workflow is authoritative; skill creation or an export approval is not import approval. Stop on a failed rule rather than substituting UI, direct REST or another loader.
5. After exact approval, submit those saved bytes once and retain returned IDs immediately. Use the declared status/log route when status is requested. Submission acceptance is not terminal success. On uncertainty, reconcile the original request and target state before any separately approved retry.
6. After terminal processing, perform an independently initiated current-rule data export. Exact-match every requested name once and compare type, basis, method, percentage, dates, description and both schedule names. Compare unrelated baseline rows as well. Report partial persisted rows and diagnostics separately; never assume global rollback.

The durable project record contains the request, immutable package binding, task validation, preview/approval, submission ID, terminal result, process log, independent readback and preservation findings. Refuse completion when any required receipt or field comparison is missing. Do not release downstream transfer price schedule creation until the relevant rule is independently verified.

## Simple Sandbox Happy Path

Create one uniquely named Labor rule with Raw Cost and an explicit From Date. Omit method and percentage in the normal request so the resolved Basis Only and 100 defaults appear in the preview. No rate or burden schedule is needed. Follow the same Data Loader approval route, then independently export and compare the persisted rule. Keep boundary, replay, null-presence and mixed-row tests separate. A prepared package or passed registry does not establish a successful sandbox create.

## Public Guidance

Test preparation: [unit case matrix](../../noship/tests/project-costing-base/manage-transfer-price-rules-unit-cases.md) and [offline registry tests](../../noship/tests/test_transfer_pricing_registry.py). Offline checks establish planning integrity only; live business cases remain unrun.

The common migration helper's matching, raw field-presence and replay semantics remain unverified. The approved authoring boundary permits only resolved new-record values and the read-only identical-state no-op; it does not establish exhaustive shared-source closure. Broader operations require fresh source evidence and a separately reviewed contract. Live create/import/readback testing remains outstanding.

- [Transfer price rules](https://docs.oracle.com/en/cloud/saas/project-management/26c/oapfm/transfer-price-rules.html)
- [Generic lookup reads](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html)
- [Rate schedule operations](https://docs.oracle.com/en/cloud/saas/project-management/25c/fapap/api-rate-schedules.html)
