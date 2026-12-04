---
skill_id: "erp.financials.receivables.manage-interest-tiers"
name: "Manage Interest Tiers Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Interest Tiers under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_INTEREST_TIERS"
task_name: "Manage Interest Tiers"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "Receivables product SME (user-confirmed)"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-interest-tiers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-interest-tiers/current/"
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
side_effects:
  - "Writes offline normalization, package, validation and reconciliation artifacts only to the output location selected by the governing workflow."
required_privileges: []
---

# Manage Interest Tiers Setup Task Guidance

<!-- fscr-supported-operations: create, update -->
<!-- fscr-evidence-unresolved-operations: delete, copy, cleanup -->
<!-- fscr-create-fields: IEX_AGING_BUCKET::AgingType, IEX_AGING_BUCKET::BucketName, IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::SetCode, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::BucketSequenceNum, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.BucketName, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET.SetCode, IEX_AGING_BUCKET_LINE_TRANSLATION::IEX_AGING_BUCKET_LINE.BucketSequenceNum, IEX_AGING_BUCKET_LINE_TRANSLATION::Language -->
<!-- fscr-update-fields: IEX_AGING_BUCKET::Description, IEX_AGING_BUCKET::Status, IEX_AGING_BUCKET_LINE::DaysStart, IEX_AGING_BUCKET_LINE::DaysTo, IEX_AGING_BUCKET_LINE::ReportHeading1, IEX_AGING_BUCKET_LINE::ReportHeading2, IEX_AGING_BUCKET_LINE::Type -->

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Interest Tiers` under `Receivables`.

Interest tiers define overdue-day ranges used in late-charge calculations. Charge schedules supply the amounts or percentages separately. Customer profile assignments and charge-schedule maintenance belong to their own tasks; a request mentioning customers does not change this task's canonical Financials / Receivables placement.

## Read Order and Execution Gate

1. Read the active Run Book and Data Loader contracts for orchestration, task inputs, immutable preview, approval, import, and later authorized status checks.
2. Load [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), and [dependency readiness](ora-resource/ora_dependency_readiness.md).
3. Load [defaulting](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [error handling](ora-resource/ora_error_handling.md).
4. Use the repository rule planner to check the [compiled registry](ora-resource/ora_rule_registry.json) against those Markdown sources. An incomplete or unreachable contract is a blocker; file presence is not readiness.

The Receivables product SME confirmed create and update support, portable identity, business-field ownership, explicit minimum create inputs, and preservation of omitted rows (SME-IT-C1–C5). The field allowlists above are bounded contracts, not permission to edit keys or audit history. Header AgingType remains insert-only under the captured service VO. DFF fields, blank-update behavior, Status codes and translation requirements/defaults/propagation remain unresolved. Report the affected missing contract and retain its blocker; do not infer unsupported operations or bypass a blocked rule through a direct import client.

No live import is authorized by this skill's existence, a static check, or an export. Task Hook validation and the active Data Loader's approval workflow govern any import. Preserve the existing task-level export route. Never retry a failed write automatically or promise atomic rollback or physical deletion without an established task contract.

## Offline Artifact Processing

When the governing workflow selects task-owned offline artifact processing, use the packaged functional descriptor and its declared command entrypoints. The helper normalizes reviewed inputs, validates exact template/current package shape and identity, builds deterministic candidate artifacts, and compares requested changes with fresh exported state. It does not authenticate, contact Fusion, upload or initiate an import.

An offline package is usable only after the applicable resource and dependency checks pass. Keep unresolved contract results visible; a generated artifact or a successful mechanical test does not qualify reference values, translation behavior, cleanup or cross-release compatibility. Use the active Run Book and Data Loader path for any later live action.

## Object and Identity Boundaries

The same-task FSM package contains an aging-bucket header, detail lines, and nested line translations. Derive member names, header order, data types, node paths, and CSV key prefixes from its exact template and metadata; reject short or extra-field rows and preserve trailing empty fields. A template's blank cells establish shape, not defaults.

| Package entity | Service model | Persistence and identity evidence |
|---|---|---|
| IEX_AGING_BUCKET | AgingBucketsVO / collections.aging.model.entity.AgingBucketsEO | AR_AGING_BUCKETS; EO AltKey ordered BucketName, SetId |
| IEX_AGING_BUCKET_LINE | AgingBucketLinesVO / AgingBucketLinesEO | AR_AGING_BUCKET_LINES_VL over AR_AGING_BUCKET_LINES_B; EO AltKey ordered BucketSequenceNum, AgingBucketId |
| IEX_AGING_BUCKET_LINE_TRANSLATION | AgingBucketLinesTranslationVO / AgingBucketLinesTranslationEO | AR_AGING_BUCKET_LINES_TL; captured EO key AgingBucketLineId, Language; mandatory SetId remains separate |

Physical IDs, declared EO keys, and portable CSV identity are distinct contracts. SME-IT-C2 confirms header matching by BucketName + SetCode; a child adds BucketSequenceNum within that parent; a translation adds Language within that line. Physical IDs are derived internally. Changing a key is not a rename, resequence or reparent operation in this scope. The import hook's SetCode-to-SetId lookup and remapping corroborate the source route; complete framework-helper failure details remain unresolved.

The underlying aging export is shared: its INTTIER exclusion is commented out. Select the intended Interest Tier records explicitly and preserve unrelated aging rows and translations. Do not infer that every row exported by this task is an Interest Tier. The similarly named InterestTierServiceAMImpl processes charge schedules and is not this package's import authority.

## Evidence and Release Boundary

The reviewed package was exported from Fusion release 11.13.27.01.0. Public documentation is Financials 26D; captured implementation evidence is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Compatibility with the selected 26.10 repository base is unverified. Do not widen these facts into a cross-release qualification claim.

The captured Receivables UI uses a different penaltyChargeSetup EO from the collections EO used by the reviewed FSM service path. UI filters and defaults do not establish FSM suppliedness or omitted-column defaults. All 62 distinct metadata attributes and the five ancestor-key CSV prefix columns are modeled separately, for 67 serialized-column rows. Audit/history values are system-owned under SME-IT-C3.

| Evidence | Bounded use |
|---|---|
| [Oracle Help: Interest Tiers](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/how-late-charges-are-calculated-using-interest-tiers.html) | Business purpose, Interest Tier/Past Due labels, day ranges and separate charge schedules |
| CS-AGING-AM-IMPL; AgingServiceAMImpl.java lines 174–343 | Aging XML migration path, set resolution call, primary-key remapping and error/commit handling |
| SRC-CODE-AGING-HEADER-EO; AgingBucketsEO.xml lines 656–716 | Header identity and conditional general-aging validators |
| SRC-CODE-AGING-CHILD-EOIMPL; AgingBucketLinesEOImpl.java lines 747–759 | Strict DaysStart less than DaysTo validation; remaining field rules stay bounded by their owning resource |

Source IDs refer to the reviewed authoring Source Register. Exact private source locations and capture hashes remain in developer evidence outside the deployed skill.

## Source-Backed Task Behavior

- Interest tiers describe overdue-day ranges; separate charge schedules own charge amounts or percentages. Source: PUB-HELP-INTEREST-TIERS. See design enforcement for the task boundary.
- The package represents one header with nested lines and line translations. The shared aging export can include unrelated aging records. Preserve those records; package membership does not make a row an Interest Tier. Sources: SRC-FSM-PACKAGE, CS-AGING-AM-IMPL.
- The captured line validator uses strict DaysStart less than DaysTo. Its applicability and the general-aging exceptions are recorded in design enforcement; do not generalize the exempt general-aging child-count rules into a tier-count restriction. Sources: SRC-CODE-AGING-CHILD-EO, SRC-CODE-AGING-CHILD-EOIMPL, SRC-CODE-AGING-HEADER-EO.
- Header validation can synthesize general-aging child rows when its iterator has no next row. Omission is therefore not a proven safe default. The separate Receivables UI defaults are not FSM import defaults. Sources: SRC-CODE-AGING-HEADER-EOIMPL, SRC-CODE-INTEREST-TIERS-UI-VO.
- Set, status, aging type, line type and translation-language validation have explicit partial resolver contracts. A documented public existence query does not prove task eligibility or permitted input values. Sources: PUB-REST-SET-ID-SETS, PUB-REST-LANGUAGES-LOV, SRC-CODE-AGING-HEADER-EO, SRC-CODE-AGING-CHILD-EO.
- The SME confirmed bounded create/update inputs and portable matching, including preservation of omitted rows. Blank-update semantics, Status codes, DFF behavior and translation requirements/defaults/propagation remain unresolved and block the affected capabilities. No reviewed source establishes physical deletion or atomic rollback. Sources: SME-IT-C1–C7, CS-AGING-AM-IMPL and the field-operation contracts.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_INTEREST_TIERS`
- task_name: `Manage Interest Tiers`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Interest Tiers` under `Receivables`.

## Setup Task Metadata

- Task name: `Manage Interest Tiers`
- Task code: `AR_MANAGE_INTEREST_TIERS`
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
- Functional area / Setup Object: `Receivables`
- Setup task name: `Manage Interest Tiers`
- Setup task code: `AR_MANAGE_INTEREST_TIERS`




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

Use the parent functional-area skill `erp.financials.receivables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
