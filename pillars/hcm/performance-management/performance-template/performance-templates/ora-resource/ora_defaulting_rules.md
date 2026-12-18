# Performance Templates Defaulting Rules

Execution policy: [FSM writes and read-only REST](ora_rest_execution.md).
REST names and metadata below describe reference/read projections; they do not
authorize resource writes. Apply creation/update rules to the validated FSM
archive and use the owning setup task for related-resource imports.

Sources: existing setup guidance and [REST resource and field guidance](../../performance-template-rest-source-contract.md). Verify UI defaults for the target release and environment.

Field names below include legacy entity/FSM names. When interpreting REST
read results, translate only source-confirmed names into the exported FSM schema.
Validate the final archive using the CSV and reference-data gates. For example, REST uses
`AutoPopulateMatrixMgrFlag`, `UseCalculatedRatingsOnlyFlag`, and
`AvailableToUseFlag`. Do not assume these read names are FSM CSV headings.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| `DateFrom` | Current date | A new template has no supplied start date | No | |
| `DateTo` | `4712-12-31` | A new template has no supplied end date | No | |
| `TemplateTypeCode` | `ORA_STANDARD` | A new template has no supplied template type | No | |
| `SetCode` | `COMMON` | A new FSM CSV template has no supplied set code | No | |
| `SetId` | `0` | A new FSM template has no supplied set ID | No | |
| `EnableSyncFlag` | `Y` when profile `ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED` is `Y`; otherwise `N` when it is `N` | A new template is created | Yes; derive from the profile value | resolve_performance_documents_profile |
| Update payload attributes | Preserve the complete parent/child graph and apply the requested changes in one validated FSM archive | FSM update | No | inspect_template_rest_metadata |
| Parent identifiers and child context | Use the view-link context from the owning REST accessor for reads, then materialize the owning FSM parent references | Child create or change | No | read_template_by_id |
| Participant role minimum and maximum values | Reset role minimum to 0 and role maximum to null | SetRoleMinimumsFlag or SetRoleMaximumsFlag is false | No | |
| `AutoPopulateMmFlag`, `DefaultMatrixPcpnRoleId`, `SendRequestToMmFlag`, `WrkSeeMgrPcpnFlag` | `N`, `null`, `N`, `N` respectively | The selected process flow has `AssignPcpnsFlag=N` | Yes; derive from the selected process flow | resolve_active_process_flow |
| `UseCalcRatingsOnlyFlag` | `N` | The selected process flow explicitly returns `IncludeTalentReviewCalibFlag=Y` | Yes; derive only from an observed process-flow value | resolve_active_process_flow |
| `AllowMgrSelectMmRoleFlag` | `Y` | Manager and matrix-manager roles exist, and the selected process flow has `MgrSelectPcpnsFlag=Y` and `AssignPcpnsFlag=Y` | Yes; derive from the selected process flow and role set | resolve_process_flow_role_context |
| `AllowWkrSelectMmRoleFlag` | `Y` | Worker and matrix-manager roles exist, and the selected process flow has `WkrSelectPcpnsFlag=Y` and `AssignPcpnsFlag=Y` | Yes; derive from the selected process flow and role set | resolve_process_flow_role_context |
| `UseCalcRatingsOnlyFlag` | `N` | `CalculateRatingsFlag=N` | Yes; clear calculated-ratings-only behavior | |
| `AllMmMgrTypeFlag` | `ORA_HRA_ALL_MANAGER_TYPES` | `AutoPopulateMmFlag=Y` | Yes; derive from matrix-manager auto-population | |
| `SendRequestToMmFlag`, `DefaultMatrixPcpnRoleId`, `MmManagerTypes`, `AllMmMgrTypeFlag` | `N`, `null`, `null`, `null` respectively | `AutoPopulateMmFlag=N` | Yes; clear incompatible matrix-manager settings | |
| Calculated-rating dependent fields | Clear calculated-only, section-calculation, manager-reason, and calculated-rating visibility values when `CalculateRatingsFlag=N` | `CalculateRatingsFlag=N` | No | |
| `AvailableToUse` | `Y` | A new template-period record is created | No | |
| GoalAlgorithmTypeCode | ORA_GOALPLAN when the effective Goals section has UseWorkerGoalsFlag=true; ORA_NONE when false | A new template-period record is created with a Goals section | Yes; derive from the effective section, not the Redwood profile alone; missing evidence is not false | read_template_by_id |
| Period dates | Default omitted dates from the selected review period | A review period is selected for a new period or changed on an existing period without documents | No; preserve explicitly supplied valid dates and revalidate existing due dates | resolve_review_period |
| `StandardAlertDays` | 1 | Initializing task-alert rows for a selected process flow and no task-specific value is supplied | No | |
| `CriticalAlertDays` | 0 | Initializing task-alert rows for a selected process flow and no task-specific value is supplied | No | |
| `StandardAlertDailyFlag`, `CriticalAlertDailyFlag` | false; use N only where the exported FSM column domain requires Y/N | Initializing task-alert rows and the corresponding columns are supported by the exported schema | No | |
| `DueDate` | Blank | Creating a task due-date row for a new document period and no date is supplied for that task | No | |
| DigitalSignatureFlag | N | An accepted process-flow change explicitly returns WkrFinalFeedbackFlag=N | Yes; clear the unsupported signature setting | resolve_active_process_flow |
| SetRoleMinimumsFlag, EnforceMinimumPcpnsFlag; role MinimumNumberPcpns | N, N; 0 | TotalMinimumPcpns is explicitly cleared or set to 0 | Yes; apply the General tab dependent reset | |
| SetRoleMaximumsFlag; TotalMaximumPcpns; role MaximumNumberPcpns | N; null; null | TotalMaximumPcpns is explicitly cleared or set to 0 | Yes; normalize the UI clear operation before numeric validation | |
| SetRoleMinimumsFlag or SetRoleMaximumsFlag | Y | The corresponding total minimum or maximum is explicitly changed to a positive value | Yes; preserve unchanged totals and flags | |
| ShowWkrCalculatedRatingsFlag, ShowMgrCalculatedRatingsFlag, ShowPcpnCalculatedRatingsFlag, ShowMatrixMgrCalculatedRatingsFlag | Y for each configured role | UseCalculatedRatingsOnlyFlag is enabled in an editable configuration | Yes; these are derived visibility values, not independent edits | resolve_process_flow_role_context |

