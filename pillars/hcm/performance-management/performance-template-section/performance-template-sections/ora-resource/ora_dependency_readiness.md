# Performance Template Sections Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---:|---|---|
| 1 | Profile Management and rating models | Make required competency templates, profile options, and rating models available before selecting them in a section |
| 2 | Goal or development-goal source | Resolve the section's synchronization mode, Evaluation Type or development-goal inclusion policy. Goal-plan/document-type/review-period matching belongs to Performance Templates when deploying the section in a period; it is not a prerequisite for standalone section creation |
| 3 | Calculated-rating design | Select calculation, rounding, mapping, and visibility settings for sections that use calculated ratings |
| 4 | Writing Assistant content | Upload competency feedback suggestions and development tips before relying on Writing Assistant |
| 5 | REST request metadata | Read the resource describe metadata and, for updates or deletes, resolve the target section before taking a mutation path |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| HRA_SECTIONS.SELECTED_PROFILE_SOURCE | Selected profile/content source | Conditional | Profile-content configuration names a specific profile or profile-type/content source | Verify | Declared profile/content LOV and owning provider read contract | resolve_section_profile_source | Reference-section identity alone does not prove the selected profile, source contents, active state or effectivity | Resolve the selected sources; route explicitly requested maintenance to the existing owner. Unsupported full-source verification blocks only the affected profile-content branch | Unique effective source and parent/content evidence |
| HRA_SECTIONS.RATING_MODEL | Profile Rating Model | Conditional | RateSectionFlag is Y or a section is calculated | Required | Profile Management setup | find_active_rating_model | A rating model is required for a rated section and to enable calculated ratings | Resolve a compatible model first; explicit new-model intent uses Profile Rating Model Configuration through SKILL.md, followed by verified readback and consumer resolution | Rating model |
| HRA_SECTIONS.FAST_FORMULA | Performance Rating Calculation Fast Formula | Conditional | CalculationRuleCode is Fast Formula | Required | Manage Fast Formulas setup | | FastFormulaId is required to calculate the section rating | Resolve or obtain verified owner evidence for the exact formula before enabling the method. Explicit creation uses the Fast Formulas handoff in SKILL.md; an unsupported formula-specific contract blocks the affected import | FastFormulaId |
| HRA_SECTIONS.MULTI_COMPETENCY | Enhanced Talent Profile Management and Competencies Template | Conditional | Multiple competency-type sections are needed | Required | Enhanced Talent Profile Management | | Multiple competency sections rely on competency sections defined from Competencies Templates | Use the declared profile-section lookup and owning Profile Types workflow in SKILL.md for explicitly requested supported creation; do not update existing setup or invent a provider route | Competency section names |
| HRA_SECTIONS.PERSON_PROFILE_COMP_SECTION_OPTION | Person profile competency section profile option | Conditional | Person profile competencies are selected | Required | PM Manage Administrator Profile Values effective result | verify_person_profile_comp_section_option | The option enables person-profile competency sections | Confirm the returned ProfileOptionValue is Y before configuring person profile competencies | Confirmed effective ProfileOptionValue |
| HRA_SECTIONS.WRITING_ASSISTANT | Feedback suggestions and development tips | Conditional | Writing Assistant is enabled for managers | Required | Profile Management Item Catalog spreadsheet flow | | Writing Assistant suggestions are associated with competencies and proficiency levels | Report the required upload/save as separately owned content work. The section workflow has no declared automated Writing Assistant uploader; do not claim readiness or invent a route | Competencies, feedback suggestions, development tips |
| HRA_SECTIONS.REST_METADATA | REST describe metadata | Yes | A direct REST create, update, delete, or child-item request is proposed | Lookup | GET /latest/talentPerformanceTemplateSections/describe | resolve_section_describe | Describe metadata is authoritative for less-common field updateability | Resolve permitted fields before preparing the request | Writable attributes and updateability |
| HRA_SECTIONS.EXISTING_SECTION | Existing section identity and in-use state | Conditional | A direct REST update or delete is proposed | Lookup | GET /latest/talentPerformanceTemplateSections/{SectionId} | resolve_section_by_id | In-use state, object version, and current values constrain safe change and deletion | Resolve the exact target and stop if it is in use or cannot be changed | SectionId, ObjectVersionNumber, InUseFlag, SectionDefnInUseFlag, Status, SectionType |
| HRA_SECTIONS.CONFIGURATION_LOVS | Section configuration lookup values | Conditional | Root fields use Status, SectionType, CalculationRule, DecimalPlaces, MappingMetric, RoundingRule, or MappingMethod | Lookup | core.fusion-api.apps-common.lookups via /fscmRestApi selected lookup view | resolve_section_status | The caller must use supported codes rather than display meanings | Resolve each supplied code with its field-specific resolver through the core skill | Validated code and meaning |
| HRA_SECTIONS.ITEM_LOVS | Item-processing lookup values | Conditional | RatingType or ItemCalculationType is supplied | Lookup | core.fusion-api.apps-common.lookups via /fscmRestApi selected lookup view | resolve_item_rating_type | Item processing requires valid type and calculation codes | Resolve each supplied code with its field-specific resolver through the core skill | Validated code and meaning |
| HRA_SECTIONS.GOAL_PLAN_EVALUATION | Goal-plan evaluation type | Conditional | Synchronized Performance Goals uses EvaluationType | Lookup | core.fusion-api.apps-common.lookups via /fscmRestApi selected lookup view | resolve_goal_plan_evaluation_type | The evaluation type determines the eligible goal-plan mapping | Resolve the supplied evaluation type through the core skill | Validated evaluation-type code and meaning |
| HRA_SECTIONS.SYNCHRONIZED_GOALS_OPTION | Synchronized goals feature mode | Conditional | A Goal or Development Goal section is prepared | Lookup | PM Manage Administrator Profile Values effective results for the selected target/session | verify_synchronized_goals_profile_option | Redwood defaults synchronization on; the non-Redwood responsive path has separate prerequisites | Resolve the applicable mode before applying defaults or accepting explicitly enabled synchronization; never require the legacy flag for the Redwood path | Verified synchronization mode and effective profile values |
| HRA_SECTIONS.DYNAMIC_SKILLS_FEATURES | Dynamic skills feature profiles | Conditional | Dynamic skills is selected | Lookup | PM Manage Administrator Profile Values effective results for the selected target/session | verify_dynamic_skills_profile_options | The UI requires both Redwood performance documents/goals and Skills Enrichment | Preserve the requested type while prerequisites are unresolved; do not silently enable profiles | Verified feature state |
| HRA_SECTIONS.DYNAMIC_SKILLS_SUBSCRIBERS | Same Skill section subscriber intersection | Conditional | Dynamic skills is selected | Lookup | Scoped profile-section subscriber LOV | resolve_dynamic_skill_reference_section | Performance Management and Skills Center must subscribe to the same Skill section | Require a unique eligible section, or disambiguate; missing setup must be handled by its owning approved workflow, not by this lookup | ReferenceSectionId |
| HRA_SECTIONS.RATING_MODEL_LEVEL | Rating model and rating levels | Conditional | Section or child item supplies rating model or target rating level | Lookup | Supplied talentRatingModels and ratingLevelsLOV endpoints | find_active_rating_model | Selected model and level must be valid in the effective model scope | Resolve the model, then resolve the level for that model | RatingModelId and valid rating level |
| HRA_SECTIONS.PROFILE_CONTENT_LOVS | Competency content, reference section, profile type section, and specified profile | Conditional | Profile Content fields are supplied | Lookup | Supplied contentTypesLOV, profileTypeSectionsLOV, and profilesLov endpoints | resolve_competency_reference_section | Profile-content values must be valid for the selected content and subscriber scope | Resolve content type first, then resolve the competency reference section and populate ReferenceSectionId from its SectionId; resolve profile type section or profile as applicable | ContentTypeId, ReferenceSectionId, SubscriberCode, ProfileId |

