---
skill_id: "hcm.global-payroll.hcm-extract.manage-hcm-extract-definitions"
name: "Manage HCM Extract Definitions Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage HCM Extract Definitions under the HCM Extract functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "HCM Extract"
functional_area_code: "ORA_HCM_EXTRACT"
task_code: "PER_MANAGE_EXTRACT_DEFINITION"
task_name: "Manage HCM Extract Definitions"
parent_skill_id: "hcm.global-payroll.hcm-extract"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObjects:
  - "Extract Definitions"
  - "Extract Data Groups"
  - "Extract Records"
  - "Extract Generate Formula"
  - "Extract Delivery Options"
  - "Extract Attributes"
  - "Extract Generate All Formulas"
  - "Extract Compile All Formulas"
  - "Delete Extract Definition"
  - "Delete Extract Data Group"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/hcm-extract/manage-hcm-extract-definitions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/hcm-extract/manage-hcm-extract-definitions/current/"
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
    - "11.13.27.01.0 or later"
side_effects: []
required_privileges: []
---

# Manage HCM Extract Definitions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage HCM Extract Definitions` under `HCM Extract`.

## Setup Task Skill Contract

- task_code: `PER_MANAGE_EXTRACT_DEFINITION`
- task_name: `Manage HCM Extract Definitions`
- parent_skill_id: `hcm.global-payroll.hcm-extract`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `HCM Extract`
- functional_area_code: `ORA_HCM_EXTRACT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including extract and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute HCM_EXT_DEF.LOOKUP_RELEASE
and HCM_EXT_DEF.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at HCM_EXT_DEF.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business objects.

1. Confirm that `Extract Definitions`, `Extract Data Groups`, `Extract Records`, `Extract Generate Formula`, `Extract Delivery Options`, `Extract Attributes`, `Extract Generate All Formulas`, `Extract Compile All Formulas`, `Delete Extract Definition`, `Delete Extract Data Group`, `Delete Extract Record` are the exact registered Data Loader business objects.
2. Generate the default editable XLSX samples through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "Extract Definitions" \
     "Extract Data Groups" \
     "Extract Records" \
     "Extract Generate Formula" \
     "Extract Delivery Options" \
     "Extract Attributes" \
     "Extract Generate All Formulas" \
     "Extract Compile All Formulas" \
     "Delete Extract Definition" \
     "Delete Extract Data Group" \
     "Delete Extract Record" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep each business object's generated workbook set together:
   - editable sample workbook
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbooks as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage HCM Extract Definitions` under `HCM Extract`.

## Setup Task Metadata