### FSM Root-Row Materialization

For a new-template FSM archive, write `SetId=0` and `SetCode=COMMON`
explicitly in the `HRA_TEMPLATE.csv` row. Do not rely on runtime defaulting
for either column, even when the create-request default is the same. Preserve
an explicitly supplied, resolved non-common set only when the requested
template is deliberately scoped to that set.

### FSM Process-Flow Task Rows

Apply the alert and due-date row inclusion rules in
[FSM CSV Record Graph and Omission Rules](ora_dependency_readiness.md#fsm-csv-record-graph-and-omission-rules)
using the task set returned by `resolve_active_process_flow`. Set each row's
`StepCode` to the corresponding `TaskCode`; materialize its owning template or
period references and derive its `GroupingKey` under the existing CSV rules.
Alert rows do not require a document period. Task due-date rows do require an
actual parent period, but do not require a supplied `DueDate`.

Write the alert-day defaults explicitly in supported FSM columns. For a new
period's task rows, leave `DueDate` empty unless the user supplied a date; do
not default it from the period start, period end, or review-period dates.
Preserve these rows when preparing an import from an export. On an unchanged
process flow or existing period, preserve existing alert settings and due dates;
do not rerun creation defaults merely because the template was read or exported.
Honor explicit task-specific values after applying creation defaults.

Map only columns supported by the fresh exported FSM schema. Do not invent
daily-flag columns when the export does not expose them, or copy UI-only
`StepName` / `showErrorMessage` fields. Leave generated IDs empty for new rows
under the existing generated-ID rules; the UI's timestamp `TmplPeriodDateId`
and `TmplPeriodId=-1` are temporary client keys, not FSM identifiers.

Source for these two behaviors: the developer-provided `performance-ui`
repository at commit `d3a0ecb73`, under `extension1/sources/ui/self/`:

- `fragments/template-process/template-process-fragment.js`,
  `buildAlertPayload`, called by `chains/ProcessFlowValueChangeChain.js` after
  an accepted process-flow selection, creates all task rows with these defaults.
- `fragments/template-periods/template-periods-fragment.js`,
  `buildDueDatesArrayForCreate`, called by
  `chains/CollectionContainerSpPrimaryActionChain.json`, creates all task rows
  with an undefined date when a period is added.
- `applications/performance/flows/performance-templates/pages/template-details-page.js`,
  `getRestPayload`, omits undefined attributes while retaining child rows with
  `StepCode`. This is the source for retaining blank-date rows in FSM archives.

## Period Child Defaults

For new periods only, initialize an omitted eligibilityProfiles collection from
the effective template profiles, retaining each RequiredFlag. An explicit empty
collection remains empty. Use new association ownership; never copy template
association IDs or UI temporary IDs. A separately added period profile defaults
RequiredFlag to false only when omitted. Default TalentObjectType to
TEMPLATE_PERIOD and ColumnValue to the final owning period ShortName.

When ShortName changes, update every retained eligibility association's
ColumnValue in the same FSM graph. An unchanged old ColumnValue is a dependent
reset; an explicitly different, incompatible value must be corrected before
preview. Preserve unrelated profile choices and Required flags.

The Periods UI's getGoalAlgorithmTypeCodeOnCreate uses the effective Goals
section UseWorkerGoalsFlag. Normalize GOALS/GOAL read names consistently. Do not
invent a period algorithm when no Goals section supplies this default, or
reinitialize unchanged periods. Keep the section synchronization invariants
below, including their period-document checks; initialization does not override
those invariants. GoalAlgorithmTypeCode is hidden/read-only in the supplied UI;
visibility alone is not an FSM prohibition or a reason to clear stored values.

Sources: template-periods/template-periods-fragment.js functions
getGoalAlgorithmTypeCodeOnCreate, buildTemplateEligibilityProfilesForCreate,
addEligibilityProfileToTemplate, updateTemplateEligibilityProfilesArrayOnShortNameChange
and populateFromDateToDate; chains/CollectionContainerSpPrimaryActionChain.json
and FormReviewPeriodSelectedChain.json. The preflight evaluates these defaults
locally and reports impacts; PT.APPLY_PAYLOAD_DEFAULTS must materialize them in
the complete FSM graph and the final archive must pass validation again.

When preparing a period eligibility-profile association for FSM import, set
`TalentObjectType=TEMPLATE_PERIOD`, bind `TalentObjectId` to the owning period,
and set `ColumnValue` to that fresh period's exact `ShortName`. This is a
required owner-key value, not an optional copied attribute. Never preserve a null `ColumnValue`
from a source/read projection, and never derive it from the
customary name or eligibility-profile name.

## Template Section Defaults

A template section is created from an existing Section Definition. Inherit its supported attributes first, then apply only the overrides below. In these rules, `GOALS` is the goal section type and `ORA_DEVGOAL` is the development-goal section type.

For **Add Existing Section**, follow the UI's
`FormNewSectionSelectedEventChain` → `assignSectionDefnRowToCurrentSelectedSection`
in `self/fragments/template-structure/template-structure-fragment.js`.
Copy the selected definition's supported settings, including rating flags and
models, comments, weights, profiles, item settings and calculation values; do
not initialize only its identity or flags and replace the rest with generic
defaults. Apply the selection-time overrides for confirmation criteria,
calculation enablement, null comment flags, Profile V2, calculated-ratings-only,
Redwood writing-assistant behavior, synchronized goals and manager reason.
In particular, `CalculateRatingsFlag=N` clears calculation fields but does not
disable inherited `RateSectionFlag` or clear its rating model. Only
`UseCalcRatingsOnlyFlag=Y` disables section rating during this selection step.
Start content items and role actions empty, then add only the requested content
and role actions. Retain the final FSM model restrictions below.

The dependent-field rows below also describe behavior for explicit field changes.
FSCR applies these rules when preparing the configuration; it does not invoke
the UI's JavaScript handlers. Handler names are source references only. Preserve
inherited values unless a selection-time rule, an explicit field change, or
final FSM validation requires an override.

When interpreting read projections, map the selected Section Definition's `SectionType`
to the template-section read projection's `SectionTypeCode`; do not omit
the section type merely because `SectionDefId` is present. Resolve that exact
code through `HRA_SECTION_TYPE` before preparing the archive. Account for REST
field-name differences for other inherited definition values (for example,
`RatingType` to `RatingTypeCode` and `PerformanceRatingModelId` to
`PerfRatingModelId`). Materialize the corresponding FSM columns from the exported
schema, including the `GOALS` to `GOAL` normalization required for FSM import.

| Field | Default or override | Applies When |
|---|---|---|
| `AddItemsConfirmCritFlag` | `N` | Add-items confirmation criteria are not enabled. |
| `CalculationRuleCode`, `FastFormulaId`, `DecimalPlaces`, `RoundingRuleCode`, `CalcMappingCode`, `MappingMethodCode`, `ItemCalculationCode` | `null` | `CalculateRatingsFlag=N`. |
| `EnableItemCommentsFlag`, `EnableSectionCommentsFlag` | `N` | The respective inherited value is `null`. |
| `UseSpecProfileFlag`, `ProfileId` | `N`, `null` | Profile V2 is enabled. |
| `RateSectionFlag` | `N` | `UseCalcRatingsOnlyFlag=Y`. |
| SectionRatingModelCode | Blank; apply after the effective RateSectionFlag and SectionTypeCode are resolved | RateSectionFlag is N or unset, or SectionTypeCode is QUESTIONNAIRE, WFF (Worker Final Feedback), or MFF (Manager Final Feedback). |
| `ShowSectionMinWeight`, `ShowSectionWeight`, `ShowMandatory`, `UseSpecContentItemFlag` | `N`, `N`, `N`, `N` | Section type is `GOALS` or `ORA_DEVGOAL` and `EnableSyncFlag=Y`. |
| `ShowSectionMinWeight` | `N` | Section type is `REG` or `ORA_DYNAMIC_SKILLS` and `EnableSyncFlag=Y`. |
| `EnableMgrReasonFlag` | `N` | Any of `RateSectionFlag`, `ShowMgrCalcRatingFlag`, manager-evaluates-worker condition, `SectionRatingModelCode`, or `CalculationRuleCode` is `N`, absent, or unresolved. |
| `EnableMgrReasonFlag`, `UseSecrtgForPerfrtgFlag`, `RateSectionFlag`, calculation fields, `UseSecWeightsForCalc` | `N`, `N`, `N`, `null`, `N` respectively | The section rating model is explicitly changed, and no section rating model exists or `CalculateRatingsFlag=N`. Do not apply this reset merely when adding an existing section. UI source: `sectionRatingModelDependentAttrs`. |
| `PerfRatingModelCode` | Equal to `SectionRatingModelCode` | `UseSecrtgForPerfrtgFlag=Y`. |
| `CalculationRuleCode` | `null` when `CalculateRatingsFlag=N`; otherwise `A` | `RateSectionFlag` is explicitly changed to `Y`. When adding an existing section, inherit the definition's calculation rule if template calculation is enabled; otherwise set it to `null`. UI source for the explicit-change behavior: `rateSectionFlagDependentAttrs`. |
| Role-action `SectionRatingsRequiredCode`, `EnableMgrReasonFlag` | `NOT_ALLOWED`, `N` | `RateSectionFlag=N` or is absent. |
| Role-action ShareRatingsFlag; manager UpdateProfileFlag | N; N respectively, with conditional qualifier cleanup below | Calculated-only is false and neither section nor item rating is usable for that role, considering both enable flags and NOT_ALLOWED requirement codes. For manager profile updates on OS/GOAL/ORA_DEVGOAL, only section rating is relevant. |
| Role-action `SectionRatingsRequiredCode` | `OPTIONAL_WITH_WARNING` | `RateSectionFlag=Y`. |
| `UseSecWeightsForCalc`, `CalcMappingCode` | `N`, `ORA_POINTS_RANGE` | A calculation rule is selected. |
| `CalcMappingCode`, `UseSecWeightsForCalc` | `ORA_NUMERIC_RATING`; `Y` only when an `OS` section has at least one weighted section | `CalculationRuleCode=A`. |
| `DecimalPlaces`, `RoundingRuleCode`, `MappingMethodCode` | `ORA_2`, `STD`, `NEAR` when blank | A calculation rule is selected. |
| `FastFormulaId` | `null` | Calculation rule is not `ORA_FAST_FORMULA`. |
| `WeightSectionFlag`, `SectionWeight`, `SectionMinimumWeight` | `N`, `null`, `null` | `CalculationRuleCode=S` or `B`. |
| `ShowSectionWeight`, `ShowSectionMinWeight` | `N`, `N` | `CalculationRuleCode=S`. |
| `EnableItemsFlag`, `RateItemFlag` | `Y`, `Y` | `CalculationRuleCode` is `A`, `S`, or `B` and section type is `REG`, `GOALS`, `ORA_DEVGOAL`, or `ORA_DYNAMIC_SKILLS`. |
| Calculation display and mapping fields; `UseSecWeightsForCalc`; `EnableMgrReasonFlag` | Clear calculation fields; `N`; `N` | No calculation rule is selected. |
| `ContentTypeId`, `ContentProfileFlag` | `124`, `Y` for `GOALS`; `133`, `Y` for `ORA_DEVGOAL`; `104`, `Y` for `REG`; `134`, `Y` for `ORA_DYNAMIC_SKILLS`; otherwise `null`, `N` | The section type is resolved. |
| Content-profile, item, skill, goal, and profile-dependent fields | Clear or set to `N`: `ContentProfileFlag`, `AddItemsConfirmCritFlag`, `RateItemFlag`, `ShowMandatory`, `EnableChildItemsFlag`, `UseSpecContentItemFlag`, `EnableItemCommentsFlag`, `SkillProgressCode`, `SkillTypeCode`, `LockEvalWhenGoalSetFlag`, `ShowDescription`, `UseProfileFlag`, `UseSpecProfileFlag`, `UseWritingAssistantFlag` | `EnableItemsFlag=N`. |
| `ShowDescription`, `AddItemsConfirmCritFlag`, `EnableItemCommentsFlag` | `Y`, `Y`, `Y` | `EnableItemsFlag=Y` and section type is `GOALS`, `ORA_DEVGOAL`, `REG`, or `ORA_DYNAMIC_SKILLS`. |
| `SkillProgressCode` | `ORA_ALL_SKILL` | Section type is `ORA_DYNAMIC_SKILLS`. |
| `UseWorkerGoalsFlag`, `UpdateGoalWeightsFlag`; period `GoalAlgorithmTypeCode` | `Y`, `Y`; `ORA_GOALPLAN` for every period without documents | Section type is `GOALS` and `EnableSyncFlag=Y`. |
| `UseWorkerGoalsFlag`, `IncludeFutureItemsFlag`, `ExcludeInactiveItemsFlag`; period `GoalAlgorithmTypeCode` | `Y`, `Y`, `Y`; `ORA_GOALPLAN` for every period without documents | Section type is `ORA_DEVGOAL` and `EnableSyncFlag=Y`. |
| Profile presentation fields | `ShowDescription=N`, `UseProfileFlag=N`, `UseSpecProfileFlag=N`, `UseWritingAssistantFlag=N` | `ContentProfileFlag=N`. |
| Profile/content/goal fields | `UseProfileFlag=N`, `UseSpecProfileFlag=N`, `UseSpecContentItemFlag=N`, `UseWritingAssistantFlag=N`, `UseWorkerGoalsFlag=N` | `ContentTypeId` is blank or invalid. |
| `ProfileTypeCode`; worker role-action profile values | `null`; `UpdateProfileFlag=N`, `PersonProfileTypeId=null`, `QualifierSetId=null`, `QualifierId=null` | `UseProfileFlag=N` or is absent. |
| `ProfileId` | `null` | `UseSpecProfileFlag=N` or is absent. |
| `IncludeFutureItemsFlag`, `ExcludeInactiveItemsFlag`, `UpdateGoalWeightsFlag` | `N`, `N`, `N` | `UseWorkerGoalsFlag=N` or is absent. |
| Rating/display fields | Clear `RatingTypeCode`, `PerfRatingModelCode`, `ItemCalculationCode`; set `ShowTargetPerfRtg=N`, `ShowTargetProfLevel=N`, `ShowSectionWeight=N`, `ShowSectionMinWeight=N`, `UseSecrtgForPerfrtgFlag=N` | `RateItemFlag=N` or is absent. |
| `LockEvalWhenGoalSetFlag` | `N` | `RateItemFlag=N` or absent and `EnableItemCommentsFlag=N` or absent. |
| `RatingTypeCode` | `PER` for `GOALS` or `ORA_DEVGOAL`; otherwise `PRO` | `RateItemFlag=Y`. |
| `RatingTypeCode`, `UseSecrtgForPerfrtgFlag`, `PerfRatingModelCode`, `ItemCalculationCode` | `PRO`, `N`, `null`, `PRO` | `EnableChildItemsFlag=Y`. |
| `UseSecrtgForPerfrtgFlag`, `PerfRatingModelCode`, `ItemCalculationCode`, target display | `N`, `null`, `PRO` when calculation is enabled otherwise `null`, `ShowTargetPerfRtg=N` | `RatingTypeCode=PRO`. |
| `UseSecrtgForPerfrtgFlag`, `PerfRatingModelCode`, `ItemCalculationCode`, target display | `N`, `null`, `PER` when calculation is enabled otherwise `null`, `ShowTargetProfLevel=N` | `RatingTypeCode=PER`. |
| `ItemCalculationCode` | `PXP` | `RatingTypeCode=PAP`. |
| `PerfRatingModelCode` | Equal to `SectionRatingModelCode` when `UseSecrtgForPerfrtgFlag=Y`; otherwise `null` | Section-rating performance behavior is resolved. |
| `IncludeQstnrScoreOsFlag`, `WeightSectionFlag`, `SectionWeight`, `SectionMinimumWeight` | `N`, `N`, `null`, `null` | Section type is `QUESTIONNAIRE` and `IncludeQstnrScoringFlag=N` or absent. |

Apply the `SectionRatingModelCode` reset after inheriting the Section Definition
and applying any rule that disables manual section rating. A disabled
`RateSectionFlag` must not retain the inherited model. Preserve a resolved
model for other section types when the effective `RateSectionFlag=Y`.
Fusion reports `HRA-960300` for a nonblank model in a prohibited combination;
the local CSV validator must reject that combination before preview or import.

### Questionnaire Role-Action Defaults

When `IncludeQstnrScoringFlag=Y`, apply score-visibility defaults using the corresponding questionnaire-view flag. A disabled view flag clears its matching score-view code. Disabling `ViewPcpnQstnrFlag` also sets `ViewPcpnNameFlag=N` and `ViewPcpnRoleFlag=N`.

| User role type | Default behavior when scoring is enabled |
|---|---|
| `MANAGER` | Set `ViewMgrQstnrScoresFlag=ORA_YES_IMMEDIATELY` and `ViewOwnQstnrScoresFlag=null`; set worker and participant score-view codes to `Y` only when their corresponding view flags are `Y`. |
| `WORKER` | Start with `ViewMgrQstnrScoresFlag=ORA_YES_IMMEDIATELY` and `ViewOwnQstnrScoresFlag=null`. When `ViewMgrQstnrFlag=Y`, default manager score view to `N`; change it to `Y` when worker calculated ratings are shown and the questionnaire score contributes to the overall summary. Apply the same `N` then conditional `Y` rule to participant score view using `ViewPcpnQstnrFlag` and manager calculated ratings. |
| `PARTICIPANT` | Set manager, worker, and participant score-view codes to `null`, and `ViewOwnQstnrScoresFlag=ORA_NO`; change own score view to `ORA_YES_IMMEDIATELY` when participant calculated ratings are shown and the score contributes to the overall summary. |


## Template Role Action Defaults

Initialization defaults apply to new role actions only. On update, preserve
permitted explicit and existing values; reapply only the dependency whose
controlling field actually changes. In particular, manager/participant sharing
defaults and optional-rating defaults must not overwrite an allowed update.
Disabled rating/comment paths and calculated-only constraints take precedence
over initialization defaults, except the UI's stored Section Comments default:
for the section/role combinations below, initialize `SectionCommentsRequiredCode`
to `OPTIONAL_WITH_WARNING` even when `EnableSectionCommentsFlag=N`. Do not omit
it or substitute `NOT_ALLOWED` based on that flag. This follows
`setProcessIngByRoleDeptParams`; disabling section comments changes comment
sharing availability, not the stored requirement code. Preserve existing
requirement choices on unrelated updates.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| `ItemRatingsRequiredCode`, `ItemCommentsRequiredCode`, `AllowNotRatedItemFlag` | `OPTIONAL_WITH_WARNING`, `OPTIONAL_WITH_WARNING`, `N` respectively | A new template-role-action record is created | No | |
| `ItemRatingsRequiredCode` | `NOT_ALLOWED` | Section type is `ORA_DYNAMIC_SKILLS` and user role type is `PARTICIPANT` | Yes; derive from section and role | resolve_template_section_role_context |
| `SectionRatingsRequiredCode` | `NOT_ALLOWED` | Section type is `OS`, `REG`, `GOALS`, `ORA_DEVGOAL`, or `ORA_DYNAMIC_SKILLS`, and `RateSectionFlag=N` | Yes; derive from section settings | resolve_template_section |
| `SectionRatingsRequiredCode` | `NOT_ALLOWED` | `UseCalcRatingsOnlyFlag=Y` | Yes; calculated-ratings-only takes precedence | |
| SectionRatingsRequiredCode | OPTIONAL_WITH_WARNING | A new action or newly enabled section rating, RateSectionFlag=Y and UseCalcRatingsOnlyFlag=N | Initialization only; preserve permitted explicit requirement codes | resolve_template_section |
| `SectionCommentsRequiredCode` | `OPTIONAL_WITH_WARNING` | Section type is `OS`, `REG`, `GOALS`, `ORA_DEVGOAL`, or `ORA_DYNAMIC_SKILLS` | Yes; derive from section type | resolve_template_section |
| `SectionCommentsRequiredCode` | `OPTIONAL_WITH_WARNING` | Section type is `WFF` and user role type is `WORKER`, or section type is `MFF` and user role type is `MANAGER` | Yes; derive from section and role | resolve_template_section_role_context |
| ShareRatingsFlag, ShareCommentsFlag | N, N respectively | New MANAGER action, unless a permitted explicit value is supplied | No; preserve permitted updates | resolve_performance_role |
| `UpdateProfileFlag` | `Y` | User role type is `MANAGER`, section type is `REG` or `ORA_DYNAMIC_SKILLS`, and `ProfileTypeCode=PERSON` | Yes; derive from section and profile type | resolve_template_section |
| `UpdateProfileFlag` | `N` | User role type is `MANAGER` and either section type is not one of `REG`, `ORA_DYNAMIC_SKILLS`, or `ProfileTypeCode` is not `PERSON` | Yes; derive from section and profile type | resolve_template_section |
| `ViewMgrQstnrScoresFlag`, `ViewOwnQstnrScoresFlag`, `ViewPcpnQstnrScoresFlag`, `ViewWkrQstnrScoresFlag` | `ORA_YES_IMMEDIATELY`, `null`, `Y` when `ViewPcpnQstnrFlag=Y`, `Y` when `ViewWrkQstnrFlag=Y` respectively | User role type is `MANAGER`, section type is `QUESTIONNAIRE`, and `IncludeQstnrScoringFlag=Y` | Yes; derive from questionnaire and section settings | resolve_template_section |
| `ViewMgrQstnrScoresFlag`, `ViewOwnQstnrScoresFlag`, `ViewPcpnQstnrScoresFlag`, `ViewWkrQstnrScoresFlag` | `null`, `null`, `null`, `null` respectively | User role type is `MANAGER`, section type is `QUESTIONNAIRE`, and `IncludeQstnrScoringFlag=N` | Yes; derive from questionnaire and section settings | resolve_template_section |
| Worker ShareRatingsFlag, ShareCommentsFlag | Y only when the corresponding rating/comment paths permit sharing; otherwise N | New action or corresponding rating/comment dependency changes for OS, REG, GOAL/GOALS, ORA_DEVGOAL or ORA_DYNAMIC_SKILLS | Yes; disabled paths take precedence, including per-role NOT_ALLOWED. Calculated-only is an exception for rating sharing | resolve_template_section_role_context |
| `ShareRatingsFlag`, `ShareCommentsFlag` | `N`, `N` respectively | User role type is `WORKER` and section type is `QUESTIONNAIRE` | Yes; derive from role and section type | resolve_template_section_role_context |
| `ViewWkrQstnrScoresFlag`, `ViewMgrQstnrScoresFlag`, `ViewPcpnQstnrScoresFlag` | `ORA_YES_IMMEDIATELY`, `N`, `N` respectively | User role type is `WORKER`, section type is `QUESTIONNAIRE`, and `IncludeQstnrScoringFlag=Y` | Yes; derive from questionnaire and section settings | resolve_template_section_role_context |
| ShareRatingsFlag, ShareCommentsFlag | N, N respectively | New PARTICIPANT action for OS, REG, GOAL/GOALS, ORA_DEVGOAL or ORA_DYNAMIC_SKILLS, unless a permitted explicit value is supplied | No; preserve permitted updates | resolve_template_section_role_context |
| `ViewOwnQstnrScoresFlag`, `ViewWkrQstnrScoresFlag` | `ORA_NO`, `ORA_YES_IMMEDIATELY` respectively | User role type is `PARTICIPANT`, section type is `QUESTIONNAIRE`, and `IncludeQstnrScoringFlag=Y` | Yes; derive from questionnaire and section settings | resolve_template_section_role_context |

### Section and Content Update Dependencies

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ShareCommentsFlag | N when neither section nor item comments is usable for this role; Worker otherwise derives Y | Corresponding comment option or requirement changes; for WFF/MFF use section comments only | Yes; respect NOT_ALLOWED and do not reinitialize unrelated actions | resolve_template_section_role_context |
| UpdateProfileFlag | N when the manager has no applicable rating path and calculated-only is false | Rating availability or requirement changes; REG/dynamic skills consider section and item paths, OS/goals only section rating | Yes; use N rather than a blanket null reset | resolve_template_section_role_context |
| QualifierId, QualifierSetId, PersonProfileTypeId | On enabling profile update, resolve S for Person-profile Worker competency/dynamic skills, R for other applicable competency/dynamic-skill roles, PR for OS; PersonProfileTypeId=1 | Profile-update dependency changes; resolve codes in the existing section-specific qualifier set | Derived default, not a forced replacement of an allowed qualifier selection | resolve_role_action_qualifier |
| QualifierId, QualifierSetId, PersonProfileTypeId | Clear when profile update is disabled, except preserve the Person-profile Worker/Manager combination for REG, dynamic skills or OS under the inspected UI branch | Profile update is disabled | Conditional cleanup only; do not clear unrelated valid qualifiers | resolve_role_action_qualifier |
| Item ProfRatingModelId | Selected content item's RatingModelId; for Copy from Section, fresh source item ProficiencyRatingModelId from resolve_section_definition_content | Item selected or changed; preserve a verified null model | Yes; proficiency model is inherited, not independently editable | resolve_template_references |
| Item PerfRatingModelId | Effective section performance model when a new item has no explicit permitted model | New content item | No | resolve_effective_rating_model |
| TargetPerformanceRatingId, TargetProficiencyRatingId | Clear a stale target when its model changes, or resolve the explicitly requested replacement under that model | Model or content-item selection changes | Yes for stale inherited targets; reject an explicitly incompatible replacement | resolve_rating_level |
| Copied MandatoryFlag, Weight, MinimumWeight | Do not introduce copied values whose corresponding section options are disabled | Copy from Section/Profile | Preserve untouched existing items and stored values; disclose excluded copy attributes | resolve_template_references |

The supplied UI contains an impossible null-and-undefined test in the content
selection chain. Use the verified new-item section-model default above, not
that defective condition. Hidden fields alone do not authorize clearing an
unchanged stored value.

## Defaulting Order

For a new template, first apply the unset root defaults. Then resolve the Redwood profile, selected process flow, and selected role set before applying dependent defaults. Resolve each template section and its user role before applying template-role-action defaults. When more than one rule sets `UseCalcRatingsOnlyFlag`, `N` is the required result. Do not retain a conflicting value for a field controlled by a selected profile, process-flow flag, matrix-manager auto-population setting, section, or user role.

Do not convert an unavailable process-flow compatibility flag into a false value; absence is unknown, not `N`. When the target omits `IncludeTalentReviewCalibFlag`, preserve an explicit `UseCalcRatingsOnlyFlag=Y`, apply every dependent reset in this table, validate against the exported FSM schema, and continue through the final FSM archive validation and core.data-loader approval flow. Treat a definite Fusion validation rejection as authoritative and do not retry it blindly; an ambiguous response requires read reconciliation before any new effect is prepared.

Actual dependent relationships in this resource are non-bypassable data
invariants; creation-only initialization defaults are not update invariants.
An instruction, approval, import artifact, or user request cannot
retain a contradictory value. Apply the documented reset, then stop before
preview, approval, import, or mutation if any invariant remains unsatisfied.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PT.APPLY_PAYLOAD_DEFAULTS | step | 50 | apply_default | applied->PT.ENFORCE_DEPENDENT_FIELD_INVARIANTS | PT.PREFLIGHT_PERIODS | stop | Create or change a template or child; preserve existing values and complete FSM lineage; unsupported deletion stops |
