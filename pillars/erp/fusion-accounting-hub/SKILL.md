---
skill_id: "erp.fusion-accounting-hub"
name: "Fusion Accounting Hub"
description: "Coordinates ERP Fusion Accounting Hub implementation guidance and routes work to developer-created functional-area skills."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
type: "orchestration"
execution_mode: "assisted"
owner_team: "ERP Fusion Accounting Hub pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "erp_scope"
  - "fusion_accounting_hub_requirements"
outputs:
  - "fusion_accounting_hub_scope"
  - "functional_area_skill_plan"
  - "fusion_accounting_hub_work_products"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/current/"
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

# Fusion Accounting Hub

## Purpose

Coordinates ERP Fusion Accounting Hub implementation guidance across functional areas, setup tasks, and standard implementation activities.

## When to Use

Use this offering-level skill after Fusion Accounting Hub is in scope and before routing to a specific functional-area skill.

## Catalog Identity

- Pillar: `ERP`
- Pillar slug: `erp`
- Offering code: `XLE_FIN_CONTROL_JUR`
- Offering slug: `fusion-accounting-hub`
- Offering folder: `pillars/erp/fusion-accounting-hub`
- Offering mapping source: `knowledge/setup-task-catalog/release/pillars-offerings-mapping.json`
- Setup task catalog source: `knowledge/setup-task-catalog/release/offering-functional-area-task-catalog.json`

## Routing Responsibility

This skill routes control to existing, catalog-aligned functional-area skills under this folder. Resolve the requested functional area using the effective setup catalog and select its installed skill at:

```text
pillars/erp/fusion-accounting-hub/{functional-area-slug}/
```

When a requested functional-area skill is missing, identify its catalog identity, record the workflow gap in the active project, and stop that route with a request for maintainers to supply the reviewed package. Resume only after the package is available. This runtime skill does not generate missing skills or substitute another execution route.

## Inputs

- `implementation_objective`
- `project_context`
- `erp_scope`
- `fusion_accounting_hub_requirements`

## Outputs

- `fusion_accounting_hub_scope`
- `functional_area_skill_plan`
- `fusion_accounting_hub_work_products`
- `token_usage_record`

## Functional Areas From Catalog

Source: `knowledge/setup-task-catalog/release/offering-functional-area-task-catalog.json`
Offering code: `XLE_FIN_CONTROL_JUR`
Functional area count: `11`
Setup task count: `217`

- `ORA_ASK_INITIAL_USER`: Initial Users
- `ORA_ASK_ENTERPRISE_PROFILE`: Enterprise Profile
- `ORA_ASK_LEGAL_STRUCTURES`: Legal Structures
- `ORA_ASK_FIN_REPORTING_STRUCT`: Financial Reporting Structures
- `ORA_FIN_GENERAL_LEDGER`: General Ledger
- `ORA_FIN_ACCOUNT_COEXIST`: Accounting Coexistence
- `ORA_ASK_USERS_AND_SECURITY`: Users and Security
- `ORA_FIN_ACCOUNT_TRANSFORM`: Accounting Transformation
- `FIN_INTERCOMPANY_DEPLOYED`: Intercompany
- `ORA_FIN_REPORT_CENTER`: Financial Reporting Center
- `ORA_ASK_APPLICATION_EXTENSIONS`: Application Extensions

## Implementation Notes

- Keep offering-level planning, scope decisions, sequencing, and cross-functional-area handoffs in this skill.
- Put functional-area-specific implementation guidance in generated child skills under this offering folder.
- Use only installed, reviewed child skills and their task-local guidance. Missing task resources block the affected route until maintainers supply a corrected package.
- Do not create setup-task-specific skills directly under this offering folder unless the user explicitly requests nested task-level skill generation through the pillar skill generator.
