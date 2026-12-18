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
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
uses_core:
  - "core.data-loader"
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
  - "ORA_CE_MANAGE_PAYMENT_INSTRUMENTS"
  - "CE_MANAGE_BANK_ACCOUNTS"
  - "CE_MANAGE_PARSE_RULE_SETS"
  - "CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING"
  - "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS"
  - "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES"
  - "ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION"
  - "ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING"
  - "CE_MANAGE_BANK_STATEMENT_RECONCILIATION_MATCHING_RULES"
  - "CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES"
  - "CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "27A (source evidence); revalidate templates and behavior for other releases"
    - "26.10 (Manage Parse Rule Sets package structure; import behavior remains unqualified)"
side_effects:
  - "Writes project-local task sequences, blueprints, decisions, validation evidence and token-usage records."
  - "Through selected skills, delegates shared functional-area/task exports and separately approved imports to their declared executors."
required_privileges:
  - "Effective ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT, assigned directly or inherited, for tasks whose guidance requires the Cash Management effective-entitlement gate"
---

# Cash Management Implementation Guidance

## Purpose

Coordinates the `Manage Banks`, `Manage Bank Branches`, `Manage Payment Instruments`, and `Manage Bank Accounts` setup tasks in ERP Financials Cash Management. The bank must be identified before its branch can be planned. Bank-account requests use their task-specific contract and qualified existing bank, branch, owner, and ledger. Bank or branch addresses and contacts remain outside the bank and branch child skills.

