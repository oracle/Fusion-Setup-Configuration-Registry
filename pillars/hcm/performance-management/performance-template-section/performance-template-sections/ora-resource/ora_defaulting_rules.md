# Performance Template Sections Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CalculationRuleCode, CalcMappingCode, DecimalPlaces, FastFormulaId, RoundingRuleCode, MappingMethodCode | null | SectionRatingModelCode has no value. This rule takes precedence over calculation-related defaults. | Yes | |
| EnableItemsFlag | Y | An item-bearing section (REG, GOAL, ORA_DEVGOAL, or ORA_DYNAMIC_SKILLS) has an explicit RateItemFlag=Y request with an omitted EnableItemsFlag, and its prerequisite is normalized under ora_input_validation.md. Do not override an explicit N; resolve that contradictory request first. | No | |
| EnableSyncFlag; EvaluationTypeCode | Y; ORA_HRA_EVAL_TYPE_DEFAULT | A new Goal section (GOAL) resolves to Redwood synchronization mode. | Yes | verify_synchronized_goals_profile_option |
| EnableSyncFlag | Y | A new Development Goal section (ORA_DEVGOAL) resolves to Redwood synchronization mode. | Yes | verify_synchronized_goals_profile_option |
| EnableSyncFlag | N | A new Goal or Development Goal section resolves to non-Redwood mode and synchronization was not requested. The legacy option permits selection; it does not default the checkbox on. | No | verify_synchronized_goals_profile_option |
| EvaluationTypeCode | ORA_HRA_EVAL_TYPE_DEFAULT | A new Goal section has EnableSyncFlag=Y and no supplied evaluation type. | No | |
| ReferenceSectionId | resolved SectionId for the supplied ReferenceSectionName | The section is a competency section. | Yes | resolve_competency_reference_section |
| ReferenceSectionId | Resolved Skill SectionId | The section is Dynamic skills and its same-section subscriber prerequisite is satisfied. | Yes | resolve_dynamic_skill_reference_section |
| WeightSectionFlag; SectionWeight; SectionMinWeight; EnableMgrReasonFlag | N; null; null; N | RateSectionFlag is N and the section is not Questionnaire. | Yes | |
| EnableMgrReasonFlag | N | RateSectionFlag is N, including Questionnaire. | Yes | |
| IncludeQstnrScoreOsFlag; WeightSectionFlag; SectionWeight; SectionMinWeight | N; N; null; null | The section is Questionnaire and IncludeQstnrScoringFlag is N. | Yes | |
| SectionWeight; SectionMinWeight | null; null | `WeightSectionFlag` is N. | Yes | |
| CalcMappingCode; DecimalPlaces; RoundingRuleCode; MappingMethodCode | ORA_NUMERIC_RATING; ORA_2; STD; NEAR | CalculationRuleCode is Average (A) or Fast Formula (ORA_FAST_FORMULA). | Yes | |
| CalcMappingCode; DecimalPlaces; RoundingRuleCode; MappingMethodCode | ORA_POINTS_RANGE; ORA_2; STD; NEAR | CalculationRuleCode is Sum (S) or Band (B). | Yes | |
| EnableItemsFlag; RateItemFlag | Y; Y | CalculationRuleCode is A, S, or B and SectionTypeCode is REG, GOAL, ORA_DEVGOAL, or ORA_DYNAMIC_SKILLS. Never apply this item-processing rule to Overall summary (OS). | Yes | |
| UseSecWeightsForCalc | Y | A new Overall summary section (OS) uses Average (A) and no section-weight calculation preference was supplied. | No | |
| DecimalPlaces; RoundingRuleCode; CalcMappingCode; MappingMethodCode; FastFormulaId; UseSecWeightsForCalc; EnableMgrReasonFlag | null; null; null; null; null; N; N | `CalculationRuleCode` has no value. | Yes | |
| ContentProfileFlag; AddItemsConfirmCritFlag; RateItemFlag; ShowMandatory; EnableChildItemsFlag; UseSpecContentItemFlag; EnableItemCommentsFlag; SkillProgressCode; SkillTypeCode; LockEvalWhenGoalSetFlag | N; N; N; N; N; N; N; null; null; N | `EnableItemsFlag` is N. | Yes | |
| RateItemFlag; RatingTypeCode | N; null | The section is Goal, Development Goal, Competency, or Dynamic Skills and `EnableItemsFlag` is N. | Yes | |
| EnableItemCommentsFlag | Y | The section is Goal, Development Goal, Competency, or Dynamic Skills and `EnableItemsFlag` is Y. | Yes | |
| ShowTargetPerfRtg; ShowTargetProfLevel; RatingTypeCode; UseSecrtgForPerfrtgFlag; PerfRatingModelCode; ItemCalculationCode | N; N; null; N; null; null | `RateItemFlag` is N. | Yes | |
| RatingTypeCode | PER | The section is Goal or Development Goal and `RateItemFlag` is Y. | Yes | |
| RatingTypeCode | PER | The section is Competency (REG), RateItemFlag is Y, EnableChildItemsFlag is not Y, and no valid rating type was supplied. Allowed values remain PER, PRO, and PAP. | No | |
| RatingTypeCode | PRO | The section is Dynamic skills, RateItemFlag is Y, and no valid rating type was supplied. | No | |
| RatingTypeCode; ItemCalculationCode; UseSecrtgForPerfrtgFlag; PerfRatingModelCode | PRO; PRO; N; null | RateItemFlag and EnableChildItemsFlag are both Y. This child-item rule takes precedence over the ordinary item-rating default. | Yes | |
| ShowTargetPerfRtg; UseSecrtgForPerfrtgFlag; PerfRatingModelCode; ItemCalculationCode | N; N; null; PRO | `RatingTypeCode` is PRO. | Yes | |
| ItemCalculationCode; ShowTargetProfLevel | PER; N | `RatingTypeCode` is PER. | Yes | |
| ItemCalculationCode | PRO | `RatingTypeCode` is PAP and no item calculation is supplied. Allowed values are PER, PRO, and PAP. | No | |
| PerfRatingModelCode | SectionRatingModelCode | `RatingTypeCode` is PER or PAP, `RateItemFlag` is Y, and `UseSecrtgForPerfrtgFlag` is Y. | Yes | |
| SkillProgressCode | ORA_ALL_SKILL | The section is Dynamic Skills and EnableItemsFlag is Y. Disabled item processing clears this value instead. | No | |
| UseWorkerGoalsFlag; UpdateGoalWeightsFlag | Y; Y | The section is Goal and EnableSyncFlag and EnableItemsFlag are both Y. | Yes | |
| UseWorkerGoalsFlag; ExcludeInactiveItemsFlag; IncludeFutureItemsFlag | Y; Y; Y | The section is Development Goal and EnableSyncFlag and EnableItemsFlag are both Y. | Yes | |
| ContentTypeId | 124 | The section is Goal. | Yes | |
| ContentTypeId | 133 | The section is Development Goal. | Yes | |
| ContentTypeId | 104 | The section is Competency. | Yes | |
| ContentTypeId | 134 | The section is Dynamic Skills. | Yes | |
| ContentProfileFlag | Y | The section is Goal, Development Goal, Competency, or Dynamic Skills and EnableItemsFlag is Y. Disabled item processing takes precedence and requires N. | Yes | |
| ContentTypeId; ContentProfileFlag | null; N | The section is not Goal, Development Goal, Competency, or Dynamic Skills. | Yes | |
| Status | A | A new performance section has no supplied status. | Yes | |
| RateSectionFlag | N | A new or regenerated FSM CSV row has no supplied rate-section value. | No | |
| DateFrom | Current date | A new performance section has no supplied DateFrom. | Yes | |
| DateTo | 4712-12-31 | A new performance section has no supplied DateTo. | Yes | |
| SectionType | REG | A direct REST create omits SectionType and no parent template context supplies a section type | Yes | |
| EnableSectionCommentsFlag | Y | SectionTypeCode is OS and EnableSectionCommentsFlag has no supplied value | No | |
| Overall Summary direct-REST inapplicable flags | N for EnableItemsFlag, ContentProfileFlag, FreeFormAllowedFlag, AddItemsConfirmCritFlag, RateItemFlag, UseSecrtgForPerfrtgFlag, ShowSectionWeight, ShowSectionMinWeight, ShowMandatory, ShowCritical, ShowDescription, ShowMeasurement, ShowDueDate, ShowReminderDate, ShowOwnedBy, ShowStatus, ShowPercentComplete, UseProfileFlag, UseSpecProfileFlag, UseWorkerGoalsFlag, UseSpecContentItemFlag, ShowTargetPerfRtg, and ShowTargetProfLevel; null for ContentTypeId, RatingTypeCode, PerfRatingModelId, ItemCalculationCode, ProfileTypeId, and ProfileId | SectionTypeCode is OS and a direct REST create or update is prepared | Yes | resolve_section_describe |
| Final Feedback configuration fields | null for CalculationRuleCode, CalcMappingCode, DecimalPlaces, FastFormulaId, RoundingRuleCode, MappingMethodCode, RatingTypeCode, ItemCalculationCode, SectionRatingModelCode, ContextName, PerfRatingModelCode, ProfileTypeCode, ProfileCode, ReferenceSectionName, ReferenceProfileTypeId, EvaluationTypeCode, SectionWeight, SectionMinWeight, SkillProgressCode, and SkillTypeCode; N for all Boolean fields, including RateSectionFlag, WeightSectionFlag, EnableItemsFlag, ContentProfileFlag, FreeFormAllowedFlag, AddItemsConfirmCritFlag, RateItemFlag, UseSecrtgForPerfrtgFlag, ShowTargetPerfRtg, ShowTargetProfLevel, ShowSectionWeight, ShowSectionMinWeight, ShowMandatory, ShowCritical, ShowDescription, ShowMeasurement, ShowDueDate, ShowReminderDate, ShowOwnedBy, ShowStatus, ShowPercentComplete, UseProfileFlag, UseSpecProfileFlag, UseWorkerGoalsFlag, UseSpecContentItemFlag, UseSecWeightsForCalc, EnableChildItemsFlag, ExcludeInactiveItemsFlag, IncludeFutureItemsFlag, UpdateGoalWeightsFlag, EnableItemCommentsFlag, EnableSectionCommentsFlag, EnableSyncFlag, IncludeQstnrScoreOsFlag, IncludeQstnrScoringFlag, EnableMgrReasonFlag, and LockEvalWhenGoalSetFlag | SectionTypeCode is WFF or MFF. Preserve only Name, Description, Comments, DateFrom, DateTo, StatusCode, and SectionTypeCode as business values. Retain ViewInstanceName and derived GroupingKey as required FSM transport fields; retain exported null representation for system ID columns. | Yes | |
| Questionnaire configuration fields | null for CalculationRuleCode, CalcMappingCode, DecimalPlaces, FastFormulaId, RoundingRuleCode, MappingMethodCode, RatingTypeCode, ItemCalculationCode, SectionRatingModelCode, ContextName, PerfRatingModelCode, ProfileTypeCode, ProfileCode, ReferenceSectionName, ReferenceProfileTypeId, EvaluationTypeCode, SkillProgressCode, and SkillTypeCode; N for all Boolean fields except IncludeQstnrScoreOsFlag, IncludeQstnrScoringFlag, and WeightSectionFlag. With IncludeQstnrScoringFlag=Y, preserve requested WeightSectionFlag and applicable weights even though RateSectionFlag=N. | SectionTypeCode is QUESTIONNAIRE. Preserve only Name, Description, Comments, DateFrom, DateTo, StatusCode, SectionTypeCode, and the five named questionnaire fields as business values. Retain ViewInstanceName and derived GroupingKey as required FSM transport fields; retain exported null representation for system ID columns. | Yes | |

