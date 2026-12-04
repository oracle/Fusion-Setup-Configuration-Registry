---
skill_id: "erp.financials.payables.manage-distribution-sets"
name: "Manage Distribution Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Distribution Sets under the Payables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_DISTRIBUTION_SETS"
task_name: "Manage Distribution Sets"
parent_skill_id: "erp.financials.payables"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-distribution-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-distribution-sets/current/"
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

# Manage Distribution Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Distribution Sets` under `Payables`.

## Setup Task Skill Contract

- task_code: `AP_MANAGE_DISTRIBUTION_SETS`
- task_name: `Manage Distribution Sets`
- parent_skill_id: `erp.financials.payables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payables`
- functional_area_code: `FIN_PAYABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Distribution Sets` under `Payables`.

## Setup Task Metadata

- Task name: `Manage Distribution Sets`
- Task code: `AP_MANAGE_DISTRIBUTION_SETS`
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
- Functional area / Setup Object: `Payables`
- Setup task name: `Manage Distribution Sets`
- Setup task code: `AP_MANAGE_DISTRIBUTION_SETS`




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

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Source-backed task workflow

Read ora-resource/ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md, and ora_error_handling.md, then the compiled registry through the current task-node execution guide. Apply only a planned, ready graph. Reachable incomplete dependencies block readiness.

Support source-backed create and update for the owning header and nested lines. Preserve exact identities, independent field allowlists and unrelated data. Persisted header deletion is unsupported. Retirement uses a separately requested InactiveDate update; FSCR applies its create-only inactive-date guard. Project dialog labels do not establish extra CSV columns.

Run Book supplies inputs and owns orchestration. Data Loader owns package processing, immutable preview, candidate-bound approval, writes and reconciliation. Every import uses core.data-loader with FSM mode and empty businessObject; derive exact archive identity from ASM_SETUP_CSV_METADATA.xml. Export retains shared.setup-export.task-level-export. No artifact here grants import, contribution or production authority.

Unresolved project and transient field behavior is not a proven product prohibition. Explain the exact gap and apply only the active governed application-validation contract, with operation/field-specific disposition and warnings. It cannot override malformed data, proven-invalid values, immutable keys, audit ownership, unresolved identity, or absent approval.

## Source-Backed Task Behavior