## Dependency Classification

Use the [conditional planning contract](../../../performance-guidance-dependencies.md)
for classifications, provenance and cross-task sequencing. Rated sections require
their selected models; unrated sections do not acquire a rating-model dependency
from a graph edge. For synchronized sections, this task owns section mode and
Evaluation Type checks; Performance Templates owns document-type/review-period/
active-goal-plan matching when the section is used in a period. Do not make a
consumer template or a goal plan mandatory for standalone section creation.

Reference dependencies use existing compatible setup; they do not authorize
creation. Explicit requests for prerequisite creation/configuration use the
owner handoffs in SKILL.md, including the rating-model and Profile Types
providers' create-only limits. Feature checks and requested profile changes
belong to PM Manage Administrator Profile Values. A provider's unsupported
operation or missing verification contract remains a blocker; task metadata
alone is not executable capability.

Retain unresolved owner work in safe planning, with its affected section and
next action. Hold the affected import until verified prerequisites pass the
consumer checks. Preserve partial success without automatic replay. Downstream
template activation is separate from creating the reusable section; do not
require or mutate a template for a standalone section request.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Required | A documented prerequisite must be available before the section configuration can be considered complete | No |
| Conditional | The prerequisite applies only to the selected section design | No |
| Lookup | A reference or feature must be resolved before applying the section rules | Read only through the named resolver; no implicit creation or update |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| HRA_SECTIONS.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->HRA_SECTIONS.APPLY_DEFAULTS;missing->HRA_SECTIONS.HANDLE_ISSUES | HRA_SECTIONS.REFERENCE_LOOKUPS | continue | Reference lookups completed |
