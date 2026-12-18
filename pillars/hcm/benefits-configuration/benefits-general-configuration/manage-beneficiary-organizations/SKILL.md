---
skill_id: "hcm.benefits-configuration.benefits-general-configuration.manage-beneficiary-organizations"
name: "Manage Beneficiary Organizations Setup Task Guidance"
description: "Prepare, validate, and route beneficiary organization master setup through the Organization HDL business object; not participant beneficiary enrollment."
layer: "pillar"
pillar: "HCM"
offering: "Benefits Configuration"
functional_area: "Benefits General Configuration"
functional_area_code: "ORA_BENEFITS_GENERAL_CONFIGURATION"
task_code: "BEN_MANAGE_BENEFICIARY_ORGANIZATION"
task_name: "Manage Beneficiary Organizations"
parent_skill_id: "hcm.benefits-configuration.benefits-general-configuration"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "Organization"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "HCM benefits configuration pillar team"
version: "0.7.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "requested_operation"
  - "beneficiary_organization_values"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "validation_result"
  - "data_load_execution_result"
  - "data_load_status"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
oracle_supplied_guidance_files:
  - purpose: "Input validation"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Defaulting rules"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Design enforcement"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Reference resolution"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Failure handling"
    location: "ora-resource/ora_error_handling.md"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-beneficiary-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/benefits-configuration/benefits-general-configuration/manage-beneficiary-organizations/current/"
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
  - "Reads live Organization metadata and organization references through shared core services."
  - "Prepares local loader artifacts; uploads and initiates only the approved artifact through core.data-loader."
required_privileges:
  - "Access to selected-environment Organization metadata and required organization references."
  - "Fusion UCM upload and HCM Data Loader import/load privileges for approved execution."
---

# Manage Beneficiary Organizations Setup Task Guidance

## Shared Benefits Knowledge

