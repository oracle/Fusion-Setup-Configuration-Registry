---
skill_id: "erp.financials.collections.manage-aging-methods"
name: "Manage Aging Methods Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Aging Methods under the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
task_code: "IEX_MANAGE_AGING_METHODS"
task_name: "Manage Aging Methods"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-aging-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/manage-aging-methods/current/"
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

# Manage Aging Methods Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Aging Methods` under `Collections`.

## Setup Task Skill Contract

- task_code: `IEX_MANAGE_AGING_METHODS`
- task_name: `Manage Aging Methods`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Aging Methods` under `Collections`.

## Setup Task Metadata

- Task name: `Manage Aging Methods`
- Task code: `IEX_MANAGE_AGING_METHODS`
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
- Setup task name: `Manage Aging Methods`
- Setup task code: `IEX_MANAGE_AGING_METHODS`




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

## Aging Method Domain Workflow

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md, then the compiled ora_rule_registry.json for this exact task. The rule execution plan must disclose incomplete readiness.

Create/update operate on the AR aging object owned by the IEX task: header identity BucketName plus SetCode, ordered line identity adds BucketSequenceNum, and translation identity adds Language. Keep each child with its exact parent. No portable numeric surrogate, implicit scope, rename, move, resequence, deletion or end-date support is inferred. Match updates against a fresh exact-task export and preserve omitted fields, children, translations and unrelated methods. Audit history is service-owned.

Support for create/update at the import-hook level does not qualify every exposed field. Evidence-unresolved business values stay unresolved and use only the active governed application-validation choice where eligible; keys, audit history and proven invalid designs remain protected. Translation/flexfield configuration and reference-set privileges require target evidence.

Run Book owns business-design orchestration; core.data-loader owns payload preparation, immutable execution preview and approval. This skill and its offline adapter do not submit changes. Use the active core approval contract without additional developer-test keywords. After terminal success, export/read back the header and every line/translation and reconcile requested and preserved values. Verify boundary-day invoice results and the dependent report method before business acceptance.

Source boundaries: same-task FSM metadata and template; AgingServiceAMImpl Migrator import/export; service header/line/translation VOs and EOs; SetupBusinessObjectSD/SetupBOReferenceAttributeSD; Oracle Financials 26D aging/report guidance. The current evidence pod is 27A; 26.10 compatibility, configured resolver values and per-field acceptance/default/omission behavior remain unqualified. Do not report a live pass from catalog enablement, export success or static checks.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IEX_AGING_BUCKET_LINE::BucketSequenceNum, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE::AttributeCategory, IEX_AGING_BUCKET_LINE::Attribute1, IEX_AGING_BUCKET_LINE::Attribute2, IEX_AGING_BUCKET_LINE::Attribute3, IEX_AGING_BUCKET_LINE::Attribute4, IEX_AGING_BUCKET_LINE::Attribute5, IEX_AGING_BUCKET_LINE::Attribute6, IEX_AGING_BUCKET_LINE::Attribute7, IEX_AGING_BUCKET_LINE::Attribute8, IEX_AGING_BUCKET_LINE::Attribute9, IEX_AGING_BUCKET_LINE::Attribute10, IEX_AGING_BUCKET_LINE::Attribute11, IEX_AGING_BUCKET_LINE::Attribute12, IEX_AGING_BUCKET_LINE::Attribute13, IEX_AGING_BUCKET_LINE::Attribute14, IEX_AGING_BUCKET_LINE::Attribute15, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading1, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::Language, IEX_AGING_BUCKET_LINE_TRANSLATION::SourceLang, IEX_AGING_BUCKET::BucketName, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET::AgingType, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::AttributeCategory, IEX_AGING_BUCKET::Attribute1, IEX_AGING_BUCKET::Attribute2, IEX_AGING_BUCKET::Attribute3, IEX_AGING_BUCKET::Attribute4, IEX_AGING_BUCKET::Attribute5, IEX_AGING_BUCKET::Attribute6, IEX_AGING_BUCKET::Attribute7, IEX_AGING_BUCKET::Attribute8, IEX_AGING_BUCKET::Attribute9, IEX_AGING_BUCKET::Attribute10, IEX_AGING_BUCKET::Attribute11, IEX_AGING_BUCKET::Attribute12, IEX_AGING_BUCKET::Attribute13, IEX_AGING_BUCKET::Attribute14, IEX_AGING_BUCKET::Attribute15, IEX_AGING_BUCKET::SetCode, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET_LINE.BucketSequenceNum -->
<!-- fscr-update-fields: IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE::AttributeCategory, IEX_AGING_BUCKET_LINE::Attribute1, IEX_AGING_BUCKET_LINE::Attribute2, IEX_AGING_BUCKET_LINE::Attribute3, IEX_AGING_BUCKET_LINE::Attribute4, IEX_AGING_BUCKET_LINE::Attribute5, IEX_AGING_BUCKET_LINE::Attribute6, IEX_AGING_BUCKET_LINE::Attribute7, IEX_AGING_BUCKET_LINE::Attribute8, IEX_AGING_BUCKET_LINE::Attribute9, IEX_AGING_BUCKET_LINE::Attribute10, IEX_AGING_BUCKET_LINE::Attribute11, IEX_AGING_BUCKET_LINE::Attribute12, IEX_AGING_BUCKET_LINE::Attribute13, IEX_AGING_BUCKET_LINE::Attribute14, IEX_AGING_BUCKET_LINE::Attribute15, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading1, IEX_AGING_BUCKET_LINE_TRANSLATION::ReportHeading2, IEX_AGING_BUCKET_LINE_TRANSLATION::SourceLang, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::AttributeCategory, IEX_AGING_BUCKET::Attribute1, IEX_AGING_BUCKET::Attribute2, IEX_AGING_BUCKET::Attribute3, IEX_AGING_BUCKET::Attribute4, IEX_AGING_BUCKET::Attribute5, IEX_AGING_BUCKET::Attribute6, IEX_AGING_BUCKET::Attribute7, IEX_AGING_BUCKET::Attribute8, IEX_AGING_BUCKET::Attribute9, IEX_AGING_BUCKET::Attribute10, IEX_AGING_BUCKET::Attribute11, IEX_AGING_BUCKET::Attribute12, IEX_AGING_BUCKET::Attribute13, IEX_AGING_BUCKET::Attribute14, IEX_AGING_BUCKET::Attribute15 -->


## Authenticated acting account for live handoffs

Read [Aging account and project-output boundaries](references/guarded-execution.md) before any business read, task export, native Loader preflight, submission or status request. The workflow supplies its selected expected username; do not infer it from token claims or configuration. Route the public Shared exporter and Core Data Loader through the task-owned guarded entry points documented there. They verify the exact token actor through the public Core REST client before business requests, bind the native preflight actor, and repeat the check on replacement tokens. Missing, ambiguous, changed or unauthorized identity stops the operation; no fallback, duplicate approval or automatic write retry. Core retains authentication, cache, HTTP, native validation and immutable approval; Shared retains export/poll/download. The offline FSM adapter remains network-free. No global Core guarantee is inferred from these consumer checks.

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

These guards do not enable a blocked operation, qualify unresolved fields or
dependencies, bypass native validation, add a retry or authorize an import.
Core retains the token cache: effective-user cache binding remains a separate,
open dependency qualification. No global Core cache guarantee is inferred.
