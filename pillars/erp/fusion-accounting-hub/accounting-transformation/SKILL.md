---
skill_id: "erp.fusion-accounting-hub.accounting-transformation"
name: "Accounting Transformation Implementation Guidance"
description: "Provides ERP Fusion Accounting Hub implementation guidance for the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "accounting_transformation_scope"
  - "accounting_transformation_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "XLA_MANAGE_SUBLEDGER_APPLICATION"
  - "XLA_MANAGE_SOURCES"
  - "XLA_MANAGE_ACCOUNTING_ATTRIBUTES"
  - "XLA_MANAGE_ACCOUNT_RULE"
  - "XLA_MANAGE_JOURNAL_LINE_RULE"
  - "XLA_MANAGE_SUPPORTING_REFERENCE"
  - "ORA_XLA_MANAGE_FORMULA"
  - "XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS"
  - "XLA_MANAGE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET"
  - "XLA_MANAGE_ACCOUNTING_METHOD"
  - "XLA_MANAGE_DESCRIPTION_RULE"
  - "ORA_ATTRIBUTE_DEFAULTING_RULES"
  - "XLA_MANAGE_MAPPING_SET"
  - "XLA_MANAGE_ACCOUNTING_CLASS_USAGES"
  - "XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION"
  - "XLA_ACTIVATE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET_ASSIGNMENTS"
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

# Accounting Transformation Implementation Guidance

## Purpose

Provides ERP Fusion Accounting Hub implementation guidance for the Accounting Transformation functional area.

## When to Use

Use this functional-area skill after Fusion Accounting Hub scope is confirmed and the project needs accounting transformation setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Fusion Accounting Hub` (`XLE_FIN_CONTROL_JUR`)
- Functional area / Setup Object: `Accounting Transformation` (`ORA_FIN_ACCOUNT_TRANSFORM`)

## Setup Tasks

1. [Manage Subledger Application](manage-subledger-application/SKILL.md) (`XLA_MANAGE_SUBLEDGER_APPLICATION`)
2. [Manage Sources](manage-sources/SKILL.md) (`XLA_MANAGE_SOURCES`)
3. [Manage Accounting Attributes](manage-accounting-attributes/SKILL.md) (`XLA_MANAGE_ACCOUNTING_ATTRIBUTES`)
4. [Manage Account Rules](manage-account-rules/SKILL.md) (`XLA_MANAGE_ACCOUNT_RULE`)
5. [Manage Journal Line Rules](manage-journal-line-rules/SKILL.md) (`XLA_MANAGE_JOURNAL_LINE_RULE`)
6. [Manage Supporting References](manage-supporting-references/SKILL.md) (`XLA_MANAGE_SUPPORTING_REFERENCE`)
7. [Manage User-Defined Formulas](manage-user-defined-formulas/SKILL.md) (`ORA_XLA_MANAGE_FORMULA`)
8. [Manage Subledger Accounting Options](manage-subledger-accounting-options/SKILL.md) (`XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS`)
9. [Manage Subledger Journal Entry Rule Sets](manage-subledger-journal-entry-rule-sets/SKILL.md) (`XLA_MANAGE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET`)
10. [Manage Accounting Methods](manage-accounting-methods/SKILL.md) (`XLA_MANAGE_ACCOUNTING_METHOD`)
11. [Manage Description Rules](manage-description-rules/SKILL.md) (`XLA_MANAGE_DESCRIPTION_RULE`)
12. [Attribute Defaulting Rules](attribute-defaulting-rules/SKILL.md) (`ORA_ATTRIBUTE_DEFAULTING_RULES`)
13. [Manage Mapping Sets](manage-mapping-sets/SKILL.md) (`XLA_MANAGE_MAPPING_SET`)
14. [Manage Accounting Class Usages](manage-accounting-class-usages/SKILL.md) (`XLA_MANAGE_ACCOUNTING_CLASS_USAGES`)
15. [Manage Transaction Account Definitions](manage-transaction-account-definitions/SKILL.md) (`XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION`)
16. [Activate Subledger Journal Entry Rule Set Assignments](activate-subledger-journal-entry-rule-set-assignments/SKILL.md) (`XLA_ACTIVATE_SUBLEDGER_JOURNAL_ENTRY_RULE_SET_ASSIGNMENTS`)

## Inputs

- `implementation_objective`
- `project_context`
- `accounting_transformation_scope`
- `accounting_transformation_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

This 26D package uses the installed `core.data-loader` file-based contract:
retain the final immutable archive and verified preflight before Task Hook,
bind task validation/preview/approval to its SHA-256, and submit the same exact
bytes through the approved preflight and unchanged verified Task Hook envelope.
Core owns protected project storage, integrity checks and artifact retention.