For requirements, design or validation guidance, read the applicable checks in
[Benefits base practices](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/benefits-base-practices.md) and use the
[Benefits reference index](../../../../../knowledge/product-guidance/pillars/hcm/benefits-configuration/reference.md) for Oracle sources.
Select practices relevant to this task; record findings with their IDs and
supporting evidence in the task's existing output when applicable. Shared
knowledge is advisory: retain this skill's implemented scope, validation,
execution route and approval gates. Placeholder capabilities remain unsupported.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Beneficiary Organizations` under `Benefits General Configuration`.

## Setup Task Skill Contract

- task_code: `BEN_MANAGE_BENEFICIARY_ORGANIZATION`
- task_name: `Manage Beneficiary Organizations`
- parent_skill_id: `hcm.benefits-configuration.benefits-general-configuration`
- pillar: `HCM`
- offering: `Benefits Configuration`
- functional_area: `Benefits General Configuration`
- functional_area_code: `ORA_BENEFITS_GENERAL_CONFIGURATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `Organization`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Beneficiary Organizations` under `Benefits General Configuration`.

## Setup Task Metadata

- Task name: `Manage Beneficiary Organizations`
- Task code: `BEN_MANAGE_BENEFICIARY_ORGANIZATION`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `Organization`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.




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

## Loader Boolean Values

For an included attribute declared by current loader metadata as Boolean or Flag,
write true or Yes as `Y` and false or No as `N`; preserve `Y` or `N`; do not add an
omitted attribute or change REST read values. Apply this rule within the task's
declared Data Loader route, retaining task-specific input restrictions and
required defaults.

## Implementation Notes

Use the parent functional-area skill `hcm.benefits-configuration.benefits-general-configuration` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For update/inactivate operations, use the supplied HDL keys and effective-date intent. Do not perform an existing-record lookup or require application row-existence evidence before preview or handoff. Validate required keys against current loader metadata; Fusion HDL resolves the target during load.

## HDL workflow and validation

Read [the task contract](references/organization-hdl.md)
before intake, validation, preview, or submission. It owns the field checks,
conditional requirements, supplied HDL key requirements, failure classes, and recovery policy.
Use its standards resources in this order: [input validation](ora-resource/ora_input_validation.md),
[reference resolution](ora-resource/ora_reference_lookups.md),
[dependency readiness](ora-resource/ora_dependency_readiness.md),
[defaulting](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md),
and [error handling](ora-resource/ora_error_handling.md).

1. Establish operation, target environment, and task context. Collect the
   organization name, effective start date, and any other metadata-required
   organization values when no file is given. Collect either `LocationCode` and
   `LocationSetCode`, or Task Location Name and Location Set Name; request only
   missing required business values. Always apply `ClassificationName=Beneficiary Organization`
   to both applicable rows before required-field validation. Do not ask for
   `ClassificationCode`.
2. Use [core.data-loader](../../../../../core/data-loader/SKILL.md) for live
   schema validation and file preparation. Resolve reference data through
   [the shared REST client](../../../../../core/fusion-api/rest-api-client/SKILL.md),
   using live supported lookup contracts for location names. Validate the fixed
   classification name through core.data-loader. Resolve name-based locations
   through `locationsLov` at the organization effective start date with
   `REST-Framework-Version: 9`. Do not add DB access to this skill.
   For a location LOV HTTP 403, apply the nonblocking
   `unverified_forbidden` policy in reference resolution; continue independent
   checks without inventing derived values. Required source values and supplied HDL key validation remain mandatory.
3. Apply every task-contract preflight check to all rows. Return a blocked
   validation result for missing/invalid fields, missing or invalid HDL keys, unsupported
   operations, or unresolved dependencies. Use the compiled
   [task registry](ora-resource/ora_rule_registry.json) and validate its task plan
   with `build_rule_execution_plan.py` before evaluating nodes. Existing live
   metadata and reference checks remain assisted through their declared core
   services; a ready task plan alone does not prove those checks passed.
4. Before Core Data Loader handoff or preview, follow the input-only Name
   recommendation and presentation contract in design enforcement. Record Apply,
   Keep as configured, or Skip; apply only exact displayed selected values and
   revalidate them. Accept remaining displayed warnings explicitly, reusing
   acknowledgement when final evidence is unchanged. Do not query application
   records for name uniqueness or invent names or naming patterns.
5. Follow core's immutable artifact and Task Hook approval workflow. Skill
   editing, sample generation, or prior upload approval does not authorize a new
   load. Never bypass core with a direct REST write.
6. Report initiation separately from completion. If status monitoring is
   requested, use core's status and error queries until terminal status or the
   task-contract observation deadline. Preserve partial successes.

The catalog's FSM CSV support flag is not a ban on core's metadata-validated
spreadsheet-to-HDL conversion. Do not claim FSM export/import support from a
successful native HDL load. Native `Organization` source uses only the
`Organization` and `OrgUnitClassification` sections; exclude `OrgInformation`
from every generated DAT file. Use YYYY/MM/DD dates.

## Failure handling and execution boundaries

Use the task contract's **Preflight and validation results** and **Error handling
and bounded recovery** sections for input validation, metadata, authentication,
authorization, transport, API, timeout, process failure, persistence, and approval
errors. Stop before upload on a blocking check. Do not retry uncertain writes or
roll back successful rows automatically. Corrected submissions need new validation
and approval. Core's documented authentication and protocol-level retries remain
authoritative.

Keep source records, secrets, and test-environment data out of tracked files.
For delegated Data Loader operations, core's report and persistence policies take
precedence over the generated planning-artifact defaults above; do not create
extra run records or token logs for a loader-only operation.

## Verification and review

- Run [offline contract tests](tests/test_beneficiary_organization_contract.py).
- Exercise [workflow scenarios](tests/beneficiary-organization-scenarios.md) with
  synthetic inputs and mocked results; these scenarios are manual, not automated
  proof of live validation.
- Organization and trust create-oriented MERGE smoke tests have succeeded.
  Update, end-date, delete, and negative live tests remain unverified.
- Reviewers: Benefits Pillar Lead/SME and FSCR A-Team/core reviewer; QA review
  for workflow changes. A fresh live upload requires separate authorization.