For reconciliation rule-set requests, route to the task-specific Manage Bank Statement Reconciliation Rule Sets child skill. Its evidence, operation scope, prerequisites and limitations govern that task.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs cash management setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Cash Management` (`ORA_CE_CASH_MGMT_BANK`)

## Setup Tasks

1. [Manage Banks](manage-banks/SKILL.md) (`CE_MANAGE_BANKS`)
2. [Manage Bank Branches](manage-bank-branches/SKILL.md) (`CE_MANAGE_BANK_BRANCHES`)
3. [Manage Payment Instruments](manage-payment-instruments/SKILL.md) (`ORA_CE_MANAGE_PAYMENT_INSTRUMENTS`)
4. [Manage Bank Accounts](manage-bank-accounts/SKILL.md) (`CE_MANAGE_BANK_ACCOUNTS`)
5. [Manage Parse Rule Sets](manage-parse-rule-sets/SKILL.md) (`CE_MANAGE_PARSE_RULE_SETS`)
6. [Manage Cash Transaction Type Mapping](manage-cash-transaction-type-mapping/SKILL.md) (`CE_MANAGE_CASH_TRANSACTION_TYPE_MAPPING`)
7. [Specify Cash Positioning and Forecasting Options](specify-cash-positioning-and-forecasting-options/SKILL.md) (`ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION`)
8. [Manage Cash Positioning and Forecasting Transaction Grouping](manage-cash-positioning-and-forecasting-transaction-grouping/SKILL.md) (`ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING`)
9. [Manage Bank Statement Reconciliation Matching Rules](manage-bank-statement-reconciliation-matching-rules/SKILL.md) (`CE_MANAGE_BANK_STATEMENT_RECONCILIATION_MATCHING_RULES`)
10. [Manage Bank Statement Transaction Codes](manage-bank-statement-transaction-codes/SKILL.md) (`CE_MANAGE_BANK_STATEMENT_TRANSACTION_CODES`)
11. [Manage Bank Statement Transaction Creation Rules](manage-bank-statement-transaction-creation-rules/SKILL.md) (`CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES`)
12. [Manage Bank Statement Reconciliation Rule Sets](manage-bank-statement-reconciliation-rule-sets/SKILL.md) (`CE_MANAGE_BANK_STATEMENT_RECONCILIATION_RULE_SETS`)
13. [Manage Bank Statement Reconciliation Tolerance Rules](manage-bank-statement-reconciliation-tolerance-rules/SKILL.md) (`CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES`)

The `required_setup_tasks` manifest list is generated catalog membership for
functional-area routing and parent-child index consistency. It does not execute
every listed task, make every task mandatory for the customer's scope, grant
Fusion access, or authorize an export or import. Select only the confirmed
in-scope task. A branch request must resolve an existing parent bank before
branch preparation.

## Scope And Evidence

- Supported planning scope: bank and branch create, update, existing-record verification, and setup-data routing. Payment-instrument and BU-assignment create/update scope, evidence limits, and prerequisite rules belong to the Manage Payment Instruments child skill. Address and contact creation or management is outside the bank and branch child skills.
- Use the `Manage Bank Accounts` child skill for its qualified internal-account and child-record scope, exact-task template/export contract, release boundaries, inputs, and validation. The bank and branch package shapes below are not the bank-account CSV contract.
- The developer-provided 27A Cash Management functional-area export contains `CE_BANK_INFO.csv`, `BANK_BRANCH.csv`, `CE_BRANCH_INFORMATION.csv`, and `ASM_SETUP_CSV_METADATA.xml`. It is current-data evidence, not an exact task-level template. Keep its populated rows out of reusable skill files and version control.
- Later task-level data exports identify `CE_BANK_INFO` for `CE_MANAGE_BANKS` and both `BANK_BRANCH` and `CE_BRANCH_INFORMATION` for `CE_MANAGE_BANK_BRANCHES`. The bank package contains one CSV plus metadata; the branch package contains both branch CSVs plus metadata. The developer confirms that these exported CSVs are the import templates: edit existing records for updates and add new records for creates. No separate template/spec export is required. Which branch member or members must carry an edit remains an authoring question; retain both package members while that is resolved.
- The supplied `CE_BANK_PUB` and `CE_VALIDATE_BANKINFO` package bodies are validation evidence. Their downstream packages, custom validation hooks, target profile settings, and deployed 27A revision were not verified here.

## Task Handoff

For `ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION`, route directly to [Specify Cash Positioning and Forecasting Options](specify-cash-positioning-and-forecasting-options/SKILL.md) and use that child's singleton/options and calendar-association contract. The bank/branch prerequisites below do not apply to this task. Retain the environment-bound effective-entitlement gate before export or candidate handoff.

For `CE_MANAGE_PARSE_RULE_SETS`, route directly to [Manage Parse Rule Sets](manage-parse-rule-sets/SKILL.md) and use that child's identity, prerequisites, package and release contract. Verify current evidence of effective entitlement for the approved executor and environment before an export or candidate handoff.

For `CE_MANAGE_BANK_STATEMENT_TRANSACTION_CREATION_RULES`, route directly to [Manage Bank Statement Transaction Creation Rules](manage-bank-statement-transaction-creation-rules/SKILL.md). Use the child's exact `RuleName` identity, prerequisites, package validation and release scope. Verify current evidence of effective entitlement for the approved executor and environment before an export or candidate handoff.

For `CE_MANAGE_BANK_STATEMENT_RECONCILIATION_TOLERANCE_RULES`, route directly to the tolerance-rule child skill. Bank and bank-branch prerequisites below belong to those tasks and do not become tolerance-rule inputs. Apply the common approved-executor, environment, effective-entitlement, exact-task export, Data Loader, preview, and approval gates; use the child skill for tolerance identity and validation.

For that tolerance-rule task, apply the child's approved-executor continuity gate: qualify the exact API credential with a fresh server export and preserve it through Data Loader's explicit-credential mode. A browser identity observation alone does not qualify a separate API credential, and managed reauthentication is not a fallback for this task.

Resolve the exact bank and its country first. A branch request needs one existing, active parent bank. For `CE_MANAGE_BANKS` and `CE_MANAGE_BANK_BRANCHES`, route template and data exports through `shared.setup-export.task-level-export` and imports through `core.data-loader` for the selected environment. Follow their authorization diagnostics if Fusion denies access. Preserve task validation, preview, and approval requirements. Build each ZIP from its qualified task export.

For the other Cash Management tasks that invoke the effective-entitlement gate, verify current evidence that the approved executor holds Functional Setups and the required task access in the target environment, directly or through inheritance. Use an authorized effective-access report or security-administrator attestation tied to the executor, environment, and observation time. Missing, stale, mismatched, denied, or ambiguous evidence blocks those tasks before export or candidate handoff.

For `CE_MANAGE_BANK_ACCOUNTS`, verify current evidence of effective entitlement for the approved executor and environment before an export or candidate handoff. Then follow the bank-account child skill for exact account and child identities, bank/country/branch/owner/ledger scope, prerequisites, and package validation. Select only the confirmed task; bank or branch creation is not implicit in an account request.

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
