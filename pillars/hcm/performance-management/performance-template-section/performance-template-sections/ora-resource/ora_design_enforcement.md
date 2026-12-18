# Performance Template Sections Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---:|---|---|
| 1 | Select type-specific content behavior | Configure competency, goal, development-goal, questionnaire, summary, or final-feedback behavior consistent with the selected type |
| 2 | Complete rating design | Where ratings are used, align rating models, calculation rule, weights, rounding, mapping, and role visibility |
| 3 | Complete optional feature prerequisites | Meet the documented prerequisites for multiple competency sections, person-profile competencies, and Writing Assistant |
| 4 | Review disclosure and enforcement limits | Confirm role visibility and understand the documented limits of comment and justification enforcement for HDL updates |
| 5 | Enforce dependent-field invariants | Re-evaluate every applicable conditional relationship after normalization. A bypass request or residual contradiction blocks the run. |
| 6 | Protect direct REST operations | Reject derived fields, invalid conditional combinations, and changes that bypass in-use, authorization, or destructive-transition safeguards |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Content, rating or consumer section design is supplied | Recommendation | | Optional advice does not block valid Keep or Skip choices; standalone section setup does not require a consumer template | Evaluate PMDOC07/PMDOC08 and applicable linked component recommendations under the Product Recommendation contract below, reusing existing rating/content/feature checks | Apply changes the displayed proposal only |
| A competency section has a text field type | Blocker | | The type is unsupported in performance documents | Use a supported competency configuration | Yes |
| Multiple competency sections are used | Blocker | | Enhanced Talent Profile Management or its Competencies Template sections are unavailable | Resolve existing compatible sections; explicit prerequisite creation uses the Profile Types owner in SKILL.md only when supported. Preserve its no-update boundary | Yes |
| Calculated ratings are configured | Blocker | | Rating model, calculation rule, or template calculated-rating activation is incomplete | Complete the section and template settings before using calculated ratings | Yes |
| RateSectionFlag is Y | Blocker | find_active_rating_model | SectionRatingModelCode has no value | Resolve a compatible model; requested creation belongs to the rating-model owner. Preserve explicit rating intent while blocked; change it only if the user revises scope | Yes |
| RateSectionFlag is N and SectionTypeCode is not QUESTIONNAIRE | Blocker | | WeightSectionFlag or EnableMgrReasonFlag is not N, or SectionWeight or SectionMinWeight is not null | Set the flags to N and both weights to null | Yes |
| SectionTypeCode is QUESTIONNAIRE | Blocker | | RateSectionFlag or EnableMgrReasonFlag is not N; or IncludeQstnrScoringFlag is N while IncludeQstnrScoreOsFlag or WeightSectionFlag is Y or either weight is populated | Keep manual rating and manager justification off. With scoring Y, allow requested weighting independently of RateSectionFlag; with scoring N, clear total-score inclusion, weighting and weights | Yes |
| Any documented dependent-field rule applies | Blocker | | The normalized payload retains a contradictory value, or a request asks to bypass the rule. | Apply the required reset and re-evaluate all applicable relationships. If any invariant remains unsatisfied, stop before preview, approval, import, or mutation; no request or approval can waive it. | Yes, only by making the payload compliant |
| WeightSectionFlag is N | Blocker | | SectionWeight or SectionMinWeight is not null | Clear both weight fields before import | Yes |
| SectionWeight and SectionMinWeight are supplied | Blocker | | SectionWeight is less than SectionMinWeight | Correct the weights before import | Yes |
| A Goal or Development Goal section is newly synchronized | Blocker | verify_synchronized_goals_profile_option | Neither the Redwood path nor the non-Redwood responsive path is verified, or applicable feature evidence is unavailable | Resolve the documented feature mode. Do not require the legacy flag when Redwood is Y, silently enable a profile, or clear an existing section setting | Yes |
| A competency section is configured | Blocker | resolve_competency_reference_section | ReferenceSectionName is absent, does not resolve to exactly one competency profile section, or ReferenceSectionId differs from the resolved SectionId | Resolve the reference and populate ReferenceSectionId from the returned SectionId | Yes |
| CalculationRuleCode is A, S, or B and SectionTypeCode is REG, GOAL, ORA_DEVGOAL, or ORA_DYNAMIC_SKILLS | Blocker | | EnableItemsFlag or RateItemFlag is not Y | Set both flags to Y for these item-bearing types only; never enable item processing on Overall summary (OS) because of its calculation rule | Yes |
| RatingTypeCode is PER or PAP with RateItemFlag Y | Blocker | find_active_rating_model | PerfRatingModelCode has no value | Select a compatible performance rating model or use the section rating model | Yes |
| A new section is cloned from an exported comparator | Blocker | | A business or configuration value was inherited without an explicit user value or documented default | Clear the value to null, N for flags, or 0 for numeric amounts and counts; when WeightSectionFlag is N, clear SectionWeight and SectionMinWeight to null. Retain only structural, transport, relationship, and required translation fields from the comparator | Yes |
| SectionTypeCode is WFF or MFF | Blocker | | A non-excepted configuration field is populated or a Boolean field is not N | Retain only Name, Description, Comments, DateFrom, DateTo, StatusCode, and SectionTypeCode; clear other configuration fields and set Boolean fields to N | Yes |
| SectionTypeCode is QUESTIONNAIRE | Blocker | | A field outside Name, Description, Comments, DateFrom, DateTo, StatusCode, SectionTypeCode, IncludeQstnrScoreOsFlag, IncludeQstnrScoringFlag, WeightSectionFlag, SectionWeight, and SectionMinWeight is populated, or a non-excepted Boolean field is not N | Clear other configuration fields and set non-excepted Boolean fields to N | Yes |
| CalculationRuleCode is Fast Formula | Blocker | | FastFormulaId has no value | Select a verified Performance Rating Calculation formula. Explicit creation follows the Fast Formulas owner in SKILL.md; hold import if its specific contract or readback is unavailable | Yes |
| Writing Assistant is enabled | Blocker | | The section is not Profile Content for competencies, or required tips and feedback suggestions are not uploaded | Configure the Profile Content section and retain missing competency content as owner work; this task does not provide an automated content uploader | Yes |
| Manager justification is enabled | Warning | | The design expects employees to view the manager justification | The justification is visible to management hierarchy, eligible HR specialists, and qualifying matrix managers, not employees | Yes |
| Comment character limits are configured | Warning | | The design relies on HDL to enforce limits | Use interactive performance-document evaluation tasks for enforcement; the documented limit is not enforced by HDL updates | Yes |
| A direct REST mutation is proposed | Blocker | resolve_section_describe | Payload includes derived meanings, InUseFlag, SectionDefnInUseFlag, or other non-updateable attributes | Use describe metadata to construct only the permitted operation payload | Yes |
| A direct REST update or delete is proposed | Blocker | resolve_section_by_id | The target is in use, immutable for the change, or caller lacks the required manage/delete permission | Stop before the mutation; correct the target or obtain the required authorized workflow and approval | No |
| Child items are supplied | Blocker | | Parent state does not permit children, ContentItemId is duplicated or inapplicable, or child values conflict with parent-governed rating models and flags | Remove invalid child rows or correct the parent configuration before submission | Yes |
| Dynamic skills is selected | Blocker | verify_dynamic_skills_profile_options | Redwood performance documents/goals or Skills Enrichment is not verified enabled | Keep the prerequisite pending; a profile change requires the existing owner's separately approved workflow | Yes |
| Dynamic skills is selected | Blocker | resolve_dynamic_skill_reference_section | No unique selected Skill section has both HRA and CONN assignments, or ReferenceSectionId differs from that section | Resolve the same-section intersection; different sections and incomplete collections are insufficient. Do not create or change subscriber assignments in this task | Yes |
| LOV-backed configuration is supplied | Blocker | resolve_section_status | A supplied status, section type, calculation, decimal, mapping, item processing, or goal-plan evaluation value does not resolve through its documented LOV | Resolve every supplied value through its field-specific resolver and correct invalid codes | Yes |
| Rating or profile references are supplied | Blocker | find_active_rating_model | A rating model, rating level, profile type section, content type, or specified profile is outside its documented LOV scope | Resolve the reference through its field-specific resolver and correct the selection | Yes |

