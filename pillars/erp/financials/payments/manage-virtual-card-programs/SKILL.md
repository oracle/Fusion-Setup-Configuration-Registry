---
skill_id: "erp.financials.payments.manage-virtual-card-programs"
name: "Manage Virtual Card Programs Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Virtual Card Programs under the Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payments"
functional_area_code: "ORA_FIN_PAYMENTS"
task_code: "ORA_IBY_MANAGE_VIRTUAL_CARD_PROGRAMS"
task_name: "Manage Virtual Card Programs"
parent_skill_id: "erp.financials.payments"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.1"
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
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-virtual-card-programs/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-virtual-card-programs/current/"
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

# Manage Virtual Card Programs Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Virtual Card Programs` under `Payments`.

## Setup Task Skill Contract

- task_code: `ORA_IBY_MANAGE_VIRTUAL_CARD_PROGRAMS`
- task_name: `Manage Virtual Card Programs`
- parent_skill_id: `erp.financials.payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payments`
- functional_area_code: `ORA_FIN_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Virtual Card Programs` under `Payments`.

## Setup Task Metadata

- Task name: `Manage Virtual Card Programs`
- Task code: `ORA_IBY_MANAGE_VIRTUAL_CARD_PROGRAMS`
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
- Functional area / Setup Object: `Payments`
- Setup task name: `Manage Virtual Card Programs`
- Setup task code: `ORA_IBY_MANAGE_VIRTUAL_CARD_PROGRAMS`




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

