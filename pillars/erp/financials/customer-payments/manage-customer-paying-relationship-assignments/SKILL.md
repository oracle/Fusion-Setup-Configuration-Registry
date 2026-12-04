---
skill_id: "erp.financials.customer-payments.manage-customer-paying-relationship-assignments"
name: "Manage Customer Paying Relationship Assignments Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Customer Paying Relationship Assignments under the Customer Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_CUSTOMER_PAYING_RELATIONSHIP_ASSIGNMENTS"
task_name: "Manage Customer Paying Relationship Assignments"
parent_skill_id: "erp.financials.customer-payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-customer-paying-relationship-assignments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-customer-paying-relationship-assignments/current/"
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
    - "26.10 authoring target; runtime compatibility unqualified against observed 27A package"
side_effects: []
required_privileges: []
---

# Manage Customer Paying Relationship Assignments Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Customer Paying Relationship Assignments` under `Customer Payments`.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_CUSTOMER_PAYING_RELATIONSHIP_ASSIGNMENTS`
- task_name: `Manage Customer Paying Relationship Assignments`
- parent_skill_id: `erp.financials.customer-payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customer Payments`
- functional_area_code: `ORA_FIN_CUSTOMER_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Customer Paying Relationship Assignments` under `Customer Payments`.

## Setup Task Metadata

- Task name: `Manage Customer Paying Relationship Assignments`
- Task code: `AR_MANAGE_CUSTOMER_PAYING_RELATIONSHIP_ASSIGNMENTS`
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
- Functional area / Setup Object: `Customer Payments`
- Setup task name: `Manage Customer Paying Relationship Assignments`
- Setup task code: `AR_MANAGE_CUSTOMER_PAYING_RELATIONSHIP_ASSIGNMENTS`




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

