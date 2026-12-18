# Manage Positions Input Validation

## Purpose

Defines required inputs, conditional requirements, field checks, and validation routing for Manage Positions.

## Table of Contents

- Required Groups
- Dependency-Aware Validation
- Field Validation
- Synthetic Examples
- Task Nodes

Shared reuse: `core.data-loader` owns immutable ZIP preview, approval, import, and load-status behavior; this resource owns only Manage Positions input rules.

## Review and Serialization Boundary

Before preview, validate the Core Data Loader session's captured records by
section and mapped header name against fresh row and dependency evidence.
Check keys, existing-or-new row intent, types, effective ranges, row counts,
and flexfield selectors without generating DAT or ZIP. Do not reopen captured
source files or persist captured records. A changed request requires cancellation
and a fresh session with fresh validation and approval.

Only after approval does Core Data Loader serialize the captured records to
DAT/ZIP in memory under its unchanged-plan integrity checks. Do not require a
pillar-owned serialized-artifact review, callback, or second approval between
Core serialization and submission. Native DAT/ZIP supplied by the user remains
subject to Core's normal captured-source validation.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | get, create, edit, or delete | Block | Provide one supported operation | Every request |  |
| Delete mode | zap or effective-split | Block | State whether to purge the complete logical Position or delete one dated split | delete targets the Position parent |  |
| Existing position selector | Exact PositionCode or PositionName | Block | Provide one exact selector | get, edit, or delete | find_manage_positions |
| Read scope | Position by default, or one or more of Position, PositionFundingRelationship, PositionEvaluation, PositionGrade, PositionExtraInfo, and PositionLegislative with an optional field subset | Block an unknown section or field | Use the current Position contract | get | inspect_positions_contract |
| Create identity | PositionName and either PositionCode or confirmed automatic code generation | Block | Provide PositionCode unless the current loader configuration generates it | create | inspect_positions_contract |
| Effective context | Explicit EffectiveStartDate in YYYY/MM/DD format | Block | Provide one valid date for the logical object | Create, edit, or effective-split delete |  |
| Business Unit | Exact BusinessUnitName or BusinessUnitId | Block | Resolve one active Business Unit | Create or edit | resolve_position_business_unit |
| Department | Exact DepartmentName or DepartmentId | Block | Resolve one effective Department | Create or edit | resolve_position_department |
| Job | Exact JobName, JobCode, or JobId | Block | Resolve one effective Job | Create or edit | resolve_position_job |
| Location | Exact LocationName, LocationCode, or LocationId | Block when supplied but unresolved | Resolve one effective Location | Create or edit supplies a Location | resolve_position_location |
| Edit changes | At least one explicit supported change | Block | Provide the intended change | edit |  |
| Edit readiness evidence | Fresh current parent and child rows, an explicit existing-or-new classification for every included row, and the live session's captured records and mapped headers | Block | Resolve the target and compare the captured rows with fresh evidence before preview; leave DAT/ZIP generation to Core after approval | edit | read_position_section_rows |
| Delete target | Exact current Position; for effective-split delete, the exact selected EffectiveStartDate | Block | Resolve the logical Position and requested history row | delete | find_manage_positions |
| Effective-split delete history | Complete Position history containing the selected row and its immediately preceding row | Block | Read every history page and resolve the bounded deletion range | effective-split delete | resolve_position_delete_history |
| Child target selector | FundingRelationshipId or Position and Funding Position keys; JobEvaluationId or Position key; ValidGradeId or Position and Grade keys; PositionExtraInfoId or Position, category, and sequence; PositionLegId or Position, category, and sequence | Block | Provide one complete current child key | get requests one child row, or edit or delete targets a child | read_position_section_rows |
| Edit key completeness | Every edit parent row must carry its current Position business key, and every edited child row must carry its freshly read current surrogate key or complete supported child business key; a blank child key is not a create fallback | Block | Read the current row again and add its exact key; reserve blank keys for genuinely new child rows only | edit | read_position_section_rows |
| Position content | Values for Position, PositionFundingRelationship, PositionEvaluation, PositionGrade, PositionExtraInfo, or PositionLegislative | Block an unknown section or field | Use one exact technical name or one unique current display label | Every request | inspect_positions_contract |
| Copy snapshot | One exact source Position, source effective date, and complete paginated rows for all six Position sections | Block | Resolve the exact source and record every section row count | A Position is copied with child objects | read_position_section_rows |
| Create/copy readiness evidence | Target identity, independent zero-match name and code duplicate checks, planned row counts, copy source row counts when applicable, and exact current resolution for every applicable dependency | Block | Complete all declared read-only resolution before final content review | A Position create or copy contains child objects |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| The current positions contract is missing or unusable | Unsupported | Stop until the resolver mapping is restored | inspect_positions_contract |
| An existing Position does not resolve exactly once | Missing | Provide one exact PositionCode or PositionName | find_manage_positions |
| A create PositionName, or supplied PositionCode, matches an existing Position | Invalid | Stop the duplicate create | find_manage_positions |
| A Business Unit is unresolved, inactive, or ambiguous | Invalid | Correct the Business Unit | resolve_position_business_unit |
| A Department is unresolved, inactive, ineffective, or ambiguous | Invalid | Correct the Department or effective date | resolve_position_department |
| A Job is unresolved, inactive, ineffective, or ambiguous | Invalid | Correct the Job or effective date | resolve_position_job |
| A supplied Location is unresolved, inactive, ineffective, or ambiguous | Invalid | Correct the Location or effective date | resolve_position_location |
| A supplied lookup, foreign reference, context, or segment is unresolved or ambiguous | Invalid | Provide one exact supported value or complete business key | resolve_position_field_value |
| A requested child target resolves to zero or multiple rows | Invalid | Provide one complete child key; collection reads may return zero or all bounded matches | read_position_section_rows |
| Delete mode is absent or ambiguous | Invalid | Choose zap or effective-split; never infer purge intent from the word delete |  |
| The selected effective-split row is absent, ambiguous, or marked FirstSplitFlag=true, or no immediately preceding row exists | Invalid | Choose one exact non-first EffectiveStartDate | resolve_position_delete_history |
| Delegate Position evidence does not match its own Business Unit | Invalid | Resolve the delegate Position and its Business Unit together as of the target date | resolve_delegate_position |
| Funding Position evidence does not match its own Business Unit | Invalid | Resolve the funding Position and its Business Unit together as of the target date | resolve_funding_position |
| GradeCode and GradeSetCode do not resolve together exactly once on the target date | Invalid | Correct the valid Grade business key or effective date | resolve_valid_grade |
| Final dependency evidence is absent, unresolved, ambiguous, ineffective, or differs from the prepared content | Invalid | Correct the evidence or content and rerun the applicable dependency rules |  |
| A captured edit row differs from its fresh current-row evidence, omits an existing-row key, contains a key for a new row, or would create an overlapping effective range | Invalid | Correct the edit source, cancel the pending session, and repeat the captured-record review in a fresh session | read_position_section_rows |
| Final section row counts differ from the complete source snapshot | Invalid | Restore missing rows, remove invented rows, or repeat the paginated source read | read_position_section_rows |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Loader Boolean value | For an included attribute declared by current loader metadata as Boolean or Flag, write true or Yes as Y and false or No as N; preserve Y or N; do not add an omitted attribute or change REST read values | A Data Loader mutation includes the attribute |  |
| Date format | Accept YYYY/MM/DD only for Data Loader date fields | A date is supplied |  |
| Logical-object effective date | Apply the supplied EffectiveStartDate to the Position row and every included child row | Create or edit |  |
| Child effective range | Require every child EffectiveStartDate and EffectiveEndDate to fall within the target Position effective range and require each end date to be on or after its start date | A create or copy contains a child row |  |
| Evaluation date | Require DateEvaluated on or after Position.EffectiveStartDate and not after Position.EffectiveEndDate; when copying, rebase an earlier DateEvaluated to the target start before validation | A PositionEvaluation row is created or copied |  |
| Resolver mapping | Use the live positionsV2 describe technical names and source-to-target mappings | Resolving Position dependencies | inspect_positions_contract |
| Section read | Resolve the exact Position, return all current attributes for each requested section or the requested subset, and follow only its returned positionsV2 child links | get, or edit or delete requires current section values or child identity | read_position_section_rows |
| Department effective match | Require the requested date within the returned Department effective range | Resolving a Department | resolve_position_department |
| Job effective match | Require the requested date within the returned Job effective range | Resolving a Job | resolve_position_job |
| Job key | Use confirmed JobId or both JobCode and JobSetCode; reject JobCode alone | Authoring a Position row with a Job | resolve_position_job |
| Location effective match | Require the requested date within the returned Location effective range | Resolving a Location | resolve_position_location |
| Manager removal or omission | Distinguish omitted fields from explicit null. When all supervisor fields are omitted, preserve the current manager and do not require lookup or assignment evidence. An explicit remove-manager request, or explicit null for both SupervisorPersonNumber and SupervisorAssignmentNumber, clears both underlying supervisor person and assignment references through the current Position HDL null mapping. Treat #NULL as clear intent, never as lookup text. Skip manager lookup for removal; serialize #NULL in the metadata-supported target fields, never blank cells or the literal string null. If only one reference is explicitly null, require clear-both confirmation; reject mixed clear and nonblank manager values. Block only if intent is ambiguous or the current loader contract cannot represent both clears. | Create or edit omits or explicitly clears manager fields | inspect_positions_contract |
| Manager assignment pair | For nonblank manager input, require fresh SupervisorPersonNumber and SupervisorAssignmentNumber for the same exact eligible person/assignment on the Position effective date. A manager correction must replace the old assignment; reject missing, conflicting, or stale supervisor assignment evidence. Do not change unrelated attributes or the retained correction effective range. | Create, copy, or edit supplies a manager or supervisor reference | resolve_position_manager_assignment |
| Location key | Use confirmed LocationId or both LocationCode and LocationSetCode; reject LocationCode alone | Authoring a Position row with a Location | resolve_position_location |
| Action reason for an effective-dated update | Treat ActionReasonCode as optional user input. Do not copy a create/correct action reason from the source row or derive one from the operation or effective date. | Authoring an effective-dated Position update |  |
| Position fields | PositionId; EffectiveStartDate; EffectiveEndDate; BusinessUnitName; BusinessUnitId; PositionCode; Name; DepartmentName; DepartmentId; JobSetCode; JobCode; JobId; LocationSetCode; LocationCode; LocationId; EntryGradeSetCode; EntryGradeCode; EntryGradeId; EntryStepName; EntryStepId; ActiveStatus; SupervisorPersonNumber; SupervisorId; SupervisorAssignmentNumber; SupervisorAssignmentId; RegularTemporary; FTE; CalculateFTE; HiringStatus; FullPartTime; StartTime; EndTime; PositionType; BargainingUnitCd; HeadCount; WorkingHours; Frequency; OverlapAllowedFlag; SeasonalFlag; SeasonalStartDate; SeasonalEndDate; ProbationPeriod; ProbationPeriodUnitCd; SecurityClearance; ActionReasonCode; SourceSystemOwner; SourceSystemId; GUID; GradeLadderId; GradeLadderName; StandardWorkingHours; StandardWorkingFrequency; StandardAnnualWorkingDuration; AnnualWorkingDurationUnits; AnnualWorkingDuration; UnionName; UnionClassificationCode; CollectiveAgreementCode; CollectiveAgreementId; UnionId; AssignmentCategory; BudgetAmount; BudgetAmountCurrency; BudgetedPositionFlag; CostCenter; DelegatePositionId; FundedByExistingPositionFlag; DelegatePositionCode; DelegatePositionBusinessUnitId; DelegatePositionBusinessUnitName; CostCenterName; RequisitionTemplateId; RequisitionNumber; FLEX:PER_POSITIONS_DFF; ghrCharcharDep1(PER_POSITIONS_DFF=GHR_QA_EMP_CB); ghrCharcharInd1(PER_POSITIONS_DFF=GHR_QA_EMP_CB); ghrNumnumDep1(PER_POSITIONS_DFF=GHR_QA_EMP_CB); ghrNumnumInd1(PER_POSITIONS_DFF=GHR_QA_EMP_CB); _ATT1_UK_001_SIMPLE(PER_POSITIONS_DFF=Global Data Elements); _ATT2_UK_001_SIMPLE(PER_POSITIONS_DFF=Global Data Elements); _POS_GLB(PER_POSITIONS_DFF=Global Data Elements); ghrPosSyncChar(PER_POSITIONS_DFF=Global Data Elements); ghrPosSyncLov(PER_POSITIONS_DFF=Global Data Elements); ghrPosSyncNum(PER_POSITIONS_DFF=Global Data Elements); ghrPossyncChar245(PER_POSITIONS_DFF=Global Data Elements); ghrPossyncNum245(PER_POSITIONS_DFF=Global Data Elements); ghrQa1(PER_POSITIONS_DFF=Global Data Elements); ghrQa2(PER_POSITIONS_DFF=Global Data Elements); ghrQa3(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosDepdCharchar(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosDepdDatechar(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosDepdDatedate(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosDepdNumchar(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosDepdNumnum(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosIndpChar(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosIndpDate(PER_POSITIONS_DFF=Global Data Elements); ghrqaEmpPosIndpNum(PER_POSITIONS_DFF=Global Data Elements); jobShift(PER_POSITIONS_DFF=Global Data Elements); posglobal1(PER_POSITIONS_DFF=Global Data Elements); rel10PositionInfo(PER_POSITIONS_DFF=Global Data Elements); rvTransCntx(PER_POSITIONS_DFF=Global Data Elements); rvTransCntx_Display(PER_POSITIONS_DFF=Global Data Elements); scheduledDays(PER_POSITIONS_DFF=Global Data Elements); synchGlbChar(PER_POSITIONS_DFF=Global Data Elements); synchGlbNum(PER_POSITIONS_DFF=Global Data Elements); poslocal1(PER_POSITIONS_DFF=PositionContext1); poslocal1(PER_POSITIONS_DFF=ZPER_POSITION_CONTEXT); zperPositionSegment1(PER_POSITIONS_DFF=ZPER_POSITION_CONTEXT); and every other exact current segment returned for that flexfield | Position values are supplied | inspect_positions_contract |
| PositionFundingRelationship fields | FundingRelationshipId; PositionId; EffectiveStartDate; EffectiveEndDate; FundingPositionId; PositionCode; PositionBusinessUnitName; PositionBusinessUnitId; FundingPositionCode; FundingPositionBusinessUnitId; FundingPositionBusinessUnitName; SourceSystemId; SourceSystemOwner; GUID | Funding relationship values are supplied | inspect_positions_contract |
| PositionEvaluation fields | PositionId; JobEvaluationId; BusinessUnitName; PositionCode; DateEvaluated; EvaluationSystem; MeasuredIn; Accountability; ProblemSolving; Knowhow; WorkingConditions; SourceSystemOwner; SourceSystemId; GUID; FLEX:PER_EVALUATION_CRITERIA_DFF; _EVC(PER_EVALUATION_CRITERIA_DFF=Global Data Elements); irSega(PER_EVALUATION_CRITERIA_DFF=Global Data Elements); testCharDff(PER_EVALUATION_CRITERIA_DFF=Global Data Elements); testDateDff(PER_EVALUATION_CRITERIA_DFF=Global Data Elements); testPosJobCntxtDff(PER_EVALUATION_CRITERIA_DFF=Test Pos Job DFF); and every other exact current segment returned for that flexfield | Evaluation values are supplied | inspect_positions_contract |
| PositionGrade fields | PositionId; ValidGradeId; EffectiveStartDate; EffectiveEndDate; BusinessUnitName; PositionCode; GradeSetCode; GradeCode; GradeId; SourceSystemOwner; SourceSystemId; GUID | Valid-grade values are supplied | inspect_positions_contract |
| PositionExtraInfo fields | PositionExtraInfoId; PositionId; EffectiveStartDate; EffectiveEndDate; InformationType; PoeiInformationCategory; LegislationCode; BusinessUnitName; PositionCode; SequenceNumber; SourceSystemOwner; SourceSystemId; GUID; FLEX:PER_POSITIONS_EIT_EFF; EFF_CATEGORY_CODE; perposeitmrnuk(PER_POSITIONS_EIT_EFF=PER_POS_EIT_MR); perposeitmruk(PER_POSITIONS_EIT_EFF=PER_POS_EIT_MR); _ZPER_POSITION_EIT_SEG1(PER_POSITIONS_EIT_EFF=ZPER_POSITION_EIT_CONTEXT); segment1(PER_POSITIONS_EIT_EFF=context1); posSegment1(PER_POSITIONS_EIT_EFF=pos_eff_segment1); and every other exact current segment returned for that flexfield | Extra-information values are supplied | inspect_positions_contract |
| PositionLegislative fields | PositionLegId; PositionId; EffectiveStartDate; EffectiveEndDate; InformationCategory; LegislationCode; BusinessUnitName; PositionCode; SequenceNumber; SourceSystemOwner; SourceSystemId; GUID; FLEX:PER_POSITIONS_LEG_EFF; EFF_CATEGORY_CODE; _ORA_HRX_BR_POS_CBO(PER_POSITIONS_LEG_EFF=ORA_HRX_BR_POSITION); _ORA_HRX_BR_POS_CBO_Display(PER_POSITIONS_LEG_EFF=ORA_HRX_BR_POSITION); perposlegmrnuk(PER_POSITIONS_LEG_EFF=PER_POS_LEG_TEST_MR); perposlegmruk(PER_POSITIONS_LEG_EFF=PER_POS_LEG_TEST_MR); segment1(PER_POSITIONS_LEG_EFF=context1); and every other exact current segment returned for that flexfield | Legislative values are supplied | inspect_positions_contract |
| Input interpretation | Match an exact technical name first, then one unique normalized current display label; treat Name as PositionName, ActiveStatus as Status, CalculateFTE as CalculateFTEFlag, Frequency as WorkingHoursFrequency, ProbationPeriodUnitCd as ProbationPeriodUnitCode, BargainingUnitCd as BargainingUnitCode, SupervisorPersonNumber or SupervisorId as ManagerPersonNumber or ManagerId, and RequisitionNumber as RequisitionTemplateTitle only when the current contract confirms that mapping; block ambiguity | Any Position value is supplied | inspect_positions_contract |
| Field contract | Enforce the current field data type, requiredness, maximum length, lookup name, reference type, and supported key alternative; reject a section or field absent from the current contract | Every request | inspect_positions_contract |
| Lookup and foreign-reference value | Resolve an exact code, identifier, or complete business-key alternative; never copy a display value into a code or identifier field | A supplied field declares a lookup or foreign reference | resolve_position_field_value |
| Local and parent identifiers | Do not request or invent PositionId, FundingRelationshipId, JobEvaluationId, ValidGradeId, PositionExtraInfoId, PositionLegId, or GUID for create when the current contract provides a complete business-key alternative or generated value | Creating a Position or child row | inspect_positions_contract |
| Source-system key | Reject supplied SourceSystemOwner or SourceSystemId; never populate, modify, default, or use either field, leave both blank on create, and omit and preserve them on edit or delete | Either source-system key is supplied or present in current data | inspect_positions_contract |
| Create-only nonportable fields | Reject populated PositionId, FundingRelationshipId, JobEvaluationId, ValidGradeId, PositionExtraInfoId, PositionLegId, GUID, WHO columns, SourceSystemOwner, or SourceSystemId in create/copy content; a foreign-reference ID is allowed only when freshly resolved through its declared lookup | Creating or copying a Position | inspect_positions_contract |
| Child linkage | Link every included mutation child row to the same exact Position and effective context using the current supported parent key; for edit, also carry the current child key; never invent a parent or child surrogate identifier | A child mutation is included | read_position_section_rows |
| Edit row intent and effective range | Classify every included edit row as existing or new. An existing row must carry its freshly read key and retain its current effective range unless the user explicitly requested a supported effective-dated split or correction. A new child row must have no existing-row key and must not overlap an existing row for the same logical child key. | An edit includes a Position or child row | read_position_section_rows |
| Delegate Position key | When any DelegatePosition field is populated, require DelegatePositionCode, DelegatePositionBusinessUnitName, and DelegatePositionBusinessUnitId to identify the same one effective Position; include DelegatePositionId only when freshly resolved | A Position row references a delegate Position | resolve_delegate_position |
| Delegate Position payload type | Require DelegatePositionBusinessUnitId to contain the freshly resolved numeric Business Unit ID and DelegatePositionBusinessUnitName to contain the display name; reject a name, code, or blank value in the ID column | A Position row references a delegate Position | resolve_delegate_position |
| Funding Position key | Require every funding row's FundingPositionCode, FundingPositionBusinessUnitName, and FundingPositionBusinessUnitId to identify the same one effective Position; include FundingPositionId only when freshly resolved | A PositionFundingRelationship row is supplied | resolve_funding_position |
| Funding Position payload type | Require FundingPositionBusinessUnitId to contain the freshly resolved numeric Business Unit ID and FundingPositionBusinessUnitName to contain the display name; reject a name, code, or blank value in the ID column | A PositionFundingRelationship row is supplied | resolve_funding_position |
| Valid Grade key | Require GradeSetCode and GradeCode together and confirm one exact effective Grade; include GradeId only when freshly resolved | A PositionGrade row is supplied | resolve_valid_grade |
| Flexfield selector | For every populated attribute named `segment(FLEX_CODE=context)`, require `FLEX:FLEX_CODE` to equal that context and reject one row containing populated segments from multiple contexts | A context-qualified Position or child flexfield segment is populated | resolve_position_flexfield_context |
| Flexfield metadata declaration | Require every populated qualified DFF or EFF segment hint to have its matching `FLEX:FLEX_CODE` column in the captured section headers and the resolved context code in its row; for supplied native DAT, require the declaration in the same `METADATA` line. Reject a qualified segment when its selector declaration is absent | A Position or child DFF/EFF segment is populated in a loader source | resolve_position_flexfield_context |
| Final captured edit records | Before preview or approval, inspect the live session's unchanged captured records by section and mapped header name. Require every existing parent or child edit key, every numeric ID/display-name pair in its correct column and equal to fresh resolver evidence, every qualified segment's matching FLEX:FLEX_CODE declaration and row context, and nonoverlapping effective ranges. Blank child keys are allowed only for rows explicitly classified as new. Core alone generates DAT/ZIP in memory after approval. | edit | read_position_section_rows |
| EFF category | Require POS_EIT for PositionExtraInfo and POS_LEG for PositionLegislative whenever the corresponding EFF selector is populated | A Position Extra Information or Legislative EFF row is supplied | resolve_position_flexfield_context |
| Copy completeness | Require final row-count parity with the paginated source snapshot for Position and every child section | A Position is copied with child objects | read_position_section_rows |
| Mutation source scope | Keep the base Position content for create and edit; include PositionFundingRelationship, PositionEvaluation, PositionGrade, PositionExtraInfo, and PositionLegislative only when explicitly modified. A Position delete artifact contains only the task-approved Position delete row. | Create, edit, or delete |  |
| Position code | Require PositionCode unless automatic generation is confirmed by the current configuration | create omits PositionCode | inspect_positions_contract |
| Zap delete | Author one Position DELETE data row using the freshly resolved supported Position business key. Do not author MERGE, child rows, or SET PURGE_FUTURE_CHANGES Y for the same logical Position in that file. | zap delete | find_manage_positions |
| Date-effective split delete | Author SET PURGE_FUTURE_CHANGES Y, then one Position METADATA row and one Position MERGE row. Set EffectiveStartDate to the immediately preceding history row's EffectiveStartDate and EffectiveEndDate to the selected row's EffectiveEndDate; include only the resolved Position key and these boundaries. | effective-split delete | resolve_position_delete_history |

## Synthetic Examples

These test-only examples use synthetic values. The canonical expected outcome is a bounded, reviewable loader artifact or a fail-closed validation result; they are not execution payloads.

| Example | Request | Expected Result |
|---|---|---|
| Supported zap | Delete synthetic Position POS-EX-001 with mode zap | One Position DELETE row; no MERGE, children, or split directive |
| Supported split | Delete synthetic POS-EX-001 split beginning 2026/06/01 with mode effective-split | One bounded MERGE from the predecessor start through the selected end and SET PURGE_FUTURE_CHANGES Y |
| Negative first split | Delete the first effective split | Invalid; stop before authoring |
| Ambiguous mode | Delete POS-EX-001 without a delete mode | Invalid; request zap or effective-split |
| Recovery | History page is incomplete | Stop, refresh every PositionHistoryDef page, and rebuild only after exact evidence is available |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POS.INPUT | decision | 1 | validate_input | valid->POS.CONTRACT;missing->POS.ERROR;invalid->POS.ERROR;unsupported->POS.ERROR | none | stop | Every Manage Positions request |
