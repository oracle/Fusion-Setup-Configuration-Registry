---
skill_id: "erp.financials.cash-management.manage-bank-branches"
name: "Manage Bank Branches Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bank Branches under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANK_BRANCHES"
task_name: "Manage Bank Branches"
parent_skill_id: "erp.financials.cash-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-branches/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-bank-branches/current/"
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
    - "27A (source evidence); revalidate templates and behavior for other releases"
side_effects: []
required_privileges:
  - "Effective ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT, assigned directly or inherited, for FSM CSV package export and import"
  - "Effective CE_MANAGE_BANK_BRANCH_PRIV, assigned directly or inherited"
---

# Manage Bank Branches Setup Task Guidance

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BRANCH_INFORMATION::BankHomeCountry, CE_BRANCH_INFORMATION::BankName, CE_BRANCH_INFORMATION::BankNumber, CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::StartDate, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->
<!-- fscr-update-fields: CE_BRANCH_INFORMATION::BankBranchName, CE_BRANCH_INFORMATION::BankBranchNameAlt, CE_BRANCH_INFORMATION::BranchNumber, CE_BRANCH_INFORMATION::EndDate, CE_BRANCH_INFORMATION::BankBranchType, CE_BRANCH_INFORMATION::Description, CE_BRANCH_INFORMATION::EftSwiftCode, CE_BRANCH_INFORMATION::EftUserNumber, CE_BRANCH_INFORMATION::BankCode, CE_BRANCH_INFORMATION::EdiIdNumber, CE_BRANCH_INFORMATION::EdiLocation, CE_BRANCH_INFORMATION::Rfc -->

## Purpose

Provides source-backed create, update, existing-record verification, and setup-data routing guidance for `Manage Bank Branches` under `Cash Management`. It does not create or manage addresses, contacts, or bank accounts.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANK_BRANCHES`
- task_name: `Manage Bank Branches`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, or validating setup data for `Manage Bank Branches` under `Cash Management`. Use its import route only after the exact task-level 27A package contract and a current-data baseline have been verified.

## Setup Task Metadata

- Task name: `Manage Bank Branches`
- Task code: `CE_MANAGE_BANK_BRANCHES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Access Preflight

Before requesting a task export or handing a candidate to Core Data Loader,
require current, target-environment evidence that the signed-in executor is the
approved identity and effectively holds `ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT`
and `CE_MANAGE_BANK_BRANCH_PRIV`, whether assigned directly or inherited. Accept
an authorized effective role/privilege report or security-administrator
attestation bound to the executor, environment, and observation time. A direct
role-assignment list without inherited expansion is insufficient unless it proves
those effective entitlements. A successful service call proves only that exact
action; it is not a complete access inventory. Missing, stale, mismatched, denied,
zero-match, or ambiguous evidence stops before export or candidate handoff.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use a genuine template-only `CE_MANAGE_BANK_BRANCHES` export for create and a fresh current-data export for update. Preserve the exact package members, metadata, member names, headers, column order, encoding, and CSV width. Write the one requested create or update row only to `CE_BRANCH_INFORMATION.csv`; retain `BANK_BRANCH.csv` as an unchanged package dependency. Route the deterministic candidate to Core Data Loader's immutable preview and contextual approval workflow.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Bank Branches`
- Setup task code: `CE_MANAGE_BANK_BRANCHES`

## Supported Branch Design

For create, resolve exactly one existing active parent bank, collect Bank Branch Name, and add exactly one row to `CE_BRANCH_INFORMATION.csv`. For update, match exactly one source row using the original `BankHomeCountry + BankName + BankBranchName + BranchNumber`, copy that row, apply only the requested changes, and preserve all unspecified values. A blank Branch Number remains an explicit selector component. Zero matches is target not found; multiple matches is target ambiguity. Unrelated duplicate identities do not block the request.

`BankPartyId` and `BranchPartyId` are internal identifiers and are absent from the CSV. Parent Bank Country, Bank Name, and Bank Number are immutable during branch update. Bank Branch Name and Branch Number can change only after matching with the original selector and displaying the configured portable-key warning. Start Date is optional on create and defaults in Fusion to current database time when omitted; it is preserved and cannot be changed during update. End Date is optional on create or update and defaults to 31-Dec-4712 when null.

Apply source-backed requiredness, maximum lengths, date syntax, Branch Type codes, and BIC syntax before candidate generation. A supplied BIC must be 8 or 11 alphanumeric characters. Do not impose a global Branch Number format or uniqueness rule. `BankCode` and `Rfc` may be omitted. When supplied, validate their exact lookup codes through the source-proven FSM import validator: `BANK_CODE_<BankHomeCountry>` for Bank Code and `RFC_IDENTIFIER` for RFC. Do not treat delivered seed examples as the complete current environment domain.

## Source Evidence And Import Boundary

The qualified 27A template and current-data exports contain `BANK_BRANCH.csv`, `CE_BRANCH_INFORMATION.csv`, and `ASM_SETUP_CSV_METADATA.xml`. Both CSVs have 24 columns and map to `/BankBranchVO/BankBranchVORow`, but only `CE_BRANCH_INFORMATION` is the implementor target. `BANK_BRANCH` remains present with its exact header and no requested business row. Audit fields and internal service controls are never customer inputs.

Use request-scoped matching and requested-target reconciliation. The candidate contains one requested row, while verification requires only the requested identity and requested values. For a mutable-key update, verify the desired identity and confirm that the original identity does not remain as an unchanged pre-rename record.

Read the task-local `ora-resource/` files for input, dependency, lookup, design, and error rules. Do not create or update branch addresses or contacts through this task, even if a lower-level bank API has additional capabilities.

## Candidate Validation

Validate the requested candidate row before handoff. Enforce the exact template members and ordered headers, one field per header including trailing blanks, one implementor row in `CE_BRANCH_INFORMATION.csv`, no business row in `BANK_BRANCH.csv`, supported field allowlists, immutable parent selectors, original-selector matching, conditional resolvers, and deterministic ZIP construction. Exclude addresses, contacts, bank accounts, parent-bank creation, audit fields, and internal service controls.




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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