Use the parent functional-area skill `erp.financials.payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Source-Backed Task Behavior

- Create virtual-card programs and funding-account usages; update supported fields and end-date using updates. Do not physically delete or edit prerequisite master data. Evidence: SRC-FSM-AMIMPL, SRC-FW-MIGRATOR, SRC-ADF-XML.
- Identify programs by VcardProgramCode and usages by PaymentInstrumentAlias plus PurposeCode; preserve parent ownership and enforce one global assignment per instrument. Evidence: SRC-ROOT-EO, SRC-USAGE-EO, SRC-BO-REF.
- Require source-compatible text, UTF-16 limits, reserved-prefix checks, explicit create dates, root date ordering and unique program names/external company identifiers. Evidence: SRC-ROOT-EO, SRC-ADF-PRECISION.
- Default SeededFlag to N for customer creates and preserve existing seed ownership on updates. Evidence: SRC-ROOT-EO, SRC-EDM-ROOT-26D.
- Resolve current lookup values through read-only Apps Common standard lookup guidance; require exact eligible prerequisite and ownership evidence bound to each affected create/reference operation. Internal import queries are not standalone public services. Evidence: SRC-LOOKUP-API, SRC-FSM-AMIMPL.
- Preserve omitted fields and unrelated rows; reject explicit clearing until qualified. Evidence-unresolved reference updates require the existing governed application-validation choice; no choice bypasses keys, audits, ownership or known-invalid values. Evidence: SRC-ADF-XML, SRC-FSM-AMIMPL.
- Use governed Data Loader preview and candidate approval for FSM writes. This runtime performs offline preparation and verification only; it never calls Fusion or provider services.
- Require manual Save and Close for every affected program after import, including end-date changes. Do not claim operational readiness from import or export reconciliation alone. Evidence: SRC-VC-IMPORT-DESIGN, SRC-UI-BEAN.
- Keep Virtual Card setup independent from Manage Financing Programs and Dynamic Discounting. Historical identifier alignment does not authorize direct CE writes or fabricated identifiers. Evidence: SRC-VC-CONVERGENCE, SRC-UI-BEAN.
- Treat controlled live testing, cleanup or retained-state policy, and integration-branch loader qualification as separate gates; offline tests do not prove deployed acceptance.

## Task-specific implementation contract

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IBY_FINANCING_PROGRAM::EndDate, ORA_IBY_FINANCING_PROGRAM::ExtCompanyId, ORA_IBY_FINANCING_PROGRAM::SeededFlag, ORA_IBY_FINANCING_PROGRAM::StartDate, ORA_IBY_FINANCING_PROGRAM::VcardIssuerTypeCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramDesc, ORA_IBY_FINANCING_PROGRAM::VcardProgramName, ORA_IBY_FINANCING_PROGRAM::VcardTypeCode, ORA_IBY_FINANCING_PROGRAM::BankName, ORA_IBY_FINANCING_PROGRAM::BepName, ORA_IBY_FINANCING_PROGRAM::Key1, ORA_IBY_FINANCING_PROGRAM::Ownertype, ORA_IBY_FINANCING_PROGRAM::HomeCountry, ORA_IBY_FINANCING_PROGRAM_USAGE::EndDate, ORA_IBY_FINANCING_PROGRAM_USAGE::PurposeCode, ORA_IBY_FINANCING_PROGRAM_USAGE::StartDate, ORA_IBY_FINANCING_PROGRAM_USAGE::PaymentInstrumentAlias, ORA_IBY_FINANCING_PROGRAM_USAGE::ORA_IBY_FINANCING_PROGRAM.VcardProgramCode -->
<!-- fscr-update-fields: ORA_IBY_FINANCING_PROGRAM::EndDate, ORA_IBY_FINANCING_PROGRAM::ExtCompanyId, ORA_IBY_FINANCING_PROGRAM::SeededFlag, ORA_IBY_FINANCING_PROGRAM::StartDate, ORA_IBY_FINANCING_PROGRAM::VcardIssuerTypeCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramDesc, ORA_IBY_FINANCING_PROGRAM::VcardProgramName, ORA_IBY_FINANCING_PROGRAM::VcardTypeCode, ORA_IBY_FINANCING_PROGRAM_USAGE::EndDate, ORA_IBY_FINANCING_PROGRAM_USAGE::StartDate -->

Create programs and their funding-account usages, update source-supported fields, and end-date through updates. Do not physically delete, rename portable identities, move usages between programs, create prerequisite master data, or directly maintain CE financing or Dynamic Discounting programs. A requested unresolved update remains evidence-unresolved and follows only the existing governed application-validation choice; it is not silently rejected as an unsupported operation.

Read `ora-resource/ora_rule_registry.json` and the owning resources below. Begin at VC.INPUT, satisfy each prerequisite, follow its pass/fail transition, and stop on a failed gate. VC.READY authorizes only preparation for the governed import handoff; VC.ISSUES is a stopped outcome. Read resources in this order:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and handoff](ora-resource/ora_error_handling.md)

Run Book owns input orchestration. Data Loader owns package construction, exact preview, approval and FSM writes using ObjectShortName from the same-task metadata, not the task code as a business object. Keep one program's child assignments attached to that program. Preserve omitted/unrelated baseline values. Funding aliases must be explicit per row and verified against existing prerequisites and global ownership. An internal import-hook query is not an independently callable REST endpoint.

### Mandatory manual completion after import

After verifying persistence, report **Imported—manual completion required**. The implementor must open each created or updated program in **Manage Virtual Card Programs**, click **Save and Close**, resolve any validation/provider setup errors, and supply completion evidence. Only then, after applicable financing/template/provider checks, report operational readiness. This includes end-date changes. UI completion may invoke configured provider services; the skill does not automate those transmissions.

The original export/import design explicitly excludes DefaultTemplateId and delegates initialization to Save and Close. UI save also synchronizes the corresponding CE financing definition. Legacy IBY VC identifiers and CE identifiers have distinct semantics; historical ID alignment does not justify fabricating identifiers or running a data fix. Manage Financing Programs and Dynamic Discounting remain separate task boundaries.

### Verification and recovery

Use fresh export and exact intended-row comparison, not process status alone. Preserve uncertain imports for reconciliation before retry. Blank/null clearing, reversal and affected reference/key changes require qualified semantics; never infer deletion from end-date. Keep a failed UI completion visibly incomplete. Source-backed configuration rules do not establish deployed acceptance until verified in the selected environment.


The offline runtime requires an operation-bound prerequisite receipt for creates and reference/lookup changes: `prerequisites` contains one item with `id=VC.EXISTING_REFERENCES`, the exact `operationId`, `status=satisfied`, and nonempty `evidence`. The Run Book must obtain current supported evidence of exact eligible references, lookup values and funding ownership before recording this receipt. The runtime checks the receipt binding; it does not contact Fusion or independently authenticate the evidence. Never substitute developer SQL for supported runtime evidence.

### Local adapter output boundary

Run the offline adapter from the selected project workspace or pass its existing artifact directory as `--output-root`. When the flag is omitted, outputs are confined to the working directory. Choose unused paths under the selected root for JSON reports and candidate ZIPs. The adapter creates files exclusively and rejects linked directories and linked output names. After a failed write, inspect the retained evidence and use fresh output names for an authorized local retry.