## Terminology and Precedence

The import header is `SectionTypeCode`. In these rules, Goal maps to `GOAL` and Development Goal maps to `ORA_DEVGOAL`. Competency and Dynamic Skills are semantic section categories; resolve their supported section-type code through the section-type LOV before generating an import. `CalculationMappingCode` and `UseSectionWeightsForCalculationFlag` in a business request map to CSV headers `CalcMappingCode` and `UseSecWeightsForCalc`.

Apply type-specific Worker/Manager Final Feedback and Questionnaire restrictions first. A scored Questionnaire is an explicit exception to the ordinary manual-rating/weighting dependency: it keeps RateSectionFlag=N but may use WeightSectionFlag=Y. Disabling questionnaire scoring clears IncludeQstnrScoreOsFlag, weighting and weights. For other section types, RateSectionFlag=N clears weighting, weights and manager justification. Independently, WeightSectionFlag=N always clears both weight fields. Calculation-driven item processing applies only to REG, GOAL, ORA_DEVGOAL and ORA_DYNAMIC_SKILLS, not OS.

These are creation and dependent-field defaults, not permission to overwrite unrelated existing values on update. Resolve the applicable feature mode before defaulting synchronization; the Redwood path does not require the legacy synchronized-goals option.

Every conditional relationship in this resource is a non-bypassable data
invariant. An instruction, approval, import artifact, or user request cannot
retain a contradictory value. Apply the required normalization, then stop
before preview, approval, import, or mutation if any invariant remains unsatisfied.

