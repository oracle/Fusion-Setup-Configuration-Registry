---
skill_id: "erp.project-financial-management.project-costing-base"
name: "Project Costing Base Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Project Costing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "project_costing_base_scope"
  - "project_costing_base_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJF_MANAGE_TRANSFER_PRICE_RULES"
  - "PJF_MANAGE_TRANSFER_PRICE_SCHEDULES"
  - "ORA_PJC_MANAGE_MESSAGES"
  - "PJC_DERIVE_WORK_TYPE_FOR_PROJECT_EXPENDITURE_ITEMS"
  - "PJC_DERIVE_BILLABLE_STATUS_OF_EXPENDITURE_ITEMS_FROM_WORK_TYPE"
  - "ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK"
  - "PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT"
  - "PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT"
  - "PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT"
  - "ORA_PJC_MANAGE_ATTACHMENT_CATEGORIES"
  - "PJF_UPDATE_PROJECT_BU_CROSS_CHARGE_IMPLEMENTATION_OPT"
  - "PJF_CROSS_CHARGE_INDICATOR_ON_TRANSACTION_DOCUMENT_ENTRIES"
  - "PJF_MANAGE_EXPENSES_SOURCE_DOCUMENTS"
  - "PJF_MANAGE_INVENTORY_SOURCE_DOCUMENTS"
  - "PJF_MANAGE_PAYABLES_SOURCE_DOCUMENTS"
  - "PJF_MANAGE_RECEIVING_SOURCE_DOCUMENTS"
  - "PJF_MANAGE_TRANSACTION_SOURCES_AND_DOCUMENTS"
  - "PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_EXPENSES"
  - "PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_FOR_INV"
  - "PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_PAY"
  - "PJC_PROJECT_STD_CST_COLLECTION_DESC_FLEXFIELD_PO"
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

# Project Costing Base Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Project Costing Base functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs project costing base setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Project Costing Base` (`ORA_PJC_PROJ_COSTING_BASE_FA`)

## Setup Tasks

1. [Manage Project Costing Messages](manage-project-costing-messages/SKILL.md) (`ORA_PJC_MANAGE_MESSAGES`)
2. [Derive Work Type for Project Expenditure Items](derive-work-type-for-project-expenditure-items/SKILL.md) (`PJC_DERIVE_WORK_TYPE_FOR_PROJECT_EXPENDITURE_ITEMS`)
3. [Derive Billable Status of Expenditure Items from Work Type](derive-billable-status-of-expenditure-items-from-work-type/SKILL.md) (`PJC_DERIVE_BILLABLE_STATUS_OF_EXPENDITURE_ITEMS_FROM_WORK_TYPE`)
4. [Allow Cost Transactions with Zero Quantity as Nonbillable](allow-cost-transactions-with-zero-quantity-as-nonbillable/SKILL.md) (`ORA_PJC_ZERO_QTY_NONBILL_SETUP_TASK`)
5. [Allow Account Updates on Project-Related Distributions](allow-account-updates-on-project-related-distributions/SKILL.md) (`PJC_ALLOW_UPDATE_OF_ACCTS_PROJECT_DISTRIBUTIONS_PROFILE_OPT`)
6. [Specify Allocation Method for Zero-Basis Amounts](specify-allocation-method-for-zero-basis-amounts/SKILL.md) (`PJC_PROJECT_ALLOCATION_METHOD_BASIS_AMOUNT_ZERO_PROFILE_OPT`)
7. [Specify Default Expenditure Item Date for Supplier Cost Transactions](specify-default-expenditure-item-date-for-supplier-cost-transactions/SKILL.md) (`PJC_DEF_EXPENDITURE_ITEM_DATE_FOR_SUPPLIER_CST_PROFILE_OPT`)

8. [Manage Transfer Price Rules](manage-transfer-price-rules/SKILL.md) (`PJF_MANAGE_TRANSFER_PRICE_RULES`)
9. [Manage Transfer Price Schedules](manage-transfer-price-schedules/SKILL.md) (`PJF_MANAGE_TRANSFER_PRICE_SCHEDULES`)
10. [Manage Project Standard Cost Collection Flexfield](manage-project-standard-cost-collection-flexfield/SKILL.md) (`PJC_PROJECT_STANDARD_COST_COLLECTION_DESCRIPTIVE_FLEXFIELD`)
11. [Manage Project Costing Descriptive Flexfields](manage-project-costing-descriptive-flexfields/SKILL.md) (`PJC_MANAGE_PROJECT_COSTING_DESCRIPTIVE_FLEXFIELDS`)
12. [Manage Project Costing Value Sets](manage-project-costing-value-sets/SKILL.md) (`ORA_PJC_MANAGE_VALUE_SETS`)
13. [Manage Project Transaction Sources](manage-project-transaction-sources/SKILL.md) (`PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS`)
14. [Manage Project Costing Attachment Categories](manage-project-costing-attachment-categories/SKILL.md) (`ORA_PJC_MANAGE_ATTACHMENT_CATEGORIES`)
15. [Configure Project Accounting Business Function: Borrowed and Lent Options](configure-project-accounting-business-function-borrowed-and-lent-options/SKILL.md) (`PJF_UPDATE_PROJECT_BU_CROSS_CHARGE_IMPLEMENTATION_OPT`)
16. [Manage Project Transaction Sources: Cross-Charge Indicator](manage-project-transaction-sources-cross-charge-indicator/SKILL.md) (`PJF_CROSS_CHARGE_INDICATOR_ON_TRANSACTION_DOCUMENT_ENTRIES`)
17. [Manage Project Transaction Sources: Expenses Documents](manage-project-transaction-sources-expenses-documents/SKILL.md) (`PJF_MANAGE_EXPENSES_SOURCE_DOCUMENTS`)
18. [Manage Project Transaction Sources: Inventory Documents](manage-project-transaction-sources-inventory-documents/SKILL.md) (`PJF_MANAGE_INVENTORY_SOURCE_DOCUMENTS`)
19. [Manage Project Transaction Sources: Payables Documents](manage-project-transaction-sources-payables-documents/SKILL.md) (`PJF_MANAGE_PAYABLES_SOURCE_DOCUMENTS`)
20. [Manage Project Transaction Sources: Receiving Documents](manage-project-transaction-sources-receiving-documents/SKILL.md) (`PJF_MANAGE_RECEIVING_SOURCE_DOCUMENTS`)
21. [Manage Project Transaction Sources: Third-Party Sources and Documents](manage-project-transaction-sources-third-party-sources-and-documents/SKILL.md) (`PJF_MANAGE_TRANSACTION_SOURCES_AND_DOCUMENTS`)
22. [Manage Project Standard Cost Collection Flexfield: Expenses](manage-project-standard-cost-collection-flexfield-expenses/SKILL.md) (`PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_EXPENSES`)
23. [Manage Project Standard Cost Collection Flexfield: Inventory](manage-project-standard-cost-collection-flexfield-inventory/SKILL.md) (`PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_FOR_INV`)
24. [Manage Project Standard Cost Collection Flexfield: Payables](manage-project-standard-cost-collection-flexfield-payables/SKILL.md) (`PJC_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD_PAY`)
25. [Manage Project Standard Cost Collection Flexfield: Purchasing](manage-project-standard-cost-collection-flexfield-purchasing/SKILL.md) (`PJC_PROJECT_STD_CST_COLLECTION_DESC_FLEXFIELD_PO`)

## Inputs

- `implementation_objective`
- `project_context`
- `project_costing_base_scope`
- `project_costing_base_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
