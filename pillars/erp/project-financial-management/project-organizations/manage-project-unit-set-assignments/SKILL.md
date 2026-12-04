---
skill_id: "erp.project-financial-management.project-organizations.manage-project-unit-set-assignments"
name: "Manage Project Unit Set Assignments Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Unit Set Assignments under the Project Organizations functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Organizations"
functional_area_code: "ORA_PJF_PROJ_ORG"
task_code: "PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS"
task_name: "Manage Project Unit Set Assignments"
parent_skill_id: "erp.project-financial-management.project-organizations"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.3.5"
inputs:
  - "target_environment_and_operation"
  - "project_unit_code_or_exact_project_unit_name"
  - "requested_set_codes_and_optional_expected_current_values"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "preparation_evidence_bundle"
outputs:
  - "verified_assignments_or_immutable_import_preview"
  - "independent_assignment_verification_result"
  - "original_native_input_package"
  - "preparation_rule_trace"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/current/"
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
  - "Reads project-unit, option, assignment and set evidence through declared services."
  - "Prepares task-scoped FSM packages and project records."
  - "Creates a new original native input ZIP inside the selected project through the declared offline preparation adapter."
  - "Routes an approved assignment import through core.data-loader."
required_privileges:
  - "Access to the selected setup tasks and reference reads in the target environment."
  - "Setup-data import privileges only for separately approved execution."
---

# Manage Project Unit Set Assignments Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Unit Set Assignments` under `Project Organizations`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS`
- task_name: `Manage Project Unit Set Assignments`
- parent_skill_id: `erp.project-financial-management.project-organizations`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Organizations`
- functional_area_code: `ORA_PJF_PROJ_ORG`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Unit Set Assignments` under `Project Organizations`.

## Setup Task Metadata

- Task name: `Manage Project Unit Set Assignments`
- Task code: `PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS`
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
- Functional area / Setup Object: `Project Organizations`
- Setup task name: `Manage Project Unit Set Assignments`
- Setup task code: `PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS`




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

Use the parent functional-area skill `erp.project-financial-management.project-organizations` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Boundary and Read Order

Manage the Project Definition and Project Transaction Types reference data set assignments for one currently effective, active project unit. Supported requests are read, validate, update, export and import; initialize a confirmed-missing assignment during update/import. Do not create project units or sets, change the project-unit default, delete assignments, copy another unit's assignments, or change unrelated options.

Read this manifest's Task Rule Execution Contract, then the current compiled registry and each reached node's owning resource: ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md under ora-resource/. For a selected FSM import, consume Data Loader Task Hook's current exact-task rule plan under core/data-loader/references/task-rule-registry-execution.md. Read-only REST/export branches retain their existing owning workflows without a Data Loader prerequisite. A planned registry validates preparation; it never executes or authorizes an import.

## Runtime Workflow

1. Select the implementation project, exact environment and this task's active Run Book under core.runbook. Before acquiring any source, invoke the local `scripts/begin_request.py --project-root project/<project_id>` bootstrap as described in [native preparation](references/native-preparation.md). Carry its returned run ID, start time, business date, target and caller-owned correlation tag unchanged into the evidence bundle and receipts. The tag is not authentication proof; the host separately establishes the authenticated context through the declared services. Validate the input contract and acquire fresh authoritative task and prerequisite exports through shared.setup-export.task-level-export. The host performs these declared service handoffs; the Run Book is not itself an export or transformation command. Record exact request provenance and completed process/log receipts before supplying original artifacts to the lookup node. Obtain a current same-task template for a change. An update request selects populated setup-data exports as a required workflow dependency; template-only export is not a baseline.
2. Resolve an exact Project Unit Code or exact Project Unit Name against the complete active/effective joined organization, information and classification evidence. A name-only request must identify exactly one portable unit; obtain its stored business code and native identifier from that evidence, never by text inference. If both code and name are supplied they must agree; an explicitly invalid code is not silently ignored. Read both assignments, the default set and requested set membership through the declared resolvers. Project Unit Code is the project-unit information code, not the generated organization code.
3. Run the task graph without a readiness override. Preserve omitted existing assignments. Propose a verified project-unit default only for a missing assignment without a supplied valid set. Compare optional expected current values and detect a verified no-op before package preparation.
4. For a change, invoke the declared `scripts/prepare_assignments.py` adapter under [native preparation](references/native-preparation.md). Supply the business request and fresh original evidence references; the adapter independently joins identity/reference evidence, applies defaults/guards, and preserves the current template's metadata and header order. Acquire the full options export as the before-state for default preservation. Create one new original native input ZIP inside the selected project, then hand that exact original file to core.data-loader using the active Run Book task context. Apply shared.validation.setup-data-validator and shared.validation.reference-data-validator and the owning Data Loader Task Hook checks. A dry-run, local trace or `ORIGINAL_INPUT_PREPARED` is not approval or execution.
5. Show target, unit code/name/identifier, both current/proposed assignments, applied defaults and the immutable package checksum. Use core.data-loader/core.runbook's authoritative Task Hook approval workflow. A change to target, identity, current state, proposed values or package invalidates approval. Re-read current assignments at the execution gate and stop on any mismatch.
6. After exact approval, submit once through core.data-loader in FSM mode. Persist the artifact hash, returned process/request identity and result before polling or any next action. On uncertain acceptance or partial failure, stop and reconcile through fresh reads; never replay or switch transport automatically.
7. Require terminal process success and an independent fresh task export plus assignment GET. Verify both Set Codes and Set IDs, unit identity, the preserved assignment, unchanged project-unit default and all other baseline assignments. Only then report completed and release downstream setup dependencies. An accepted request or prepared package is insufficient.