## New-Record Source Isolation

When a new FSM record is based on a comparable exported row, use that row only for CSV layout, required transport and relationship fields, effective-date/key formatting, and required translation lineage. Do not inherit its business or configuration values.

Populate a new business/configuration field only when the user explicitly supplied it or a documented defaulting rule in this resource applies. Otherwise set the field to null; use `N` for a Boolean flag and `0` for a numeric amount or count. For section weights, the specific rule takes precedence: set SectionWeight and SectionMinWeight to null whenever WeightSectionFlag is N. This applies to every inherited setting, including section weighting, synchronization, models, calculation options, item processing, profile/content choices, visibility fields, and comments. Do not use a comparator's populated value as an implied default.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| HRA_SECTIONS.APPLY_DEFAULTS | step | 40 | apply_default | applied->HRA_SECTIONS.ENFORCE_DEPENDENT_FIELD_INVARIANTS | HRA_SECTIONS.CHECK_DEPENDENCIES | continue | Dependencies are ready and documented defaults apply |

## Source Material

| Source | Used For |
|---|---|
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/calculated-ratings.html | Calculated-rating behavior and rollup context |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-setting-up-calculated-ratings-in-performance.html | Decimal, rounding, mapping, and default settings |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-performance-ratings-using-the-average-method-are-calculated.html | Average-method calculation examples and weighting context |
| Supplied PerformanceUI: fragments/performance-template-sections-detail/performance-template-sections-detail-fragment.js::calculationRuleCodeChangeMethod, rateItemFlagDependentAttrs, sectionTypeDependentAttrs, enableItemsFlagDependentAttrs, includeQstnrScoringFlagDependentAttrs; dynamicLayouts/self/talentPerformanceTemplateSections/layout.html::weightSectionFlagTemplate, rateItemFlagTemplate | UI-aligned calculation/rating defaults, enabled-items prerequisite for rated-item requests, disabled-item precedence, synchronized-goal defaulting and the scored-Questionnaire weighting exception |