## Best-practice Recommendations

Use the shared [Product Recommendation contract](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#product-recommendation-contract)
for presentation, Apply/Keep/Skip, persistence and resume. Version 1.0-draft;
source review 2026-10-23; proposed practices await product-owner review.

| Recommendation ID | Applies When | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| PMDOC07 | Adding competencies, performance goals or development goals | Choose maintained content and the applicable synchronized-goal design; see PMDOC07 below | Apply; Keep as configured with reason; Skip | Recheck content source, release/mode, feature evidence and goal-plan matching |
| PMDOC08 | Configuring ratings, calculations or weights | Document and test reproducible numeric and mapped ratings; see PMDOC08 below | Apply; Keep as configured with reason; Skip | Recalculate affected cases after changes to models, methods, weights or rounding |

### PMDOC07 — Content and synchronized goals

Use when adding competencies, performance goals or development goals. Proposed
implementation practice: prefer maintained model-profile competencies for
job-related content; use static content only where it applies across the
population. The proposed PM policy prefers synchronized goals for Redwood goal
sections; it is not a verbatim universal Oracle support restriction and must not
silently replace a valid alternative. Configurable choices: content source and
the supported synchronization mode depend on the design and target release.
Product constraints: native Redwood templates synchronize goals by default;
do not require legacy profile flags for that path or assume an existing
responsive document converts merely by opening Redwood. For explicit sync
setup, reuse the existing feature resolver to validate applicable profile,
section/template settings and synchronization-process evidence. Match document
type, review period, Evaluation Type and active goal plan. Synchronized goal
weights are governed by the goal plan, not independent document overrides.
This advice does not change profiles, goal plans or schedule synchronization.
Oracle sources: [Profile content example](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/create-a-performance-template-section-for-profile-content.html),
[Goals in documents](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-performance-documents-work-with-performance-goals.html),
[Explicit synchronized-goal setup](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/automate-synchronized-goals-in-performance-documents.html),
[Native Redwood synchronization](https://docs.oracle.com/en/cloud/saas/talent-management/fapqa/how-do-i-enable-automatic-sync-of-goals-in-redwood-performance-documents.html).

### PMDOC08 — Reproducible ratings

Use when configuring ratings, calculations or weights. Configurable choices:
distinguish manual, calculated and calculated-only behavior; record the rating
models, calculation methods, item/section weights and applicable required totals,
decimal places, rounding and rating-level mapping. Product constraint: a
calculated overall rating uses calculated section ratings, not substituted
manual section ratings. Reuse the existing model, weighting and calculated-only
dependency checks. Proposed implementation practice: test both the numeric
result and mapped rating level; use fast formulas only for a defined business
requirement with test cases. Neither a five-level scale nor 40/60 weights is a
universal default. Formula creation and any live verification retain their
existing owner route and approval gates.
Oracle sources: [Calculated-rating guidelines](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-setting-up-calculated-ratings-in-performance.html),
[Average-method calculations](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-performance-ratings-using-the-average-method-are-calculated.html).

For consumer context, reuse [PMDOC04](../../../performance-process-flow/performance-process-flows/ora-resource/ora_design_enforcement.md#pmdoc04--business-tasks-drive-the-design)
for task/section fit, [PMDOC05](../../../performance-role/performance-roles/ora-resource/ora_design_enforcement.md#pmdoc05--contribution-and-access)
for role contribution/access, and [PMDOC09](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#pmdoc09--complete-feedback-configuration)
for questionnaire feedback. These links neither duplicate their definitions nor
authorize this task to configure the consumer.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| HRA_SECTIONS.ENFORCE_DEPENDENT_FIELD_INVARIANTS | decision | 50 | design_enforcement | conforming->HRA_SECTIONS.ENFORCE_DESIGN;blocked->HRA_SECTIONS.HANDLE_ISSUES | HRA_SECTIONS.APPLY_DEFAULTS | continue | Every applicable dependent-field rule is normalized and compliant |
| HRA_SECTIONS.ENFORCE_DESIGN | decision | 60 | design_enforcement | conforming->HRA_SECTIONS.READINESS_GATE;blocked->HRA_SECTIONS.HANDLE_ISSUES | HRA_SECTIONS.ENFORCE_DEPENDENT_FIELD_INVARIANTS | continue | A section design or direct REST request is ready for final review |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_section_describe | A direct REST request is prepared | Permitted fields and updateability | ora_reference_lookups.md |
| resolve_section_by_id | A direct REST update or delete is proposed | Target identity, object version, current values, and in-use flags | ora_reference_lookups.md |
| resolve_section_status | A common-lookup configuration value is supplied | Validated Status code and Meaning | ora_reference_lookups.md |
| resolve_item_rating_type | Item processing values are supplied | Validated RatingType code and Meaning | ora_reference_lookups.md |
| resolve_goal_plan_evaluation_type | Synchronized Performance Goals is configured | Validated evaluation-type code and Meaning | ora_reference_lookups.md |
| find_active_rating_model | Rating model or level values are supplied | RatingModelId and effective model identity | ora_reference_lookups.md |
| resolve_competency_content_type | Profile Content values are supplied | Competency ContentTypeId | ora_reference_lookups.md |
| resolve_competency_reference_section | A competency section is configured | Effective competency profile-section identity | ora_reference_lookups.md |
| verify_synchronized_goals_profile_option | Goal or Development Goal synchronization is configured | Verified Redwood or responsive synchronization mode | ora_reference_lookups.md |
| verify_dynamic_skills_profile_options | Dynamic skills is selected | Effective Redwood and Skills Enrichment feature state | ora_reference_lookups.md |
| resolve_dynamic_skill_reference_section | Dynamic skills is selected | Same Skill SectionId with both HRA and CONN subscriber assignments | ora_reference_lookups.md |

## Source Material

| Source | Used For |
|---|---|
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/considerations-for-creating-performance-template-sections.html | Supported section types, content behavior, and ratings |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-can-i-create-multiple-competency-type-sections.html | Multiple competency-section constraints |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/Chunk1140664948.html | Supplied Oracle documentation reference for the functional area |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/Chunk1276566370.html | Supplied Oracle documentation reference for the functional area |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-managers-can-justify-difference-in-manual-and-calculated-ratings.html | Manager-justification visibility and enforcement limitations |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/create-a-performance-template-section-for-profile-content.html | Profile Content section example |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/create-a-performance-template-section-for-performance-goals.html | Performance Goals section example |