Read and export requests return verified current state without preparing a mutation. A validate or update request whose two final values already exist returns ALREADY_CONFIGURED with no write. A missing row is a proposed create requiring the same exact approval as an update.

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

## Native Package Contract

The package contains ASM_SETUP_CSV_METADATA.xml and PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT.csv for business object PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT. The current CSV columns are SetCode, Name, VisibleGroupName, ReferenceGroupName; preserve the downloaded template's exact order and quoting. Name is the verified organization name, not the Project Unit Code. ReferenceGroupName is PJF_DEFINITION or PJF_TRANSACTION_TYPES, with VisibleGroupName Project Definition or Project Transaction Types respectively. SetCode is the exact canonical code. Internal SetId and determinant identifiers are resolved by the service; do not add them to the portable CSV.

Require exactly one row for each of the two reference groups under the selected unit. Include the preserved assignment unchanged. Reject unexpected members/columns, duplicate keys, another unit, blank/null values, or mismatched labels. Retain the runtime metadata's exact task, business-object and PU scope association; regenerate a package through `scripts/prepare_assignments.py` rather than borrowing another task's metadata. UTF-8, quoted CSV and native XML metadata are the selected representation.

Synthetic business rows, to be inserted into the current template by the declared preparation workflow:

```csv
"SetCode","Name","VisibleGroupName","ReferenceGroupName"
"COMMON","Consulting US Project Unit","Project Definition","PJF_DEFINITION"
"US_PROJECT_TXN","Consulting US Project Unit","Project Transaction Types","PJF_TRANSACTION_TYPES"
```

FSM and CSV are one setup-data route. REST GET is used for reference verification and independent readback through core.fusion-api.rest-api-client; direct REST writes are outside this skill's selected contract. ESS is only the FSM background execution stage, with no standalone task job. FBDI and HDL are outside the task contract. Do not substitute another route after a failure.

## Completion Result

Return task code/name, status, operation, target, unit code/name/identifier, both reference groups with Set Code and Set ID, created/updated/no-op disposition, defaults, checksum, process/request ID, errors and safe resume stage. Local preparation reports PREPARATION_VALIDATED or ORIGINAL_INPUT_PREPARED; only the owning validated Data Loader session can reach its approval preview, and only independently verified execution returns completed. Preserve verified partial outcomes without claiming atomic rollback or resubmitting the whole package.

For a missing owning default or stale expected-current guard, surface the producer's `recommended_action` verbatim to the user. Do not automatically change a default or guard, infer renewed intent, or perform a write; a new request uses fresh workflow evidence.

## Declared Native Preparation Adapter

Use [native-preparation.md](references/native-preparation.md) for the evidence bundle,
receipt provenance, dry-run, original-file handoff and controlled-test boundary.
The producer is offline and performs no Fusion request. It accepts only this
task's reviewed graph and exact resource/registry bytes recorded in
`ora-resource/ora_preparation_source_integrity.json`. It verifies task identity,
source integrity, readiness and supported transitions before evaluating rules.
It does not compile arbitrary resource edits at runtime. A task maintainer must
review and recompile changed rules through the existing authoring workflow,
refresh the task-local integrity record, and run the task tests before release.
The integrity record detects drift; it is not authentication or execution approval.
Its trace records the checks actually reached; it does not replace evaluation of
Data Loader's captured source or the Task Hook's ordered resource results.
Use `--result-output` with the selected project root to retain that original
pre-session result and trace directly; do not reconstruct a missing past trace.

`PREPARATION_VALIDATED` is a local dry-run; `ORIGINAL_INPUT_PREPARED` identifies a
new original source file. Neither means `READY_FOR_APPROVAL` in a Data Loader
session. Verified read/no-op returns no candidate ZIP. Keep the original source
and its permitted provenance separate from Data Loader's memory-only captured
records, mappings, preview, approval and generated submission payloads.

## Minimal Happy Path

Resolve one existing sandbox project unit and a valid different Project Definition set. Request that one change and omit Project Transaction Types so its current value is preserved. Follow the normal Run Book, preview, checksum-bound approval, one FSM import and independent verification of both assignments. Authoring prepares the candidate; its live update/readback remains not run until the runtime flow executes.

## Public Guidance

- [Current Project Management documentation](https://docs.oracle.com/en/cloud/saas/project-management/)
- [26D Common Features endpoint index](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/rest-endpoints.html)
- [26C Project Unit Components](https://docs.oracle.com/en/cloud/saas/project-management/26c/oapfm/project-unit-components.html)
- [26C project-unit assignment GET](https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidassignmentsprojectunit-get.html)

The current public landing pages were verified as 26D on 5 November 2026. The
26D endpoint index confirms the declared collection GET. Its detailed project-unit
pages and the 26D Project Unit Components topic were not retrievable through the
documentation tool; the explicitly older 26C topics supply those details. Recheck
the latest release when that access gap clears. This does not select REST writes
or replace current target/template verification.