Use the parent functional-area skill `erp.financials.customer-payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Paying Relationship Assignment Scope

Use this task for the paying function assigned to a customer hierarchy type in Receivables. PayAny permits payment across hierarchy members; PayBelow permits payment for self and descendants. This task assigns the function to a hierarchy type; customer-account relationships and individual customer hierarchy membership are separate setup work.

Ask for the requested create or update, exact hierarchy type, paying function, effective dates and status intent. Resolve the displayed choice to its exact package code using [reference lookups](ora-resource/ora_reference_lookups.md). Do not select an existing exported assignment as the business target without the user's selection.

<!-- fscr-supported-operations: create,update -->
<!-- fscr-create-fields: AR_PAY_REL_ASSIGNMENTS::AssignmentType,AR_PAY_REL_ASSIGNMENTS::EndDateActive,AR_PAY_REL_ASSIGNMENTS::StartDateActive,AR_PAY_REL_ASSIGNMENTS::Status,AR_PAY_REL_ASSIGNMENTS::TreeStructureCode -->
<!-- fscr-update-fields: AR_PAY_REL_ASSIGNMENTS::EndDateActive,AR_PAY_REL_ASSIGNMENTS::StartDateActive,AR_PAY_REL_ASSIGNMENTS::Status -->

The assignment identity is AssignmentType + TreeStructureCode, established by the entity's AltKey and import primary-key resolution. Both components identify an update target and remain unchanged in an ordinary update. No old-key/new-key rename or physical CSV-delete mechanism is qualified. End-dating is an update, not physical removal.

For create, obtain explicit AssignmentType, TreeStructureCode, StartDateActive and Status; EndDateActive is optional. The service entity initializes new rows with the database current date and A, but omission/blank handling through the CSV helper remains unqualified. Do not silently insert a client date or status default. Validate the combined requested and preserved dates: a nonblank end must be on or after start, including equality. Preserve unrequested Status; the UI's date-triggered status recalculation is not established for the import service.

CreatedBy, CreationDate, LastUpdateLogin, LastUpdateDate and LastUpdatedBy are service-managed history fields, never user-authored inputs. CreatedByModule has an ordinary setter and is not an audit field. Its business ownership and AttributeCategory/Attribute1–15 meanings and value semantics remain unresolved. Preserve those existing values. For a requested unresolved business-field update, describe the exact uncertainty and apply all known validations, then follow the governed application-validation choice supported by the active workflow. An absent allowlist entry alone is not a product prohibition. Keys, audit fields, malformed values and missing authority cannot use that choice. Unresolved create-field inputs require a reviewed contract before packaging.

## Source-Backed Task Behavior

- Identify an assignment by AssignmentType + TreeStructureCode; preserve both components on an ordinary update. (SRC-CS-AM-IMPL, SRC-CS-EO)
- Obtain explicit start date and status for create until helper omission/blank behavior is qualified; server new-entity initialization is not a client default. (SRC-CS-EO-IMPL)
- Require a nonblank end date to be on or after the combined candidate start date; equality is valid. Preserve unrequested Status when dates change. (SRC-CS-EO, SRC-CS-UIVO-ROW, SRC-CS-SERVICE-VO)
- Use only the reviewed PayAny/PayBelow package codes and task StatusVO A/I domain; verify selected choices and the active hierarchy type in the current target. Unavailable verification remains an evidence gap. (SRC-CS-ASSIGNMENT-LOOKUP-SEED, SRC-CS-STATUS-VO, SRC-CS-TREE-VO)
- Protect the five history fields from user changes; retain CreatedByModule and AttributeCategory/Attribute1–15 as unresolved business-input contracts rather than declaring them product-prohibited. (SRC-CS-SERVICE-VO, SRC-CS-EO, SRC-CS-EO-IMPL)
- Preserve exact template headers, name-based metadata mapping and all unrequested rows/values; field count includes trailing empty cells. (Same-task template/current package evidence)
- Retain the 26.10 versus 27A compatibility gap and the unqualified import-helper behavior as live-readiness blockers. Do not interpret a static or offline pass as product release qualification.
- Route approved imports through the active Run Book and core.data-loader; no direct mutation, automatic resubmission, physical-delete or create-cleanup route is established by this task.

## Task Resources and Readiness

Load [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaulting](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md) and [error handling](ora-resource/ora_error_handling.md) for their respective decisions. The [compiled registry](ora-resource/ora_rule_registry.json) retains unresolved nodes as blockers. A file's presence does not establish readiness.

Current evidence establishes a source-backed review-stage create/update path. Three reference choices require current target UI verification; no task-bound supported public resolver or source-proven import-membership fallback has been established. Unavailable verification is evidence_unresolved, distinct from zero or ambiguous matches. Do not invent a REST route or query the database directly.

The selected release is 26.10. Same-task template/current export schema evidence comes from 27A (11.13.27.01.0), and reviewed implementation evidence is from FPHDEV. Neither establishes 26.10 equivalence. Obtain release-matched schema/behavior evidence or an authoritative compatibility comparison, resolve applicable readiness nodes, and qualify the active runtime before any live handoff. This limitation does not classify the product task as unsupported.

## Package and Execution Boundary

The observed task package contains AR_PAY_REL_ASSIGNMENTS.csv and ASM_SETUP_CSV_METADATA.xml with one PayingRelationshipAssignmentVO/PayingRelationshipAssignmentVORow node. Derive headers from the genuine same-task template. CSV and XML attribute-list order differ for the first three fields: join metadata types by field name and preserve the actual CSV header order. Every data row must have exactly the header's field count, including explicit trailing empty cells. Preserve baseline metadata and every unrequested row/value; never copy actual exported setup values into reusable fixtures.

The task-owned offline runtime is [scripts/fsm_task_adapter.py](scripts/fsm_task_adapter.py), described by [e2e-adapter.json](e2e-adapter.json). It normalizes design, checks packages, builds review artifacts and reconciles exports. It does not authenticate, import or grant execution approval. Begin implementation through the Implementation Router and active Run Book. Use the selected task export and validation routes above, and core.data-loader for any approved import. Import identity comes from the package's exact ObjectShortName, not a fabricated REST business object. Follow the active Data Loader and Task Hook approval contract.

Use fresh, explicitly selected output paths for offline artifacts and reports. The runtime checks the complete output set before writing, rejects input aliases, existing destinations, parent traversal and user-controlled symlinks, and creates files without replacing another process's output. Output names that differ only by case or Unicode normalization are rejected even on case-sensitive volumes to keep a multi-output request portable. On a host lacking secure no-follow directory traversal, artifact creation stops with a diagnostic. File-creation behavior is qualified on the current macOS host; other hosts require their own qualification. These file controls do not change the selected business values or authorize Fusion execution.

On a validation or unresolved-readiness failure, return exact field/task diagnostics and the evidence needed to proceed. On a Fusion process failure or timeout, retain the original process identity and diagnostics through the owning workflow; do not automatically resubmit. Preserve existing values and request a new decision and preview when the candidate changes. Recovery for an update requires an independently reviewed reverse update; no create-deletion or automatic cleanup is asserted.

## Source Boundaries

[Customer Hierarchies and Paying Relationships (26D)](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/customer-hierarchies-and-paying-relationships.html) supports the business function descriptions. 26D is the newest public topic successfully verified for this research; corresponding newer documentation was inaccessible.

Implementation evidence IDs in the resource tables refer to reviewed source artifacts at FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309: PayingRelationshipServiceAMImpl.java (AltKey import hook), PayingRelationshipServiceAM.xml (service VO wiring), PayingRelationshipAssignmentVO.xml (service attributes), PayingRelationshipAssignmentEO.xml (AltKey/date validator), PayingRelationshipAssignmentEOImpl.java (initialization), PayingRelationshipAssignmentUIVO.xml and its row implementation (UI choices/status effects), ArLookupVO.xml, StatusVO.xml, TreeStructureVO.xml and ArLookupTypeSD.xml (choice mechanisms/seed codes). Keep exact internal source URLs and private environment evidence in the developer source register rather than this distributable task.
