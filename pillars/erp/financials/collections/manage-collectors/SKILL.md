---
skill_id: "erp.financials.collections.manage-collectors"
name: "Manage Collectors Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collectors under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_COLLECTORS"
task_name: "Manage Collectors"
parent_skill_id: "erp.financials.collections"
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
  - "erp.financials.collections"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collectors/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collectors/current/"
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

# Manage Collectors Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collectors` under `Collections`.

## Setup Task Skill Contract

- task_code: `IEX_MANAGE_COLLECTORS`
- task_name: `Manage Collectors`
- parent_skill_id: `erp.financials.collections`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Collections`
- functional_area_code: `FIN_COLLECTIONS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collectors` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collectors`
- Task code: `IEX_MANAGE_COLLECTORS`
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

- Offering: `Financials`
- Functional area / Setup Object: `Collections`
- Setup task name: `Manage Collectors`
- Setup task code: `IEX_MANAGE_COLLECTORS`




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

Use the parent functional-area skill `erp.financials.collections` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-backed operations

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_COLLECTOR::Alias, IEX_COLLECTOR::Description, IEX_COLLECTOR::ResourceType, IEX_COLLECTOR::InactiveDate, IEX_COLLECTOR::Name, IEX_COLLECTOR::Status, IEX_COLLECTOR::TelephoneNumber, IEX_COLLECTOR::SetCode, IEX_COLLECTOR::OrganizationName, IEX_COLLECTOR::EffectiveStartDate, IEX_COLLECTOR::EffectiveEndDate, IEX_COLLECTOR::ClassificationCode, IEX_COLLECTOR::EmailAddress -->
<!-- fscr-update-fields: IEX_COLLECTOR::Alias, IEX_COLLECTOR::Description, IEX_COLLECTOR::ResourceType, IEX_COLLECTOR::InactiveDate, IEX_COLLECTOR::Status, IEX_COLLECTOR::TelephoneNumber, IEX_COLLECTOR::OrganizationName, IEX_COLLECTOR::EffectiveStartDate, IEX_COLLECTOR::EffectiveEndDate, IEX_COLLECTOR::ClassificationCode, IEX_COLLECTOR::EmailAddress -->

Create and update use Name plus SetCode as the portable identity. Guard business intent before packaging because native import remaps existing alternate keys and allocates missing primary keys. No physical-delete contract is offered. Read-only native reference fields are business inputs only where the import hook consumes them; they do not authorize changes to HCM objects.

## Task resource read order

Read ora-resource/ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md, and ora_error_handling.md. Load the current core resource task-node execution guide and validate the compiled registry before a routed handoff. Unresolved registry readiness is a blocker, not permission for direct calls.

## Boundaries

DFF authoring and SysEffectiveDate business overrides are outside the current reviewed task contract; reject those requested changes while preserving existing unrequested values. Inactive-date validation and target-specific reference evidence remain conditional. Internal FND set criteria and deployed helper equivalence are unverified. Do not infer case folding, reference values, maximum volume, defaults or cleanup. All writes belong to the active Run Book/Data Loader workflow. The offline runtime builds and checks packages; it is not an import client.

## Source-Backed Task Behavior