- Task name: `Manage HCM Extract Definitions`
- Task code: `PER_MANAGE_EXTRACT_DEFINITION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using Extract Definitions, Extract Delivery Options, Extract Data Groups, Extract Records, Extract Attributes, Extract Generate All Formulas, Extract Compile All Formulas as the Business Objects.

## Extract Definitions Data Loader Create Guidance

For extract definition creation from current user input, generate a Data Loader source artifact for the registered business object `Extract Definitions`.

For scratch Extract Definition creation, check the availability of the supplied `DefinitionName` as soon as the name is available. Call the `extractDefinitions` collection action `checkDuplicateDefinitionName` before resolving Extract Type, Enhanced Extract mode, metadata, LOV values, or generating source artifacts. A populated `result.DefinitionName` means the name already exists; stop and ask the user for a different Extract Definition Name. An empty `result` object means the name is available and scratch creation may continue. Apply this prevalidation only to scratch Extract Definition creation. Do not execute it for standalone child creation, existing-artifact import, update, delete, or post-create operations. When the user supplies a different name, discard the previous availability evidence and run the check again.

For extract block/data group creation from current user input, generate a Data Loader source artifact for the registered business object `Extract Data Groups` with top discriminator `extractBlocks`.

For extract data group filter criteria creation from current user input, generate a Data Loader source artifact for the registered child business object `Extract Data Group Filter Criteria` with discriminator `ExtractBlockCriteria` under `extractBlocks`.

For extract record creation from current user input, generate a Data Loader source artifact for the registered business object `Extract Records` with top discriminator `extractRecords`.

For extract data element/attribute creation from current user input, generate a Data Loader source artifact for the registered business object `Extract Attributes` with top discriminator `extractDataElements`.

For extract delivery option creation from current user input, generate a Data Loader source artifact for the registered business object `Extract Delivery Options` with top discriminator `extractDeliveryOptions`.

Plan scratch creation by execution level before packaging. When the request contains zero or one block, retain the existing Level-1 creation flow. When the request contains more than one block, use a Level-0 creation set followed by Level 1. Level 0 contains `extractDefinitions.dat`, including requested `ExtractParameter` children, and `extractBlocks.dat`, including every requested block and any requested `ExtractBlockCriteria` rows. Level 1 contains `extractBlocks.dat` with only the requested hierarchy's `ExtractBlockLink` rows, `extractRecords.dat` with generated hierarchy records and user-defined records, and every other supported requested creation artifact, including data elements and delivery options. Generate exactly one ZIP per applicable level.

After Level 0 is uploaded and initiated, poll its Data Loader status to terminal success. Do not use a fixed delay. Before Level-1 generation, resolve the persisted extract definition by `DefinitionName`, resolve every requested block by exact `BlockName`, and retain the mapping `DefinitionName + BlockName -> ReportBlockId`. Stop if Level 0 fails or if any block is absent or ambiguous. Do not ask the user for generated block IDs.

For every non-root block, generate one `ExtractBlockLink` row owned by the child block and one hierarchy `extractRecords` row owned by its immediate parent. The link binds the child `ReportBlockId` to the immediate `ParentBlockId`. The hierarchy record binds the immediate parent's `ReportBlockId` to the child's `NextBlockId`. The root block has neither row. Validate that the requested hierarchy has exactly one root, unique block names, one parent per non-root block, no cycles, and no disconnected blocks.

Plan execution levels from the operations and extract structure included in the user request. Use Level 1 for extract creation with zero or one block. Use Level 0 followed by Level 1 when extract creation contains multiple blocks. When the requested operations include Generate All Formulas and Compile All Formulas, append Level 2 after the applicable creation levels complete successfully. A subsequent request for Generate All Formulas and Compile All Formulas resumes at Level 2 after the preceding creation levels for the extract are verified as successfully completed.

For Level 2, generate source artifacts for the registered RAW_REST business objects `Extract Generate All Formulas` with top discriminator `generateAllFormulas` and `Extract Compile All Formulas` with top discriminator `compileAllFormulas`. Resolve `ExtractDefinitionId` from the created extract definition using `extractDefinitions` by `DefinitionName`. When a request-level `Session-LDGID` is established, send that value as the `Session-LDGID` HTTP header on this lookup; when no request-level value exists, omit the header. Generate `generateAllFormulas.dat` and `compileAllFormulas.dat`, package both into the same Level-2 ZIP, preview that ZIP, and proceed through approval/upload/initiation.

Resolve live Data Loader metadata through `core.data-loader` before source generation. Use the resolved top discriminator, field names, required fields, conditional fields, accepted source format, and payload behavior.

For definition-only scratch creation, include only the root `Extract Definitions` section unless child-object input is explicitly supplied or live metadata requires child rows.

For scratch extract definition creation, generate `extractDefinitions` DAT rows with `DefinitionName`, `BaseDefinitionName`, `DateStart`, `ExtractTypeCode`, `AttributeNineteen`, `ChangesOnlyFlg`, `FreezeStatus`, `UnfreezeComments`, `XmlTagName`, conditionally `EnhancedExtract`, conditionally `Session-LDGID`, and `RestAction`. Derive `BaseDefinitionName` from `DefinitionName` unless supplied. Derive `XmlTagName` from `DefinitionName` unless supplied. Generate `ExtractTypeCode` from the resolved extract type lookup code, and generate `AttributeNineteen` from the resolved consumer lookup code when consumer is required.

After resolving `ExtractTypeCode`, determine whether the definition is Normal or Enhanced. The Enhanced-capable extract type codes are `BENCARRIER`, `FULLPRF`, `HRAR`, `ORA_RECAR`, `PAYINT`, and `PAYROLLAR`. When the user explicitly requests an Enhanced Extract, do not call the `EXT_TYPE_<ExtractTypeCode>` configuration lookup; require one of those supported type codes and generate `EnhancedExtract=ORA_FULL_EXTRACT`. When the user does not specify a mode, treat all other extract types as Normal. For an Enhanced-capable type, resolve the live `ORA_HEX_EXTRACT_SYSTEM_DEFAULTS` configuration group and its `EXT_TYPE_<ExtractTypeCode>` feature through `resolve_enhanced_extract_mode`. Use the effective `ParamFeatureValue` and `ParamFeatureValueMeaning`: `HEX_V2` and `2.0` select Enhanced, while `HEX_V1` and `1.0` select Normal. Do not use `ParamFeatureDefaultValue` or `DefaultValueMeaning` as the effective selection. Generate `EnhancedExtract=ORA_FULL_EXTRACT` only for the final Enhanced mode and omit `EnhancedExtract` for Normal mode.

Accept `Session-LDGID`, `Session LDGID`, `Session LDG ID`, `Session Legislative Data Group ID`, `LDGID`, `LDG ID`, `Legislative Data Group ID`, and `Legislative Data Group Identifier` as case-insensitive, whitespace-tolerant input names for the extract session LDG context. Collect all values supplied through these aliases across the current request and require every explicit value to be a positive numeric identifier. Repeated occurrences of the same value establish one request-level `Session-LDGID`; multiple different values stop execution before source generation. When no value is supplied, omit `Session-LDGID` from every generated section. An LDG name or the phrase `Legislative Data Group` without an ID is not an identifier. Treat the exact technical attribute `LegislativeDataGroupId` separately because the live template exposes it independently.

When a request-level `Session-LDGID` is established, preserve that same value across every Level-0, Level-1, and Level-2 operation in the current request. For ADF_REST DAT sections, generate `Session-LDGID` only when the live UCM template exposes that exact attribute. For RAW_REST business objects, inspect `MetadataOverride.Headers` independently of the DAT template. When it declares `Session-LDGID`, bind the request-level value as the HTTP header for the action. Do not infer that the header is unsupported merely because the UCM DAT template does not expose a `Session-LDGID` column. Individual objects, children, and Level-2 actions must not independently resolve, default, or override the request-level value.

For custom extract parameter creation, generate an `ExtractParameter` child section within `extractDefinitions.dat`. Use `DefinitionName` as the metadata-supported parent reference. Require the parameter name and data type, resolve the data type through `resolve_extract_parameter_data_type_lov`, and apply parameter naming rules and defaults before source generation. Apply the request-level `Session-LDGID` contract to the `extractDefinitions` root row and every requested `ExtractParameter` child row.

Include required fields, supplied optional values that are part of the task-standard field set, and applicable defaults. Keep requested `ExtractParameter` rows with their parent `extractDefinitions` section in the same applicable ZIP.

For Extract Definition updates, resolve the target by exact `DefinitionName`, then generate the `extractDefinitions` row using the resolved `ExtractDefinitionId` and `RestAction=PATCH`. Include `DefinitionName` only when required by the live Data Loader template. The supported update fields are `XmlTagName`, `Description`, `FreezeStatus`, and `UnfreezeComments`. Include only fields requested for modification.

For Extract Parameter updates, resolve the child by exact `ParameterName` beneath the resolved definition, then generate the `ExtractParameter` row using the resolved `ExtractDefinitionId` and `ExtractParameterId`. Include `DefinitionName` and `ParameterName` only when required by the live Data Loader template. Generate `RestAction=PATCH`. The supported update fields are `XmlTagName`, `DataType`, `Description`, `DisplayFlg`, `ParameterDisplayType`, `ParameterLookup`, `DefaultType`, and `DefaultValue`.

For Extract Block updates, resolve the parent definition by exact `DefinitionName`, then resolve exactly one block by exact `BlockName` within that definition. Generate the `extractBlocks` row using the resolved `ReportBlockId` and `RestAction=PATCH`. The supported block fields are `XmlTagName`, `Description`, `MultiThreadActType`, and `MultiDbiId`. Enable Object Snapshot is a requested block update stored as `AttributeTwentyTwo=Y` or `N` in the companion `extractDefinitions` PATCH row. It is available only when the resolved block has a nonempty `MultiThreadActType`; omit `AttributeTwentyTwo` when snapshot is not requested. Generate `ValidStatus=N` in the companion definition row for every block update. Do not generate `ObjectVersionNumber`.

When an Extract Block update includes Threading Action Type or Threading Database Item Group, resolve the definition flow and verify that no Extract Run exists for its `BaseFlowId`. Threading values are updateable only before the extract has run. Resolve Threading Action Type through `PER_EXT_THREAD_ACTIONS`. Resolve Threading Database Item Group through `extractThreadingDBIsLOV` within the resolved block user entity and generate the selected row's `DatabaseItemId` into `MultiDbiId`; `DbiGroupId` remains lookup context and is not the persisted block value. When `MultiThreadActType=O`, require `MultiDbiId`. Preserve existing threading values when neither threading field is requested.

When an Extract Block update includes filter criteria, resolve the existing `ExtractBlockCriteria` child and retain its `ReportCriteriaId` and effective-date key. Support formula-based criteria through `BlockCriteriaFormulaId` and expression-based criteria through `CriteriaFlg`, `CriteriaClob`, `DisplayCriteriaExpressionClob`, `EffectiveStartDate`, and `EffectiveEndDate`; use the live template-supported PATCH or replacement operations. When it includes a block-link database-item change, resolve the existing `ExtractBlockLink` child and retain `ExtractBlockLinkId`; support `ParentBlockDatabaseItemId` and `BlockDatabaseItemId` without treating those values as hierarchy reparenting.

For Extract Record updates, resolve the parent definition by exact `DefinitionName`, resolve the parent block by exact `BlockName` within that definition, then resolve exactly one record by exact `RecordName` within that block. Generate the `extractRecords` row using the resolved `ReportRecordId`, resolved `EffectiveStartDate` and `EffectiveEndDate`, `effectiveOf=RangeStartDate=<resolved-EffectiveStartDate>;RangeMode=CORRECTION`, and `RestAction=PATCH`. The supported record fields are `Sequence`, `XmlTagName`, `Description`, `HideFlg`, and `RequiredFlg`. Include only fields requested for modification and omit `ObjectVersionNumber`.

Every Extract Record update generates one companion `Extract Generate Formula` action row using the same resolved `ReportRecordId`, DAT operation `MERGE`, and `RestAction=POST`. Resolve its live RAW_REST metadata and require the registered action URL `/resources/11.13.18.05:9/extractRecords/{ReportRecordId}/action/generateExtractFormula`, an empty JSON payload schema, and the mandatory action media headers. Bind `Effective-Of=RangeStartDate=<resolved-EffectiveStartDate>` when the live `MetadataOverride.Headers` declares that header. Generate `ValidStatus=N` in the companion `extractDefinitions` PATCH row. Package the applicable `extractDefinitions.dat`, `extractRecords.dat`, and `Extract Generate Formula.dat` files in one update ZIP; live processing order must place `Extract Generate Formula` after `Extract Records`.

A requested update must resolve its current Fusion target before source generation. Resolve an existing Extract Definition by exact `DefinitionName` and require exactly one matching row. For an Extract Parameter update, resolve the parent definition first, then resolve exactly one `ExtractParameter` child by exact `ParameterName` under that definition. For an Extract Block update, resolve the definition first, then the exact block and any requested criteria or link child. For an Extract Record update, resolve the definition, exact parent block, and exact record in that order. Verify `EditableFlg=Y` when a resolver returns that attribute. Reuse the established request-level `Session-LDGID` on every update lookup when supplied. Carry the resolved `ExtractDefinitionId`, `ExtractParameterId`, `ReportBlockId`, `ReportCriteriaId`, `ExtractBlockLinkId`, and `ReportRecordId` into generated DAT sections when applicable. The resolved identifiers are the authoritative PATCH identity. Names remain lookup and verification context and must not replace them.

A supplied update value replaces the current value. An explicit clear is generated only for a supported nullable field. An omitted update field preserves its current value. When definition and parameter updates are requested together, generate both sections in `extractDefinitions.dat` in parent-before-child order. For a block update, generate `extractDefinitions.dat` for the companion definition state and generate `extractBlocks.dat` only when block, criteria, or link values change; a snapshot-only update contains no empty block DAT. For a record update, keep the record PATCH, formula-generation action, and companion definition state in one update ZIP. Package all applicable update DAT files in one update ZIP. A parameter-only update contains the required parent reference and parameter identity without generating unrelated Extract Definition changes. Apply creation defaults only to creation rows.

For Delete Extract, require `DefinitionName` and resolve exactly one existing Extract Definition before metadata lookup or source generation. Generate a `Delete Extract Definition` source row using the resolved `ExtractDefinitionId`, DAT operation `MERGE`, and `RestAction=POST`. Bind the established request-level `Session-LDGID` as the action header when supplied and declared by the live `MetadataOverride.Headers`. The dedicated action source contains only the resolved identifier and fields required by its live contract.

For Delete Extract Block, require `DefinitionName` and `BlockName`. Resolve exactly one Extract Definition by exact `DefinitionName`, then resolve exactly one block by exact `BlockName` within that definition. Generate one `Delete Extract Data Group` source row using the resolved `ReportBlockId`, DAT operation `MERGE`, and `RestAction=POST`. Bind the established request-level `Session-LDGID` as the action header when supplied and declared by the live `MetadataOverride.Headers`. Stop before metadata lookup when the block cannot be resolved uniquely within the requested Extract Definition.

For Delete Extract Record, require `DefinitionName`, `BlockName`, and `RecordName`. Resolve exactly one Extract Definition by exact `DefinitionName`, exactly one block by exact `BlockName` within that definition, and exactly one record by exact `RecordName` within that block. Generate one `Delete Extract Record` source row using the resolved `ReportRecordId`, DAT operation `MERGE`, and `RestAction=POST`. Bind the established request-level `Session-LDGID` as the action header when supplied and declared by the live `MetadataOverride.Headers`. Stop before metadata lookup when the block or record cannot be resolved uniquely within its resolved parent.

For Delete Parameter, require `DefinitionName` and `ParameterName`. Resolve the parent definition first, then resolve exactly one `ExtractParameter` child beneath that definition. Generate the `ExtractParameter` source row using the resolved `ExtractDefinitionId`, resolved `ExtractParameterId`, DAT operation `DELETE`, and `RestAction=DELETE`. Include names only when required by the live template and bind the request-level `Session-LDGID` when supplied and supported.

For delete operations, names are lookup and verification context, and the resolved identifiers are the authoritative execution identity. Pass the validated source and task-rule results to the retained `core.data-loader` session. `core.data-loader` owns source capture, immutable preview, contextual approval, upload, initiation, and status handling. This task performs no direct Fusion or ADF REST mutation.

For block/data group scratch creation, resolve live Data Loader metadata for `Extract Data Groups` before source generation. The registered top discriminator is `extractBlocks`. Resolve the root `extractBlocks` section and, when hierarchy input is present, the `ExtractBlockLink` child section. Keep block and criteria rows in Level 0 for a multi-block request and keep link rows in Level 1.

For `Extract Data Groups` root source generation, use the latest live `extractBlocks` contract to shape the DAT source, but do not treat every metadata-required field as user readiness input. Classify each required/key field as user input, resolved lookup value, task-local default, generated artifact value, template-only value, or feature-conditional value before blocking.

For scratch block/data group creation, generate `extractBlocks` DAT rows with `DefinitionName`, `BlockName`, `BaseBlockName`, `BlockUserEntityId`, `MainBlockFlg`, `XmlTagName`, conditionally `Session-LDGID`, and `RestAction`. Derive `BaseBlockName` from `BlockName` unless supplied. Resolve `BlockUserEntityId` only through `extractBlockUserEntitiesLOV` before source generation. Classify the supplied user-entity value before lookup: query a positive numeric value through `UserEntityId`; query a no-whitespace technical name ending in `_UE`, case-insensitively, through `BaseUserEntityName`; query other text through `UserEntityName`. Require exact equality on the selected field. If an exact name query completes successfully with zero rows, query the alternate declared name field. If both exact name queries complete successfully with zero rows, perform one bounded `limit=500` collection lookup and apply the exact-first, single-unambiguous-candidate rule. Never begin user-entity resolution with an unfiltered collection request, and never interpret a timeout, authorization failure, or transport failure as an empty result. Resolve database item values only through `extractThreadingDBIsLOV` after the parent block user entity is resolved. Query `extractThreadingDBIsLOV` with the parent block `UserEntityId` and the supplied DBI label or ID first; if no exact row is returned, retry within the same `UserEntityId` scope and allow one unambiguous normalized candidate. When `MultiThreadActType=O`, generate the resolved `DatabaseItemId` into `MultiDbiId`.

For extract data group filter criteria creation, require `DefinitionName`, `BlockName`, and a filter criteria expression. Resolve the parent block from `DefinitionName` and `BlockName`; do not ask the user for `ReportBlockId`, `ReportCriteriaId`, or `ExtractDefinitionId`. Generate `ExtractBlockCriteria` rows only when the live `Extract Data Groups` Data Loader template exposes both `extractBlocks` and `ExtractBlockCriteria` `METADATA` sections. Include the request-level `Session-LDGID` when supplied and exposed by the child section. Generate `CriteriaFlg=C` for expression-based criteria, `EffectiveStartDate` from the parent extract `DateStart` unless supplied, `EffectiveEndDate=4712-12-31` unless supplied, and `RestAction=POST`. Classify the supplied criteria expression before source generation as plain UI expression, tokenized display CLOB, or executable criteria CLOB. Transform plain UI expressions into both generated CLOB fields; use tokenized display CLOB directly only for `DisplayCriteriaExpressionClob` and generate `CriteriaClob`; use executable criteria CLOB directly only for `CriteriaClob` and generate `DisplayCriteriaExpressionClob` only when every referenced column maps unambiguously to a resolved DBI. For CLOB-backed criteria, keep scalar `Criteria` and `DisplayCriteriaExpression` empty.

Plain UI criteria may be generated without calling item-level criteria actions when every referenced DBI, operator, connector, and value resolves unambiguously. Generate the executable `CriteriaClob` from the resolved DBI SQL column/expression mapping and generate `DisplayCriteriaExpressionClob` from the resolved DBI token/operator/value sequence. Do not block solely because `calculateCriteria` or `validateAdvancedCriteria` requires an existing criteria item.

Generated filter criteria CLOBs must use the Fusion Extracts advanced-criteria storage format. `CriteriaClob` must use the resolved SQL expression for each DBI, such as `per.person_number`, not the DBI token such as `PER_EXT_PER_PERSON_NUMBER`. Date literals in executable criteria must use the Extracts date helper format observed from Fusion, for example `FF_FUNC.TD('01-01-1999')`, not `TO_DATE(...)`, unless live metadata for that DBI explicitly proves another expression. `DisplayCriteriaExpressionClob` must be fully tokenized as brace-delimited DBI/operator/value/connector tokens, for example `{PER_EXT_PER_PERSON_NUMBER}{Is Like}{'111%'}{And}{PER_EXT_PER_START_DATE}{>}{'01-01-1999'}`. Free text such as `IS LIKE`, `AND`, or unbraced values must not appear outside braces in `DisplayCriteriaExpressionClob`.

Before preview, validate and rectify generated criteria CLOBs. If a generated `CriteriaClob` contains DBI tokens, `TO_DATE(...)`, copied plain UI text, or unresolved SQL expressions, regenerate it from the resolved DBI SQL-expression evidence. If generated `DisplayCriteriaExpressionClob` is not a complete brace-token sequence, regenerate it from the resolved DBI/operator/value/connector evidence. Stop before preview only when the required DBI SQL expression or token evidence is missing or ambiguous.

For every scratch `extractRecords` row, generate the common record fields `DefinitionName`, `BlockName`, `RecordName`, `BaseRecordName`, `TypeCode`, `EffectiveStartDate`, `EffectiveEndDate`, `Sequence`, `XmlTagName`, conditionally `Session-LDGID`, and `RestAction`. Derive `BaseRecordName` from `RecordName`, generate `EffectiveStartDate` from the parent extract definition `DateStart`, generate `EffectiveEndDate=4712-12-31`, derive `XmlTagName` from `RecordName`, allocate `Sequence` within the parent block, and generate `RestAction=POST`. Preserve supported user customizations after validation. Apply additional fields and generation rules for the resolved record type.

For a Detail record, generate `TypeCode=D`, `ProcessCode=FF`, `FlexStructureCode=<RECORD_NAME_TAG>`, `HideFlg=N`, and `RequiredFlg=N`, preserving supported validated customizations.

For each non-root block in a multi-block request, generate a hierarchy record in `extractRecords.dat` with the common record fields and `TypeCode=O`, `RecordName=<child-block-name>_h`, `BaseRecordName=<child-block-name>_h`, `XmlTagName=<child-block-name>_h`, `ReportBlockId=<resolved immediate parent block ID>`, and `NextBlockId=<resolved child block ID>`. Allocate sequence values across hierarchy and user-defined records together within each parent block; do not restart each category at `5`.

For scratch extract data element creation, generate `extractDataElements` DAT rows with `DefinitionName`, `BlockName`, `RecordName`, `DataElementName`, `XmlTagName`, `ShortCode`, `InformationColumn`, `InformationLabel`, `HideFlg`, `RequiredFlg`, `DbiGroupId`, `DataType`, `TypeCode`, `ContextFlg`, `UIHideFlg`, `AttributeTwentyFive`, `StartDate`, conditionally `Session-LDGID`, and `RestAction`. Resolve DBI-backed data element identity through `userEntityDatabaseItems` filtered by the parent block user entity: `q=UserEntityId=<parent block user entity id>`. Generate `DbiGroupId` from the resolved row. Require `DataType` from the user for DBI-backed data elements and validate it as `N`, `D`, or `T`. For DBI-backed data elements, generate `TypeCode=F`. Default `DataElementName` from the resolved DBI/group name unless the user explicitly supplied `DataElementName`. Final `extractDataElements` DAT output must be constrained to the task-standard field set and must omit empty, template-only, optional, unresolved, or non-standard fields.

For scratch extract delivery option creation, generate `extractDeliveryOptions` DAT rows with `DefinitionName`, `DeliveryOptionName`, `BaseDeliveryOptionName`, `DeliveryTypeNew`, `OutputType`, `OutputName`, `DateFrom`, conditionally `Session-LDGID`, and `RestAction`. Treat `ExtractDefinitionId` as the metadata-supported foreign key resolved from `DefinitionName`, not as a user-supplied value. Derive `BaseDeliveryOptionName` from `DeliveryOptionName` unless supplied. Default `OutputType=XML` when not supplied. Default `OutputName` from `DeliveryOptionName` when not supplied. Default `DateFrom` from the parent extract definition `DateStart`. Default `RestAction=POST`.

For `generateAllFormulas` and `compileAllFormulas`, generate DAT rows using only the fields exposed by their live UCM templates: `ExtractDefinitionId` and `RestAction`. Resolve `ExtractDefinitionId` only after Level 1 has completed successfully. Generate `RestAction=POST`. When the request contains a `Session-LDGID` and the live `MetadataOverride.Headers` for either RAW_REST business object declares `Session-LDGID`, bind the same request-level value as the HTTP header for that action. Do not add `Session-LDGID` as a DAT column when the live UCM template does not expose it.

For scratch delivery option creation, require the user to explicitly supply delivery type. Only `NONE` is supported. Stop before source generation when delivery type is missing or anything other than `NONE`. For output type, support only `DATA` and `XML`; stop before source generation when another output type is supplied. For delivery type `NONE`, generate `ExtractDeliveryOptionDetail` child rows with parent context, `OptionType`, conditionally `Session-LDGID`, and `RestAction` for each default option type: `BURSTING`, `FILE_NAME_DE`, `KEY`, `LOCALE`, `OBJECT_ID`, `OBJECT_TYPE`, `SYSTEM_DOCUMENT_TYPE`, `TIMEZONE`, and `ZIP`. Generate `OptionValue` only when the user provides a supported option-specific value; otherwise leave it blank/null.

For live creation requests, prepare one combined upload ZIP for every applicable execution level. Validate each DAT source independently, enforce level membership, and bind each preview and approval to that level's ZIP fingerprint. Use `Extracts-L0-<sanitized-extract-name>-<numeric-datetime>.zip`, `Extracts-L1-<sanitized-extract-name>-<numeric-datetime>.zip`, and `Extracts-L2-<sanitized-extract-name>-<numeric-datetime>.zip`. Sanitize only for filename safety while preserving the user-facing extract name.

For scratch root-only source generation, do not include optional metadata-exposed attributes merely because they appear in the template or schema. Generate only required fields, user-supplied fields, task-local defaults, and resolved conditional fields. Treat optional LOV-backed attributes as blocked unless their LOV contract and generated value are explicitly resolved.

For `Extract Definitions` scratch creation, generate `DateStart` as `YYYY-MM-DD`.

Resolve Extract Type through the `PER_EXT_TYPES` lookup and generate the resolved `LookupCode`. Match by exact `LookupCode` or `Meaning` first; when no exact match exists, allow a single unambiguous returned candidate whose meaning or code contains, starts with, or token-matches the user value.

Resolve Consumer through `resolve_extract_consumer_lov` when required, using the same exact-first, single-candidate fallback rule. Generate the resolved Consumer `LookupCode` into `AttributeNineteen` for the `Extract Definitions` source artifact. Carry resolver evidence through preview: selected extract type, consumer lookup type, supplied consumer value, resolved `LookupCode`, resolved `Meaning`, and match mode.

Apply task-local defaults from `ora-resource/ora_defaulting_rules.md` before dependency readiness and source generation. Generated DAT rows must include applicable defaults when the field is part of the task standard and metadata exposes the attribute.

Use only the resolvers declared in the Manage HCM Extract Definitions task contract. Resolver output must come from task-declared metadata endpoints, task-declared LOV endpoints, task-local defaults, or current user input. Validation confirms conformance to the task-defined source contract; validation failures stop the flow before preview and are not used to discover alternate endpoints, infer values from existing rows, or reshape business semantics.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `HCM Extract`
- Setup task name: `Manage HCM Extract Definitions`
- Setup task code: `PER_MANAGE_EXTRACT_DEFINITION`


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

Use the parent functional-area skill `hcm.global-payroll.hcm-extract` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