- Support create and update for headers and their owning nested lines, with independent field operation allowlists and immutable identity on update.
- Validate signed decimal percentages without a 0..100 line cap; require at least one child, header total 0 or 100 and exact owning-line aggregate equality.
- Record the EO-owned create default 100, but require explicit header-total serialization until FSM omission behavior is qualified. Preserve explicit values and omitted update fields.
- Resolve exact BU/primary-ledger context and deterministic EnterpriseId through the reviewed pattern. Validate existing accounts read-only; ask before creation of a confirmed missing combination and disclose that effect in the normal Data Loader preview. Creation uses only the source-proven FSM import transform. Invalid or indeterminate account results block.
- Resolve newly supplied or changed Type1099 through the bundled seed repository first, then standard REST for unknown values. Follow [Income tax resolution policy](ora-resource/ora_reference_lookups.md#income-tax-resolution-policy). Preserve exact codes; resolve only unique descriptions. Leave blank optional values and unchanged existing values without a tax lookup. REST unavailability permits continuation with an explicit code and a visible validation warning; it does not turn a confirmed invalid value or ambiguous description into an acceptable value. Fusion remains the final validator during separately approved import.
- Keep project/transient field uncertainty explicit. The CSV has no named Project Number, Task Number, Expenditure Organization, Contract Number or Funding Source columns.
- Apply the FSCR create-only inactive-date guard; do not describe it as an FSM server restriction or extend it to updates.
- Reject persisted header deletion and delegate every approved import to the active Run Book/Data Loader contract.

## Descriptive flexfield attributes

AttributeCategory and Attribute1 through Attribute15 on headers and lines are supported for create and update. FSM validates configured DFF values during import. Pass each supplied value to FSM without changing its spelling, case or spacing. On update, a field that the requester does not supply keeps its existing value; omission does not clear it. Clear an existing value only when explicitly requested. Report Fusion validation errors without substituting values or retrying automatically. Normal type, identity, preservation, package and candidate-bound import approval rules still apply.

## BU and account preparation policy

Resolve an exact active BU and its primary ledger. Apply the shared Enterprise ID policy below: preserve matching exported update context; for creates, use one distinct nonblank export ID automatically, otherwise follow the shared policy: ask for ID on multiple exported IDs; try selected-BU CRM on missing ID, then ask for ID if unresolved. Do not claim the BU LOV returns EnterpriseId.

Automatically check each new line account and each changed account or effective ledger before candidate preparation; the user need not explicitly request this check. Preserve unchanged accounts on unrelated updates. The user supplies the account combination, not a numeric CCID. Use SOBName and ordered DistCcidSegments for read-only existing-account validation with DynamicInsertion=No. Do not split literal hyphen segment values or collapse internal blank slots. If authoritative evidence confirms absence, ask whether to create the exact combination. That intent does not authorize a write: the active Data Loader immutable preview and approval must explicitly include the creation effect. Only the source-proven Distribution Sets FSM import performs creation. Invalid or uncertain validation is a stop, not absence proof. Verify both the resulting account and the requested distribution-set state after any separately approved import.

<!-- fscr-supported-operations: create, update -->

<!-- fscr-create-fields: AP_DISTRIBUTION_SET::BuName, AP_DISTRIBUTION_SET::Description, AP_DISTRIBUTION_SET::DistributionSetName, AP_DISTRIBUTION_SET::EnterpriseId, AP_DISTRIBUTION_SET::InactiveDate, AP_DISTRIBUTION_SET::TotalPercentDistribution, AP_DISTRIBUTION_SET_LINE::AP_DISTRIBUTION_SET.BuName, AP_DISTRIBUTION_SET_LINE::AP_DISTRIBUTION_SET.DistributionSetName, AP_DISTRIBUTION_SET_LINE::Description, AP_DISTRIBUTION_SET_LINE::DistCcidSegments, AP_DISTRIBUTION_SET_LINE::DistributionSetLineNumber, AP_DISTRIBUTION_SET_LINE::PercentDistribution, AP_DISTRIBUTION_SET_LINE::SOBName, AP_DISTRIBUTION_SET_LINE::Type1099, AP_DISTRIBUTION_SET_LINE::ProjectAccountingContext, AP_DISTRIBUTION_SET_LINE::ExpenditureType, AP_DISTRIBUTION_SET_LINE::AccountDescription, AP_DISTRIBUTION_SET::AttributeCategory, AP_DISTRIBUTION_SET::Attribute1, AP_DISTRIBUTION_SET::Attribute2, AP_DISTRIBUTION_SET::Attribute3, AP_DISTRIBUTION_SET::Attribute4, AP_DISTRIBUTION_SET::Attribute5, AP_DISTRIBUTION_SET::Attribute6, AP_DISTRIBUTION_SET::Attribute7, AP_DISTRIBUTION_SET::Attribute8, AP_DISTRIBUTION_SET::Attribute9, AP_DISTRIBUTION_SET::Attribute10, AP_DISTRIBUTION_SET::Attribute11, AP_DISTRIBUTION_SET::Attribute12, AP_DISTRIBUTION_SET::Attribute13, AP_DISTRIBUTION_SET::Attribute14, AP_DISTRIBUTION_SET::Attribute15, AP_DISTRIBUTION_SET_LINE::AttributeCategory, AP_DISTRIBUTION_SET_LINE::Attribute1, AP_DISTRIBUTION_SET_LINE::Attribute2, AP_DISTRIBUTION_SET_LINE::Attribute3, AP_DISTRIBUTION_SET_LINE::Attribute4, AP_DISTRIBUTION_SET_LINE::Attribute5, AP_DISTRIBUTION_SET_LINE::Attribute6, AP_DISTRIBUTION_SET_LINE::Attribute7, AP_DISTRIBUTION_SET_LINE::Attribute8, AP_DISTRIBUTION_SET_LINE::Attribute9, AP_DISTRIBUTION_SET_LINE::Attribute10, AP_DISTRIBUTION_SET_LINE::Attribute11, AP_DISTRIBUTION_SET_LINE::Attribute12, AP_DISTRIBUTION_SET_LINE::Attribute13, AP_DISTRIBUTION_SET_LINE::Attribute14, AP_DISTRIBUTION_SET_LINE::Attribute15 -->

<!-- fscr-update-fields: AP_DISTRIBUTION_SET::Description, AP_DISTRIBUTION_SET::InactiveDate, AP_DISTRIBUTION_SET::TotalPercentDistribution, AP_DISTRIBUTION_SET_LINE::Description, AP_DISTRIBUTION_SET_LINE::DistCcidSegments, AP_DISTRIBUTION_SET_LINE::PercentDistribution, AP_DISTRIBUTION_SET_LINE::Type1099, AP_DISTRIBUTION_SET_LINE::ProjectAccountingContext, AP_DISTRIBUTION_SET_LINE::ExpenditureType, AP_DISTRIBUTION_SET_LINE::AccountDescription, AP_DISTRIBUTION_SET::AttributeCategory, AP_DISTRIBUTION_SET::Attribute1, AP_DISTRIBUTION_SET::Attribute2, AP_DISTRIBUTION_SET::Attribute3, AP_DISTRIBUTION_SET::Attribute4, AP_DISTRIBUTION_SET::Attribute5, AP_DISTRIBUTION_SET::Attribute6, AP_DISTRIBUTION_SET::Attribute7, AP_DISTRIBUTION_SET::Attribute8, AP_DISTRIBUTION_SET::Attribute9, AP_DISTRIBUTION_SET::Attribute10, AP_DISTRIBUTION_SET::Attribute11, AP_DISTRIBUTION_SET::Attribute12, AP_DISTRIBUTION_SET::Attribute13, AP_DISTRIBUTION_SET::Attribute14, AP_DISTRIBUTION_SET::Attribute15, AP_DISTRIBUTION_SET_LINE::AttributeCategory, AP_DISTRIBUTION_SET_LINE::Attribute1, AP_DISTRIBUTION_SET_LINE::Attribute2, AP_DISTRIBUTION_SET_LINE::Attribute3, AP_DISTRIBUTION_SET_LINE::Attribute4, AP_DISTRIBUTION_SET_LINE::Attribute5, AP_DISTRIBUTION_SET_LINE::Attribute6, AP_DISTRIBUTION_SET_LINE::Attribute7, AP_DISTRIBUTION_SET_LINE::Attribute8, AP_DISTRIBUTION_SET_LINE::Attribute9, AP_DISTRIBUTION_SET_LINE::Attribute10, AP_DISTRIBUTION_SET_LINE::Attribute11, AP_DISTRIBUTION_SET_LINE::Attribute12, AP_DISTRIBUTION_SET_LINE::Attribute13, AP_DISTRIBUTION_SET_LINE::Attribute14, AP_DISTRIBUTION_SET_LINE::Attribute15 -->

## Executable package checks

The task runtime validates the proposed final owning set, including retained lines, before building or accepting a package. A child-only change includes its unchanged existing header as a package dependency, with audit fields blank; it never invents a parent or a business update. Uploaded packages must contain the same parent closure and requested values. Integer line keys compare by numeric identity while retaining their CSV spelling. Row/value preservation is mandatory. Omitted update fields stay unchanged; an explicitly blank optional InactiveDate clears that field.

Runtime outputs are new files and cannot overwrite inputs, existing outputs or linked destinations, including failure reports. Use the physical Fusion environment for package validation; carry the authentication profile separately. Successful package metadata requires exact COMPLETED status. Import completion, request-bound chronology and fresh readback remain owned by the Run Book/Data Loader verification workflow; offline reconciliation alone does not establish live persistence.

## Create inactive-date policy

For a create with a nonblank InactiveDate, compare it with today's date from the
system clock. Use the configured IANA (Internet Assigned Numbers Authority) application time zone through optional
`applicationTimeZone` (for example `America/Los_Angeles`); when none is configured,
use the runtime's local system time zone. Do not request a date or evidence
reference from the user, and do not accept a supplied date as the current clock.
A configured invalid time zone must be corrected rather than silently ignored.
Reject dates before today; today and future dates pass this guard. Recheck the
clock during validation before packaging. Later reconciliation compares the
approved date with the persisted value without reapplying today's cutoff.
Runtime-local date is the default,
not a claim that Fusion's time zone was discovered.

This is the FSCR create-date policy corresponding to AP-810410; do not describe it as an FSM server restriction. Omitted or blank create dates and update/clear
operations do not trigger this create-only guard. Other validation still applies.

## EBS Migration to Fusion

Before processing this migration, read and apply the
[Common EBS Migration Rules](../SKILL.md#common-ebs-migration-rules).

### Source XML structure

Read every header record inside the outer XML collection tag `DistributionSetsVO` and every detail record within its nested XML tags `DistributionSetLinesVO`. The outer collection tag is a wrapper, not a distribution set record. Report header/line counts, populated fields, source identities, percentages and account contexts before preparing a candidate. Keep each line attached to its source parent. Do not truncate lines or borrow another Payables task's line-count limit.

### XML tag-to-CSV mapping

#### Header — `AP_DISTRIBUTION_SET.csv`

| EBS XML tag | Fusion CSV field | Treatment |
| --- | --- | --- |
| `DistributionSetName` | `DistributionSetName` | Same-name mapping; existing create/update rules apply. |
| `Description` | `Description` | Same-name mapping; existing create/update rules apply. |
| `TotalPercentDistribution` | `TotalPercentDistribution` | Same-name mapping; existing create/update rules apply. |
| `InactiveDate` | `InactiveDate` | Same-name mapping; existing create/update rules apply. |
| `AttributeCategory` | `AttributeCategory` | Same-name mapping; existing create/update rules apply. |
| `Attribute1` | `Attribute1` | Same-name mapping; existing create/update rules apply. |
| `Attribute2` | `Attribute2` | Same-name mapping; existing create/update rules apply. |
| `Attribute3` | `Attribute3` | Same-name mapping; existing create/update rules apply. |
| `Attribute4` | `Attribute4` | Same-name mapping; existing create/update rules apply. |
| `Attribute5` | `Attribute5` | Same-name mapping; existing create/update rules apply. |
| `Attribute6` | `Attribute6` | Same-name mapping; existing create/update rules apply. |
| `Attribute7` | `Attribute7` | Same-name mapping; existing create/update rules apply. |
| `Attribute8` | `Attribute8` | Same-name mapping; existing create/update rules apply. |
| `Attribute9` | `Attribute9` | Same-name mapping; existing create/update rules apply. |
| `Attribute10` | `Attribute10` | Same-name mapping; existing create/update rules apply. |
| `Attribute11` | `Attribute11` | Same-name mapping; existing create/update rules apply. |
| `Attribute12` | `Attribute12` | Same-name mapping; existing create/update rules apply. |
| `Attribute13` | `Attribute13` | Same-name mapping; existing create/update rules apply. |
| `Attribute14` | `Attribute14` | Same-name mapping; existing create/update rules apply. |
| `Attribute15` | `Attribute15` | Same-name mapping; existing create/update rules apply. |
| `OrgName` | `BuName` | Resolve the intended active Fusion business unit; ask when the mapping is ambiguous. |

#### Lines — `AP_DISTRIBUTION_SET_LINE.csv`

| EBS XML tag | Fusion CSV field | Treatment |
| --- | --- | --- |
| Header XML tag `OrgName` | `AP_DISTRIBUTION_SET.BuName` | Use the resolved owning header business unit. |
| Header XML tag `DistributionSetName` | `AP_DISTRIBUTION_SET.DistributionSetName` | Keep the exact owning header name. |
| `SetOfBooksName` | `SOBName` | Resolve the ledger in the mapped business-unit context. |
| `Segments` | `DistCcidSegments` | Split using the source Delimiter; preserve segment order and empty positions. |
| `DistributionSetLineNumber` | `DistributionSetLineNumber` | Same-name mapping; existing field rules apply. |
| `PercentDistribution` | `PercentDistribution` | Same-name mapping; existing field rules apply. |
| `Description` | `Description` | Same-name mapping; existing field rules apply. |
| `Type1099` | `Type1099` | Preserve the code under the existing income-tax resolution policy. |
| `ExpenditureType` | `ExpenditureType` | Pass the supplied string unchanged under the existing field contract. |
| `ProjectAccountingContext` | `ProjectAccountingContext` | Pass the supplied string unchanged under the existing field contract. |
| `AttributeCategory` | `AttributeCategory` | Same-name mapping; existing field rules apply. |
| `Attribute1` | `Attribute1` | Same-name mapping; existing field rules apply. |
| `Attribute2` | `Attribute2` | Same-name mapping; existing field rules apply. |
| `Attribute3` | `Attribute3` | Same-name mapping; existing field rules apply. |
| `Attribute4` | `Attribute4` | Same-name mapping; existing field rules apply. |
| `Attribute5` | `Attribute5` | Same-name mapping; existing field rules apply. |
| `Attribute6` | `Attribute6` | Same-name mapping; existing field rules apply. |
| `Attribute7` | `Attribute7` | Same-name mapping; existing field rules apply. |
| `Attribute8` | `Attribute8` | Same-name mapping; existing field rules apply. |
| `Attribute9` | `Attribute9` | Same-name mapping; existing field rules apply. |
| `Attribute10` | `Attribute10` | Same-name mapping; existing field rules apply. |
| `Attribute11` | `Attribute11` | Same-name mapping; existing field rules apply. |
| `Attribute12` | `Attribute12` | Same-name mapping; existing field rules apply. |
| `Attribute13` | `Attribute13` | Same-name mapping; existing field rules apply. |
| `Attribute14` | `Attribute14` | Same-name mapping; existing field rules apply. |
| `Attribute15` | `Attribute15` | Same-name mapping; existing field rules apply. |

`Delimiter` controls segment parsing; it has no separate CSV destination.
`Busgrpname` is source context, not a numeric EnterpriseId. Resolve EnterpriseId
under the existing explicit/current-run/fresh-export policy. Do not infer it
from the business-group label. Empty source values do not implicitly clear target values.

#### Project field boundaries

The Expenditure Type shown in the distribution line’s Project Information dialog uses `PJC_EXPENDITURE_TYPE_ID`. It is separate from the legacy `AP_DISTRIBUTION_SET_LINE.ExpenditureType` string column in the FSM CSV. Testing or saving the UI field is outside this FSM skill’s scope and does not establish support for importing the legacy CSV column. Do not add UI testing as a prerequisite for that column or substitute a PJC identifier for its value.

Pass supplied `ExpenditureType` strings unchanged to the same-named FSM CSV field for create and update. Do not look up, validate the business value, substitute an identifier, or require an unresolved-field override, field-specific warning or extra approval. Keep the ordinary string-type, identity, preservation, package and candidate-bound import approval checks. Fusion performs application validation during the approved import; report any rejection without substituting values or retrying automatically. An omitted update value preserves the existing value; clear it only when explicitly requested.

`ProjectName`, `TaskNumber` and `ExpOrgName` have no matching named columns in this task's current FSM CSV. When blank or absent, there is no populated project value to migrate and no extra decision is needed. If populated, preserve and disclose them and resolve the unsupported mapping before proceeding with the affected scope; never invent a destination column. `ProjectAccountingContext` is a separate existing CSV string field: retain a supplied value, including an explicit no-project flag, and pass it through normal create/update handling. Do not infer project IDs, map `InstanceNumber` to Project Number, or equate the legacy `ExpenditureType` column with a modern PJC identifier.

### Excluded fields

| Source field / XML tag | Reason | Treatment or decision required |
| --- | --- | --- |
| Child XML tag `VatCode` / EBS `VAT_CODE` | Documented as no longer used in EBS. | Omit even when populated; no separate Tax migration decision. Never map to Type1099. |

The reviewed EBS column definition identifies VAT_CODE as no longer used. Omit it even when populated, disclose the omission and preserve original values in the source. No separate Tax migration decision is required for this field under this policy. Never map it to `Type1099` or invent a replacement CSV column.

### Data transformations

#### Account delimiter and target context

Split `Segments` using that line's supplied `Delimiter` as a literal separator. Do not split every account on a hyphen: a dot-delimited account may contain literal hyphen segment values. Preserve all segment spelling, leading zeros, internal blanks and ordering; never treat a hyphen token as null without source-backed meaning and an explicit mapping decision. Reject a missing or unusable separator rather than guessing a COA layout. Serialize the ordered target segment slots using the existing newline `DistCcidSegments` contract and CSV quoting; do not place the display delimiter in the target value.

Source segment count and ledger name do not prove compatibility with the target COA. Validate the mapped account in the selected BU/primary-ledger context. If the target COA differs, obtain a reviewed segment/account mapping before generating the affected candidate. Keep the existing read-only account validation, authoritative-absence evidence, creation-intent question and separate FSM import approval. Never create accounts directly as an XML conversion shortcut.

#### Project accounting context

Treat `AP_DISTRIBUTION_SET_LINE.ProjectAccountingContext` as an ordinary optional string field for create and update. The task CSV includes this field; normal FSM application validation applies. Preserve the supplied string exactly. Do not invent a closed Yes/No value list, special lookup, uncertainty gate, extra approval or field-specific warning. Existing type, identity, parent, aggregate, preservation, package and candidate-bound import approval rules still apply.

For an unchanged existing value, omit the redundant field change and preserve the fresh baseline value as usual. Empty source XML does not implicitly clear an existing value. Keep source mappings in migration evidence. This handling does not turn the column into Project Number, Task Number or a PJC identifier, and does not alter the separate contracts for `ExpenditureType`, `InstanceNumber` or other project attributes.

AccountDescription is optional nonpersistent context. Pass a supplied string unchanged for create or update, without lookup, business-value validation, unresolved-field override or a persistence-match requirement. Keep ordinary string-type, identity, package, preservation and import approval checks. Do not promise that it changes the UI Combination Description.

### Data validation

#### Set identity and duplicate handling

Match sets by target `(BuName, DistributionSetName)` and lines by that exact parent plus `DistributionSetLineNumber`. The same set name in different BUs is valid and does not require a rename or merge. A repeated name across source organizations alone is not a source defect. Check for collisions after applying the actual BU mapping; multiple source organizations mapped into one BU can produce an identical target identity. Disclose those actual collisions and obtain a choice instead of silently combining records, selecting first/last, or overwriting target values. Keep enterprise-context resolution and existing immutable identity rules.

Use a fresh exact-task Fusion template and current-data export to distinguish creates, supported updates and already matching rows. An existing name is not automatic overwrite approval. Validate the proposed final owning set, including retained target children: at least one line, positive integral unique line identities, header total 0 or 100, and exact owning-line percentage equality. Preserve unrequested target fields and records. Include the unchanged target parent for child-only operations, with framework-owned audit fields blank, as required by the current package contract.

### User decisions and unresolved records

Apply the common decision rules to unresolved BU/ledger/account mappings,
collisions and unsupported fields described in this migration section.

### Import and verification

Prepare the candidate using this task's exact CSV headers and metadata. Keep the original XML, source-to-target mapping, omissions and user decisions as separate project evidence. Follow the active Run Book and core Data Loader approval workflow, then reconcile a fresh post-import task export against the requested mapped values and preservation requirements before claiming migration completion. Report deferred records or unqualified fields explicitly rather than describing partial scope as full-source migration.

## Shared Enterprise ID resolution

For creates and updates, follow the [Payables enterprise-context policy](../references/enterprise-context-resolution.md). Export first. Preserve the matching exported EnterpriseId for updates; resolve missing context only for creates. Run the shared `../scripts/resolve_enterprise_context.py` preflight before task normalization for any create needing Enterprise ID resolution. An unresolved result is a request for user input, not a failed import. The task adapter uses the same offline selection policy. Ship the Payables parent `scripts/` and `references/` directories with these task skills. Retain the existing task-specific reference checks, Data Loader preview/approval, and post-import reconciliation.
