---
skill_id: "erp.financials"
name: "Financials"
description: "Coordinates ERP Financials implementation guidance and routes work to available functional-area skills."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP Financials pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "erp_scope"
  - "financials_requirements"
outputs:
  - "financials_scope"
  - "functional_area_skill_plan"
  - "financials_work_products"
  - "token_usage_record"
depends_on:
  - "shared.project-intake.scope-definition"
  - "shared.implementation-planning.offering-task-map-builder"
uses_core:
  - "core.project-mgmt.project-state-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.artifact-version-manager"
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
  - "scope"
  - "skill_path"
  - "setup_task_sequence"
  - "design_decisions"
  - "configuration_blueprints"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "scope"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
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

# Financials

## Purpose

Coordinates ERP Financials implementation guidance across functional areas, setup tasks, and standard implementation activities.

## When to Use

Use this offering-level skill after Financials is in scope and before routing to a specific functional-area skill.

## Catalog Identity

- Pillar: `ERP`
- Pillar slug: `erp`
- Offering code: `XLE_FINANCIALS_JUR`
- Offering slug: `financials`
- Offering folder: `pillars/erp/financials`
- Offering mapping source: `knowledge/setup-task-catalog/release/pillars-offerings-mapping.json`
- Setup task catalog source: `knowledge/setup-task-catalog/release/offering-functional-area-task-catalog.json`

## Routing Responsibility

This skill routes control to available functional-area skills under this folder using the catalog-backed path pattern:

```text
pillars/erp/financials/{functional-area-slug}/
```

When a requested functional-area skill is not present under this offering, use the setup catalog below to identify the matching functional area and report the missing skill as a prerequisite for the skill owner to provide. Resume that area's guidance after the skill is available.

Route spreadsheet-based workflow rule requests through the
[Application Extensions skill](application-extensions/SKILL.md).

## Inputs

- `implementation_objective`
- `project_context`
- `erp_scope`
- `financials_requirements`

## Outputs

- `financials_scope`
- `functional_area_skill_plan`
- `financials_work_products`
- `token_usage_record`

## Functional Areas From Catalog

Source: `knowledge/setup-task-catalog/release/offering-functional-area-task-catalog.json`
Offering code: `XLE_FINANCIALS_JUR`
Functional area count: `25`
Setup task count: `819`

- `ORA_ASK_INITIAL_USER`: Initial Users
- `ORA_ASK_ENTERPRISE_PROFILE`: Enterprise Profile
- `ORA_ASK_LEGAL_STRUCTURES`: Legal Structures
- `ORA_ASK_FIN_REPORTING_STRUCT`: Financial Reporting Structures
- `ORA_FIN_GENERAL_LEDGER`: General Ledger
- `ORA_ASK_ORGANIZATION_STRUCTURE`: Organization Structures
- `ORA_CRM_RESOURCES`: Resources
- `ORA_ASK_WORKFORCE_STRUCTURE`: Workforce Structures
- `ORA_ASK_USERS_AND_SECURITY`: Users and Security
- `FIN_PAYABLES_DEPLOYED`: Payables
- `ORA_FIN_PAYMENTS`: Payments
- `FIN_EXPENSES_DEPLOYED`: Expenses
- `FIN_FIXED_ASSETS_DEPLOYED`: Fixed Assets
- `FIN_RECEIVABLES_DEPLOYED`: Receivables
- `ORA_FIN_CUST_BILL`: Customer Billing
- `ORA_FIN_REV_REC`: Revenue Recognition
- `ORA_FIN_CUSTOMER_PAYMENTS`: Customer Payments
- `ORA_CE_CASH_MGMT_BANK`: Cash Management
- `ORA_EGP_CUSTOMER`: Customers
- `ORA_EGP_FA_ITEMS`: Items
- `FIN_APPLICABILITY_ZX`: Transaction Tax
- `FIN_COLLECTIONS_DEPLOYED`: Collections
- `ORA_VRM_REVENUE_MANAGEMENT`: Revenue Management
- `FIN_INTERCOMPANY_DEPLOYED`: Intercompany
- `ORA_XCC_PUBLICSECTOR`: Budgetary Control and Encumbrance Accounting

## Implementation Notes

- Keep offering-level planning, scope decisions, sequencing, and cross-functional-area handoffs in this skill.
- Use the existing child skills under this offering folder for functional-area-specific guidance and their available setup-task representations.
- Treat missing functional-area or task guidance as a prerequisite handoff to the skill owner; skill authoring is separate from implementation execution.
