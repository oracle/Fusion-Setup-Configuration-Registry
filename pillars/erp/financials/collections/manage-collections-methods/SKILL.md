---
skill_id: "erp.financials.collections.manage-collections-methods"
name: "Manage Collections Methods Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Collections Methods under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "ORA_IEX_MANAGE_COLLECTIONS_METHODS"
task_name: "Manage Collections Methods"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-collections-methods/current/"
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
  - "Prepares task designs and offline FSM artifacts through the active project workflow."
  - "Delegates approved Fusion setup updates to core.data-loader; this task performs no direct network mutation."
  - "Writes project validation, export, decision and run evidence through the declared workspace services."
required_privileges:
  - "Read the authenticated account through the selected selfDetails Core REST route, plus privileges required by the selected FSM export/import operation."
---

# Manage Collections Methods Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Collections Methods` under `Collections`.

## Setup Task Skill Contract

- task_code: `ORA_IEX_MANAGE_COLLECTIONS_METHODS`
- task_name: `Manage Collections Methods`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Collections Methods` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Collections Methods`
- Task code: `ORA_IEX_MANAGE_COLLECTIONS_METHODS`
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
- Setup task name: `Manage Collections Methods`
- Setup task code: `ORA_IEX_MANAGE_COLLECTIONS_METHODS`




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


## Task resource read order and execution boundary

Begin implementation execution with router/implementation-router/SKILL.md and the active project Run Book. Read the six ora-resource files in this order: ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md, ora_error_handling.md. Load the compiled rule plan and source anchors before evaluating rules. Run Book owns input collection and orchestration; Data Loader owns package processing, immutable preview, approval, upload and writes.

This domain wrapper owns only four questionnaire codes per explicit SetCode: IEX_COLLECTIONS_METHOD, IEX_STRATEGY_DEFAULT_TEMPLATE, IEX_STRY_DEFAULT_RESOURCE and IEX_STRY_GRACE_PERIOD. They share IEX_APP_PREFERENCE.csv with Preferences. Preserve all other rows and unrequested business fields; never replace the shared row family or impose a Methods enum on the full carrier column. Source-backed create/update support is distinct from live qualification. Deletion, rename, blank clearing and adding a treatment engine are unqualified.

For changed method/default references, evaluate only the applicable target evidence. A missing optional public endpoint is not a global framework blocker; it also is not an invented resolver or successful lookup. Preserve unchanged values from the fresh same-target export. Missing target proof blocks that requested reference change. A grace-only update does not require resolving unchanged strategy/collector values again.

## Maintenance 26.10 governed handoff

Use the active Run Book and current core.data-loader contract. Its persisted-artifact Task Hook path is authoritative on this maintenance branch. After Core prepares the exact final immutable artifact, invoke the declared task-hook data-load route for the exact task context, task name and positive sequence. Read and evaluate every returned rule and execution guide; a ready registry is not a validation pass.

Use Core Task Hook build-data-load-preview, candidate-specific approval, approve-data-load-preview and verify-approved-data-load-archive in their declared order. Pass the returned, archive-verified taskValidationEnvelope unchanged through Core's declared input. Never construct or edit approvals/envelopes, call Task Validator directly from the loader workflow, submit a task adapter directly to Fusion, or substitute another branch's authentication/session contract. Changed design, archive, target or Run Book binding requires fresh validation and applicable approval. Stop on uncertain outcome; recover through status and fresh export rather than resubmission.

After terminal processing, perform a fresh exact-task export through shared.setup-export.task-level-export and reconcile requested owned values, every unrequested field, all other Methods sets, and all Preferences rows. Keep upload acceptance, Fusion completion, persisted state, restoration and Run Book progress separate. Restoration is a new governed baseline-derived update; unsupported cleanup stays visible.

## Release and review status

Source/package evidence includes 11.13.27.01.0, while this skill targets the approved maintenance branch. Public references were verified at 26D. Refresh target evidence and record release applicability before each live qualification. No persisted-state qualification is claimed by static generation. Domain owner/reviewer review, native audit and hash-bound campaign outcomes remain required before contribution readiness.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_APP_PREFERENCE::QuestionnaireCode, IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue, IEX_APP_PREFERENCE::SetCode -->
<!-- fscr-update-fields: IEX_APP_PREFERENCE::QuestionnaireNumberValue, IEX_APP_PREFERENCE::QuestionnaireVarcharValue -->

## Source-Backed Task Behavior

- Own only IEX_COLLECTIONS_METHOD, IEX_STRATEGY_DEFAULT_TEMPLATE, IEX_STRY_DEFAULT_RESOURCE and IEX_STRY_GRACE_PERIOD for an explicit SetCode; preserve all Preferences and unrequested rows and fields. Sources: SRC-CODE-QUESTIONNAIREITEMVO-XML, SRC-CODE-STRATEGYWORKITEMAMIMPL-JAVA.
- Use QuestionnaireCode plus SetCode as the portable business key; resolve SetCode through the import hook, and preserve the genuine template header and node metadata. Sources: SRC-CODE-SETUPBUSINESSOBJECTSD-XML, SRC-CODE-PREFERENCESERVICEAMIMPL-JAVA, SRC-FSM-TEMPLATE-20261119.
- Support source-backed create and update only for the declared Methods fields and their question-specific typed slots; require exactly one nonempty value. Deletion, key renaming and blank clearing remain unqualified. Sources: SRC-CODE-IEXQUESTIONNAIREITEMEOIMPL-JAVA, SRC-CODE-PREFERENCESERVICEAMIMPL-JAVA.
- Require grace period to be a nonnegative integer before preview; this Methods UI rule is not enforced by the shared import numeric validator. Sources: SRC-CODE-STRATEGYWORKITEMAMIMPL-JAVA, SRC-CODE-IEXQUESTIONNAIREITEMEOIMPL-JAVA.
- Require reviewed target-bound evidence for changed method, default strategy or default collector; require an active collector. Preserve unchanged references without unrelated re-resolution. Never impose a Methods enum on the shared varchar carrier or infer new engine support from a lookup value. Sources: SRC-CODE-QUESTIONNAIRESUMMARYVO-XML, SRC-CODE-IEXLOOKUPTYPESD-XML.
- Do not invent create defaults; strategy/grace creation requires STRATEGIES context, while collector is independently optional. Audit values remain server managed. Sources: SRC-CODE-STRATEGYWORKITEMAMIMPL-JAVA, SRC-CODE-IEXQUESTIONNAIREITEMVO-XML, SRC-CODE-IEXQUESTIONNAIREITEMEO-XML.
- Route live writes through the active Run Book and Data Loader, then obtain a fresh exact-task export to verify requested state and shared-row preservation. Static source evidence and offline tests do not establish live qualification.


## Methods-owned consumer guards

After the canonical router and active Run Book select this task, read and follow
[guarded execution](references/guarded-execution.md) before offline preparation or
a task export, validation, import or status request. Use the Methods-owned guarded
entry points for those operations. Core and Shared retain their native execution,
approval, integrity and recovery contracts; do not replace or bypass them.

The acting account must be verified for the exact token and selected environment,
including replacement tokens, before task business requests. Project outputs use
fresh private directories with held identity checks. These are consumer-side
preconditions, not authentication, token-cache or transport implementations.
They add no extra human approval and do not qualify a live route by themselves.
