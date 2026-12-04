---
skill_id: "erp.financials.cash-management.manage-banks"
name: "Manage Banks Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Banks under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "CE_MANAGE_BANKS"
task_name: "Manage Banks"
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
  - "core.fusion-api.rest-api-client"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-banks/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-banks/current/"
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
  - "Effective CE_MANAGE_BANK_PRIV, assigned directly or inherited"
---

# Manage Banks Setup Task Guidance

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::HomeCountry, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->
<!-- fscr-update-fields: CE_BANK_INFO::BankName, CE_BANK_INFO::BankNameAlt, CE_BANK_INFO::BankNumber, CE_BANK_INFO::Description, CE_BANK_INFO::TaxRegistrationNumber, CE_BANK_INFO::TaxpayerId -->

## Purpose

Provides source-backed create, update, existing-record verification, and setup-data routing guidance for `Manage Banks` under `Cash Management`. It does not create or manage addresses, contacts, branches, or bank accounts.

## Setup Task Skill Contract

- task_code: `CE_MANAGE_BANKS`
- task_name: `Manage Banks`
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

Use this skill when planning, sequencing, exporting, or validating setup data for `Manage Banks` under `Cash Management`. Use its import route only after the exact task-level 27A package contract and a current-data baseline have been verified.

## Setup Task Metadata

- Task name: `Manage Banks`
- Task code: `CE_MANAGE_BANKS`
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
and `CE_MANAGE_BANK_PRIV`, whether assigned directly or inherited. Accept an
authorized effective role/privilege report or security-administrator attestation
bound to the executor, environment, and observation time. A direct role-assignment
list without inherited expansion is insufficient unless it proves those effective
entitlements. A successful service call proves only that exact action; it is not
a complete access inventory. Missing, stale, mismatched, denied, zero-match, or
ambiguous evidence stops before export or candidate handoff.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. Use a sparse, request-scoped package containing exactly one requested bank row.

### Create

1. Obtain a template-only `CE_MANAGE_BANKS` task export through `shared.setup-export.task-level-export`.
2. Resolve the requested Country to exactly one active two-character territory code.
3. Run a filtered current-data lookup and require zero exact `HomeCountry + BankName` matches.
4. Validate the requested values and generate a one-row `CE_BANK_INFO.csv` ZIP from the genuine template structure.
5. Route the immutable candidate to `core.data-loader` for its preview, approval, and import workflow.
6. Run a targeted verification export and require exactly one requested identity with the requested values.

### Update

1. Obtain a filtered current-data export using the original Bank Name.
2. Match locally with the original `HomeCountry + BankName`; zero matches is not found and multiple matches is ambiguous.
3. Copy the complete matched row, apply only requested changes, and generate a one-row ZIP.
4. Route the immutable candidate to `core.data-loader` for its preview, approval, and import workflow.
5. Run a targeted verification export. A rename verifies the desired identity and confirms the original identity no longer represents an unchanged old bank.

Use the qualified 27A filtered-export contract: request business object `CE_BANK_INFO`, attribute set `Set1`, attribute name `BankName`, and the requested or original Bank Name as the attribute value. Fail closed if a fresh exact filtered export cannot be requested or its receipt does not match the target environment, task, release, and criteria; do not substitute an unfiltered current-data export. Preserve exact package members, metadata policy, header order, CSV width, encoding, and deterministic ZIP construction.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Banks`
- Setup task code: `CE_MANAGE_BANKS`

## Supported Bank Design

For create, collect Country and Bank Name and resolve Country to the two-character code serialized as `HomeCountry`. Optional fields are `BankNumber`, `BankNameAlt`, `Description`, `TaxpayerId`, and `TaxRegistrationNumber`. The candidate contains exactly one new row.

For update, start from one exact row in a fresh filtered export and preserve every unspecified value in that row. The supported update fields are `BankName`, `BankNameAlt`, `BankNumber`, `Description`, `TaxpayerId`, and `TaxRegistrationNumber`. `HomeCountry`, `StartDate`, and `EndDate` are immutable. Audit and package-control fields are not business inputs. The candidate contains exactly the matched row.

`BankPartyId` is the internal primary key and is absent from `CE_BANK_INFO.csv`. `HomeCountry + BankName` is the portable CSV selector. Keep the original selector separate from desired values. A Bank Name rename is allowed only after warning that it changes the portable matching key; use the original selector to identify one source row and verify both original and desired identities afterward.

Bank Number is optional, is not the bank identity, and has no global numeric or uniqueness rule in this skill. When supplied, it is a string with a maximum length of 30 characters.

## Source Evidence And Import Boundary

The 27A evidence establishes the 17-column `CE_BANK_INFO.csv` shape and the `ASM_SETUP_CSV_METADATA.xml` member for `CE_MANAGE_BANKS`. Use a fresh template export as the package source for create and a fresh exact filtered export as the source for update and targeted verification. Do not add `BankPartyId`. Exclude `BankAdminEmail`, addresses, contacts, branches, and bank accounts. Do not expose audit or package-control columns as business inputs.

Read the task-local `ora-resource/` files for input, dependency, lookup, design, and error rules. Do not create or update bank addresses or contacts through this task, even if a lower-level bank API has additional capabilities.

## Candidate Validation

Validate only the requested candidate row. Enforce exact package structure, allowed fields, required values, immutable fields, source-backed maximum lengths, exact original-selector matching, and deterministic construction. Unrelated environment rows and unrelated duplicate identities do not enter the candidate and do not block it.

Apply `ora-resource/ora_input_validation.md`. Country validation here means resolving one active Country value and serializing its two-character code. It does not include country-dependent Bank Number formats or normalization.

## Verified Description Update

The developer confirmed that a Description update and a new-bank create persisted through the governed FSM workflow in a 27A nonproduction environment. A controlled 27A live-readonly campaign qualified the exact Bank Name filtered-export request, original-selector matching, zero/one/multiple-match handling, and requested-target reconciliation. Sparse create, sparse update, and Bank Name rename still require their governed live E2E mutation coverage before broader release claims.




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
