---
skill_id: "erp.financials.cash-management"
name: "Cash Management Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "cash_management_scope"
  - "cash_management_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CE_MANAGE_BANKS"
  - "CE_MANAGE_BANK_BRANCHES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "27A (source evidence); revalidate templates and behavior for other releases"
side_effects: []
required_privileges:
  - "Effective ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT, assigned directly or inherited, for FSM CSV package export and import"
  - "Effective CE_MANAGE_BANK_PRIV when Manage Banks is selected"
  - "Effective CE_MANAGE_BANK_BRANCH_PRIV when Manage Bank Branches is selected"
---

# Cash Management Implementation Guidance

## Purpose

Coordinates the `Manage Banks` and `Manage Bank Branches` setup tasks in ERP Financials Cash Management. The bank must be identified before its branch can be planned. This skill does not cover bank accounts, bank or branch addresses, or contacts.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs cash management setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Cash Management` (`ORA_CE_CASH_MGMT_BANK`)

## Setup Tasks

1. [Manage Banks](manage-banks/SKILL.md) (`CE_MANAGE_BANKS`)
2. [Manage Bank Branches](manage-bank-branches/SKILL.md) (`CE_MANAGE_BANK_BRANCHES`)

The `required_setup_tasks` manifest list is generated catalog membership for
functional-area routing and parent-child index consistency. It does not execute
every listed task, make every task mandatory for the customer's scope, grant
Fusion access, or authorize an export or import. Select only the confirmed
in-scope task. A branch request must resolve an existing parent bank before
branch preparation.

## Scope And Evidence

- Supported planning scope: bank and branch create, update, existing-record verification, and setup-data routing. Address and contact creation or management is outside this skill and both child skills.
- The developer-provided 27A Cash Management functional-area export contains `CE_BANK_INFO.csv`, `BANK_BRANCH.csv`, `CE_BRANCH_INFORMATION.csv`, and `ASM_SETUP_CSV_METADATA.xml`. It is current-data evidence, not an exact task-level template. Keep its populated rows out of reusable skill files and version control.
- Later task-level data exports identify `CE_BANK_INFO` for `CE_MANAGE_BANKS` and both `BANK_BRANCH` and `CE_BRANCH_INFORMATION` for `CE_MANAGE_BANK_BRANCHES`. The bank package contains one CSV plus metadata; the branch package contains both branch CSVs plus metadata. The developer confirms that these exported CSVs are the import templates: edit existing records for updates and add new records for creates. No separate template/spec export is required. Which branch member or members must carry an edit remains an authoring question; retain both package members while that is resolved.
- The supplied `CE_BANK_PUB` and `CE_VALIDATE_BANKINFO` package bodies are validation evidence. Their downstream packages, custom validation hooks, target profile settings, and deployed 27A revision were not verified here.

## Task Handoff

Resolve the exact bank and its country first. A branch request needs one existing, active parent bank; an ambiguous or absent parent bank pauses branch preparation. Before requesting an export or handing a candidate to Data Loader, verify that the signed-in executor is the approved identity and has current, environment-bound evidence of the effective Functional Setups and task-specific entitlements, whether assigned directly or inherited. Accept an authorized effective role/privilege report or security-administrator attestation bound to the executor, target environment, and observation time. A direct role-assignment list without inherited expansion is insufficient unless it proves the required effective entitlements, and a successful service call proves only that action. Missing, stale, mismatched, denied, zero-match, or ambiguous access evidence stops before export or candidate handoff. Route template and data exports through `shared.setup-export.task-level-export`; use `core.data-loader` only after the task-specific package, target environment, privilege, preview, and approval gates are satisfied. Do not extract selected CSVs from the broad functional-area export and submit them as a task ZIP.

## Inputs

- `implementation_objective`
- `project_context`
- `cash_management_scope`
- `cash_management_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
