---
skill_id: "erp.financials.cash-management.manage-payment-instruments"
name: "Manage Payment Instruments Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Payment Instruments under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "ORA_CE_MANAGE_PAYMENT_INSTRUMENTS"
task_name: "Manage Payment Instruments"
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
  - "core.runbook"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.diagnostics.role-access-check"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-payment-instruments/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-payment-instruments/current/"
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
required_privileges:
  - "Effective ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT, directly or inherited, and effective access to Manage Payment Instruments"
---

# Manage Payment Instruments Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Payment Instruments` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `ORA_CE_MANAGE_PAYMENT_INSTRUMENTS`
- task_name: `Manage Payment Instruments`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Payment Instruments` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Payment Instruments`
- Task code: `ORA_CE_MANAGE_PAYMENT_INSTRUMENTS`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Payment Instruments`
- Setup task code: `ORA_CE_MANAGE_PAYMENT_INSTRUMENTS`




## Task Scope and Read Order

This is the Financials / Cash Management canonical context for the exact task.
Catalog placements in Student Management, Procurement and Global Payroll are
navigation context, not duplicate task implementations or permission to change scope.
Keep instrument root and BU-assignment child in one task composite.

Read the six task-owned resources in this order:
1. [Input validation](ora-resource/ora_input_validation.md).
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
3. [Reference lookups](ora-resource/ora_reference_lookups.md).
4. [Defaulting rules](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling](ora-resource/ora_error_handling.md).

Load the repository's resource task-node execution guide before the compiled
registry. Require a current valid rule plan; unresolved hard identity, mapping
and dependency contracts stop affected candidate construction. File presence
does not establish readiness.

## Business Contract

Create and update have source-backed structural paths. Each field has an
independent disposition in the input/design resources and customer descriptor.
Match roots by exact PaymentInstrumentAlias. Match child assignments by exact
parent alias and verified BuName/EnterpriseId context. The child CSV spells its
parent qualifier ORA_CE_PAYMENT_INSTRUMENT_INFORMATION.PaymentInstrumentAlias.
Do not rename headers, add numeric IDs, turn duplicate create into update, or
turn a missing update target into create.

A request may contain roots, child assignments, or bulk/mixed changes. Validate
the complete after-image and parent/child dependencies atomically before any
candidate. Preserve unrequested business values and unrelated rows. A child
request must retain its exact existing parent or reference a root created in
the same complete design. Root settlement BU and child assignment BU differ.

Alias rename, child reparenting/BU identity changes and physical deletion have
no approved executable mapping. EndDate is a field update, not deletion.
Do not infer a supported maximum volume from the batch size of 100.

Known product checks include minimum <= maximum when both are present and
at least one BU assignment when AP use is Y. Do not copy the UI AP-use default
into a CSV. Require explicit business start dates until import-default timing
is established. NextBillingDate is UI-derived and absent from the FSM input.

Three account-field name/target mappings remain unresolved: root
BankLiabiltySegments, child ExchnageGainSegments and child AssetSegments.
Root descendant-tag selection may consume a child liability value. These
risks include preservation; an unrequested account value is not automatically
safe to round-trip. Obtain authoritative mapping evidence before affected
package construction. Never silently repair exported spellings.

## Source-Backed Task Behavior

- The exact task is Manage Payment Instruments, ORA_CE_MANAGE_PAYMENT_INSTRUMENTS, canonically routed through Financials / Cash Management; other catalog placements are navigation context (SRC-CATALOG-TASKS).
- One FSM composite contains the instrument root and BU-assignment child. The child CSV parent header is ORA_CE_PAYMENT_INSTRUMENT_INFORMATION.PaymentInstrumentAlias (SRC-FSM-PACKAGE; SRC-PI-SETUP-BO).
- A root matches by exact PaymentInstrumentAlias; a child additionally requires its verified BuName and EnterpriseId scope. An absent update target never becomes create, and a duplicate create never becomes update (SRC-PI-CODE-PAYMENTINSTRUMENTSSERVICEAMIMPL).
- Create/update have structural source support; field-specific support and requiredness remain independent. Resolve missing mandatory business choices and derive helpers only from verified selections; unresolved reference mappings block affected candidates (SRC-PI-SERVICE-VO; primary EO sources; ora_input_validation.md).
- No automatic CSV default is enabled. The UI AP-use default and EO date/account expressions do not prove import-default timing; request an explicit start date and preserve unrequested business values (SRC-PI-UI-VO; primary EO sources).
- When both payment limits are present, minimum must not exceed maximum, including a preserved unrequested limit (SRC-PI-CODE-PAYMENTINSTRUMENTSEOIMPL).
- AP-use Y requires a BU assignment in the complete after-image. A child-only package retains its exact unchanged parent context, with no invented parent or other business changes (SRC-PI-CODE-PAYMENTINSTRUMENTSEOIMPL; SRC-FSM-PACKAGE).
- The unresolved root BankLiabiltySegments, child AssetSegments and ExchnageGainSegments mappings, and root descendant selection of child BankLiabilitySegments, block unsafe edits and round-trips until authoritative mapping evidence resolves them (SRC-PI-CODE-PAYMENTINSTRUMENTSSERVICEAMIMPL).
- Alias rename, child reparenting/BU identity changes and physical deletion have no approved executable mapping. EndDate is an update field and does not establish deletion or cleanup; maximum supported volume is not proved by batch size (exact package and import source).
- Bulk/mixed requests require atomic preflight, complete dependency checks and preservation of unrelated rows. Known invalid values, identity, mapping and package controls cannot be deferred to application validation (ora_design_enforcement.md).
- Fusion owns application validation and writes through Run Book/Data Loader. Terminal import success, zero failed rows, no unresolved warnings and fresh exact-task reconciliation are required before completion; live restoration and retained-data outcomes remain unqualified until evidenced (governing core contract; ora_error_handling.md).

## Request-specific reference and helper checks

Use the source-proven create helper inputs documented in the task resources; keep create support separate from joined-field updateability. Verify paired names and selected context before serialization. A compiled ready graph means the rules are structurally complete, not that every reference or live operation is qualified. Require exact evidence for all used/preserved nonblank reference fields. Unused optional blanks do not impose a global all-resolver gate. Known hard mapping, identity, audit and application-validation boundaries remain in force.

## Governed Execution

Use the active implementation project, Run Book, exact task and environment.
Before export or candidate handoff, establish effective
ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT and exact task access through
core.diagnostics.role-access-check and the functional-area access rules.
A local skill or cached artifact does not grant access.

Route exact-task template/data exports through shared.setup-export.task-level-export.
Task rules validate evidence and return results; Run Book and core.data-loader
own payload processing, immutable preview, approval and the one authorized
submission. Follow the selected core protocol and retention rules. These
offline adapter commands do not contact Fusion or authorize a write.

For missing material input, ask a bounded follow-up while retaining resolved
intent; construct no candidate until complete. Reject no-op updates, invalid
rows, conflicting operations, ambiguous scope and service-owned field input.
On an uncertain/failed import, preserve allowed evidence and obtain fresh
exact-task state before a new attempt; never reuse or automatically resubmit
the failed candidate.

Completion requires terminal import success, zero failed rows, no unresolved
warnings and a fresh exact-task export that reconciles every requested value,
unrequested business values and unrelated rows. Use UI corroboration where
useful; it does not replace package-wide reconciliation. Restore state only
through a separately supported operation; otherwise disclose retained data.

## Release and Evidence Limits

The repository target is maintenance 26.10. Package evidence originates from a
27A nonproduction runtime; framework compatibility does not prove 26D product
behavior or deployed-source equivalence. Revalidate exact task/template,
references and behavior for the selected target release. Current resolver
contracts retain explicit evidence gaps and block affected executable changes.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::ApUseAllowedFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeCategory, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BankHomeCountry, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BankName, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BankNameT, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BankToLedgerExchgRateType, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BillingCycleDayNumber, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BillingCycleFrequencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BuName, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::CreditLimitAmount, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::CurrencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::EndDate, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::EnterpriseId, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::InstrumentTypeCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::LedgerCurrencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::LedgerName, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::LegalEntityName, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::LegalEntityNameT, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MaxPaymentLimit, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MinPaymentLimit, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MultiCurrencyAllowedFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::NetworkInstrumentIdentifier, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PaymentInstrumentAlias, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PaymentNetworkCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PaymentTermName, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PmtToBankExchgRateType, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PoolingEnabledFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::StartDate, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute1, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute2, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute3, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute4, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute5, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeCategory, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate1, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate2, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate3, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate4, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate5, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber1, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber2, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber3, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber4, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber5, ORA_CE_PAYMENT_INSTRUMENT_USE::BuName, ORA_CE_PAYMENT_INSTRUMENT_USE::CreateBusinessUnitName, ORA_CE_PAYMENT_INSTRUMENT_USE::EndDate, ORA_CE_PAYMENT_INSTRUMENT_USE::EnterpriseId, ORA_CE_PAYMENT_INSTRUMENT_USE::LedgerName, ORA_CE_PAYMENT_INSTRUMENT_USE::ORA_CE_PAYMENT_INSTRUMENT_INFORMATION.PaymentInstrumentAlias, ORA_CE_PAYMENT_INSTRUMENT_USE::StartDate -->
<!-- fscr-update-fields: ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::ApUseAllowedFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::Attribute5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeCategory, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeDate5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber1, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber2, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber3, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber4, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::AttributeNumber5, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BankToLedgerExchgRateType, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BillingCycleDayNumber, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::BillingCycleFrequencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::CreditLimitAmount, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::CurrencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::EndDate, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::InstrumentTypeCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::LedgerCurrencyCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MaxPaymentLimit, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MinPaymentLimit, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::MultiCurrencyAllowedFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::NetworkInstrumentIdentifier, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PaymentNetworkCode, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PmtToBankExchgRateType, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::PoolingEnabledFlag, ORA_CE_PAYMENT_INSTRUMENT_INFORMATION::StartDate, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute1, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute2, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute3, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute4, ORA_CE_PAYMENT_INSTRUMENT_USE::Attribute5, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeCategory, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate1, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate2, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate3, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate4, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeDate5, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber1, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber2, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber3, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber4, ORA_CE_PAYMENT_INSTRUMENT_USE::AttributeNumber5, ORA_CE_PAYMENT_INSTRUMENT_USE::CreateBusinessUnitName, ORA_CE_PAYMENT_INSTRUMENT_USE::EndDate, ORA_CE_PAYMENT_INSTRUMENT_USE::StartDate -->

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

## Joined ledger export context

An omitted LedgerName create helper remains blank in the candidate. The root
export reads the selected legal entity's primary-ledger join; the child export
reads its selected business unit's primary-ledger join. These are independent
export references, not input defaults or permission to alter a ledger. Resolve
exact unique read-only evidence for each selected context, show the expected
export values separately in the design, and bind the immutable observations.
Missing/ambiguous evidence stops before a candidate. The task reconciler checks
these two field-scoped expectations and rejects every other undeclared nonblank
addition to omitted create fields. Explicit helper inputs retain their existing
validation; update ownership, accounting blockers and preservation are unchanged.
Source: SRC-PI-JOINED-LEDGER-EXPORT and exact service VO joins.


## Source-backed export-local node sequences

NodeSequence is local to an FSM export, not a permanent business-object identifier. Both ORA_CE_PAYMENT_INSTRUMENT_INFORMATION and ORA_CE_PAYMENT_INSTRUMENT_USE map to CE_PAYMENT_INSTRUMENTS.xml at distinct hierarchy levels in the captured SetupBusinessObjectSD.xml (SHA-256 3be1ecd55a55957e19aeaba2ae030ba0a1f1806e6a2aead0ee4dcb990d2ec17f, FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261112.1800.S). The captured ConfigurationPackageAMHelper producer assigns request-scoped XML-node sequences (bytecode SHA-256 48bbb1782ef02e67a0337464a676a4dcf2211b4189199336b2fb2332b7f7aabe). XmlCSVAMImpl processes XML-file hierarchy levels before sequences. These captures do not establish deployed-pod binary parity or 26.10 live qualification.

Require positive sequence integers, exact object/path/type/column contracts, and no sequence collision within one XML file and hierarchy level. Independent template, current and verification exports may use different valid profiles, gaps or repeated numbers at different levels. Do not impose cross-level parent-before-child numbering. Preserve candidate metadata byte for byte from its validated current baseline; never rewrite a sequence to pass validation. Initial descriptor sequences remain provenance. Sources: SRC-PI-SEQUENCE-PRODUCER, SRC-PI-SEQUENCE-CONSUMER, SRC-PI-SEQUENCE-SEED and SRC-PI-SEQUENCE-LIVE.


## Conditional group-account identifier

For affected group-account after-images, ask for an explicit NetworkInstrumentIdentifier when absent or blank and reject the exact literal null. Never generate/default the ID. For creates and actual identifier/type changes, reject exact visible conflicts against another group alias in the baseline or complete requested graph, excluding the same exact target. Baseline-owned value swaps/reassignment are not qualified; ask for a separately reviewed design without inventing a temporary value. Preserve unchanged IDs on unrelated updates. Do not apply group-only rules to other types or infer case folding, trimming, precision units, a public resolver or complete global uniqueness. Fusion owns hidden records, collation, races and database errors. Source: SRC-PI-GROUP-IDENTIFIER-CONTRACT.