- Identify collectors by Name plus SetCode, resolved natively to SetId. Reject duplicate create and missing or ambiguous update targets before packaging; do not rename or move keys. COL-CODE-EO-01, COL-CODE-AMIMPL-01, COL-FRAMEWORK-MIGRATOR-01.
- Require explicit collector type and enabled intent for create. Do not apply the UI Status A default to FSM import, whose entity default is I. COL-CODE-EO-01, COL-CODE-ACTUAL-UIVO-01, COL-CODE-VO-01.
- For Employee collectors resolve existing persons through EmailAddress; for Group collectors require the existing organization name/date/classification tuple. No prerequisite master-data creation is offered. COL-CODE-AMIMPL-01, COL-CODE-EMAIL-01, COL-CODE-ORG-01.
- Preserve unrequested fields and unrelated baseline rows; reject service-owned audit and derived business overrides. Exact exported template owns CSV headers and row widths. COL-CODE-VO-01 and same-task template/current export evidence.
- Reject requested DFF and SysEffectiveDate changes in the current task scope; no fabricated segment names or blanket prohibition on unrelated fields. COL-CODE-EO-01, COL-CODE-VO-01.
- InactiveDate and disable behavior remain subject to native validation. Do not copy UI-only date side effects or claim physical deletion or proven cleanup. COL-CODE-EOIMPL-01, COL-CODE-UIROW-01.
- Preflight mixed and bulk input together. Native XML handling records per-row errors and does not establish whole-batch atomic persistence or a maximum request volume. COL-CODE-AMIMPL-01, COL-FRAMEWORK-MIGRATOR-01.
- All live writes require the active Run Book/Data Loader route and approvals, followed by terminal outcome and fresh-export reconciliation. Unknown outcome never permits automatic resubmission. Missing lookup contracts remain visible blockers.

## Manual employee prerequisite handoff

If no supported HCM producer skill is available, mark employee prerequisite preparation as Manual and hand it to the implementer or HCM administrator through the approved owning process. Reuse an existing employee/person when suitable. A user account alone does not establish the required employee/person reference; this skill does not create or change either.

Follow ora_dependency_readiness.md for the handoff and resume criteria. Producer-skill availability and ownership are a separate coordination follow-up, not a prerequisite to delivering this consumer skill. Manual preparation does not waive missing or ambiguous employee evidence, native reference matching, approval gates, terminal import verification or fresh-export reconciliation.

## Existing framework integration

Use the existing Task Hook and Task Validator resource-evaluation, preview and approval interfaces selected by the Run Book/Data Loader workflow. Evaluate the six task-local resources in the compiled graph. A resource result covers only its stated local policy; it is not proof of a successful HCM lookup or import. Report unresolved business input as blocked and seek correction before candidate generation. Disclose native application-validation boundaries through ordinary informational preview issues. No custom request-context, nativeResolution or maintenance-specific qualification host is a task prerequisite.

Optional DFF handling follows the existing conditional-evidence pattern: it is an explicit unsupported requested-field boundary for this task version, not a placeholder executable lookup that blocks all requests. The compiled graph describes available validation steps; readiness of that graph does not establish business-input readiness or live qualification.

## Required Collections consumer boundary

The Collections parent supplies the task-bound consumer helpers in
`../scripts/consumer_security.py` and `../scripts/consumer_security_support/`.
Ship/install that declared parent dependency with this task; missing or linked
helpers stop the workflow. This is consumer policy, not an authentication,
transport, package-processing or approval service.

For the selected existing project, use `scripts/guarded_fsm_adapter.py
--project-id <project_id> -- <normal offline adapter arguments>` for manifest,
normalize, build, validate, determinism, rollback and reconcile. The underlying
`fsm_task_adapter.py` remains the unchanged business/package implementation,
not the workflow entry point. Explicit source files may be external but must be
canonical single-link regular files. Outputs stay in fresh pinned directories
under that project's artifacts/exports; retain the returned guarded artifact
paths. Unsupported safe-directory platforms stop without fallback.

After the normal router/Run Book selection and approvals, use
`scripts/guarded_task_export.py --task-code IEX_MANAGE_COLLECTORS --project-id <project_id>
--expected-username <selected-account> <normal Shared export arguments>` and
`scripts/guarded_data_loader.py --task-code IEX_MANAGE_COLLECTORS --project-id <project_id>
--expected-username <selected-account> <native-command> -- <native arguments>`.
The native commands are validate_data_load_file, upload_and_initiate and
get_data_load_info. No tokens are accepted on the CLI. Every in-memory token,
including refreshes, must resolve through the public Core identity boundary to
the selected account before protected business calls. Native preflight and
Task Hook approval still bind the exact artifact, task, actor and target.
Do not call the unrestricted exporter/loader as a fallback.

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
