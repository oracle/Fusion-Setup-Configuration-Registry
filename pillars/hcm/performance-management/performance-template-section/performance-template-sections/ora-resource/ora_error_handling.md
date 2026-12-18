# Performance Template Sections Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| A requested prerequisite creation/configuration is unsupported by its owning provider | Stop only the affected execution path; retain the safe section blueprint and report the exact owner, requested operation and missing contract. Do not invent a creator, alter existing rating models/Profile Types configuration, or substitute browser/manual-UI proof. |
| A prerequisite provider succeeds but section preparation or import fails | Report partial completion and retain the verified prerequisite reference. Recheck it before resuming; do not replay, delete or modify the successful prerequisite automatically. |
| A configured profile change succeeds but effective state is not yet verified | Follow the PM profile owner's re-login requirement and perform a fresh effective read before resuming the section. A configured write is not proof of feature readiness. |
| SectionRatingModelCode has no value but a calculation-related field is populated | Stop before approval or import; set CalculationRuleCode, CalcMappingCode, DecimalPlaces, FastFormulaId, RoundingRuleCode, and MappingMethodCode to null. |
| A request, approval, or import artifact asks to bypass a dependent-field rule | Apply the documented reset if one exists, then re-evaluate all applicable invariants. Stop before preview, approval, import, or mutation if the payload remains contradictory; do not waive the rule. |
| CalculationRuleCode is Fast Formula but FastFormulaId has no value | Stop before approval or import; select a Performance Rating Calculation formula and populate FastFormulaId. |
| RateSectionFlag is Y but SectionRatingModelCode has no value | Stop before approval or import; preserve explicit rating intent, resolve a compatible model, or route explicitly requested creation through the rating-model owner in SKILL.md. |
| RateSectionFlag is N but dependent fields violate the section-type rules | Clear EnableMgrReasonFlag for every section. For non-Questionnaire sections, also clear WeightSectionFlag and both weights. A Questionnaire with IncludeQstnrScoringFlag=Y may retain requested weighting despite RateSectionFlag=N; with scoring N, clear weighting and both weights. Stop if contradictions remain. |
| WeightSectionFlag is N but SectionWeight or SectionMinWeight has a value | Stop before approval or import; clear both weight fields to null/blank. Fusion rejects 0 for either field when Weight Section is No. |
| SectionWeight is less than SectionMinWeight | Stop before approval or import; correct the weights so SectionWeight is greater than or equal to SectionMinWeight. |
| Goal or Development Goal synchronization has no verified applicable feature path | Stop before approval or import; resolve Redwood or non-Redwood responsive readiness. Do not require the legacy option on the Redwood path, silently enable a profile, or remove an existing setting. |
| Dynamic skills feature or same-section subscriber evidence is missing, ambiguous, or incomplete | Stop before approval or import; distinguish unavailable evidence from missing setup. Resolve both effective feature profiles and one Skill section with both HRA and CONN; do not combine different sections or mutate prerequisites. |
| A competency section has no ReferenceSectionName, an unresolved reference, or a mismatched ReferenceSectionId | Stop before approval or import; resolve the exact competency reference section and populate ReferenceSectionId with its returned SectionId. |
| An item-bearing section (REG, GOAL, ORA_DEVGOAL, ORA_DYNAMIC_SKILLS) uses A, S, or B but EnableItemsFlag or RateItemFlag is not Y | Stop before approval or import; set both fields to Y only for these types. Do not apply this correction to Overall summary. |
| RateItemFlag is Y with RatingTypeCode PER or PAP but PerfRatingModelCode has no value | Stop before approval or import; select a compatible performance rating model or set it from SectionRatingModelCode when section-rating reuse is enabled. |
| A new record inherited a business or configuration value from an exported comparator | Stop before approval or import; retain only comparator structure, required transport/relationship fields, formatting, and required translations. Clear each unrequested and non-defaulted field to null, N for flags, or 0 for numeric amounts and counts; use null for SectionWeight and SectionMinWeight when WeightSectionFlag is N. |
| SectionTypeCode is WFF or MFF and a restricted field is populated | Stop before approval or import; retain only Name, Description, Comments, DateFrom, DateTo, StatusCode, and SectionTypeCode as business values, clear other configuration fields, and set Boolean fields to N. |
| SectionTypeCode is QUESTIONNAIRE and a restricted field is populated | Stop before approval or import; retain only Name, Description, Comments, DateFrom, DateTo, StatusCode, SectionTypeCode, IncludeQstnrScoreOsFlag, IncludeQstnrScoringFlag, WeightSectionFlag, SectionWeight, and SectionMinWeight as business values, clear other configuration fields, and set non-excepted Boolean fields to N. |
| An FSM CSV member uses blanket quoting | Stop before approval or import; remove quotes from headers and values that do not require CSV escaping, preserve quotes only for values containing a comma, double quote, carriage return, or line feed, then rebuild and revalidate the ZIP. |
| Unsupported competency text-field section is proposed | Do not configure it for a performance document; select a supported competency configuration |
| Calculated-rating prerequisites are incomplete | Do not represent the calculated rating as ready; complete the rating model, rule, and template activation settings |
| Multiple competency prerequisite is missing | Stop the multiple-section design until Enhanced Talent Profile Management and the required Competencies Templates are available |
| Writing Assistant data is absent | Do not claim that suggestions are available; report the content-owner upload/save prerequisite and the missing automated upload contract rather than creating a section-local route |
| HDL update is expected to enforce comment limits or manual-versus-calculated justification | Explain that the supplied documentation does not enforce those controls for HDL updates |
| REST describe metadata is unavailable or does not support a submitted field | Stop before the mutation path; do not guess field updateability or post the field |
| REST target lookup returns no match or an in-use section for an update or delete | Stop before the mutation path and report the resolved target state |
| REST request fails entity, authorization, or payload validation | Preserve the returned validation category and correct the request; do not automatically retry a POST, PATCH, or DELETE |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Missing prerequisite | A required setup, model, formula, template, or uploaded content is unavailable | Complete the dependency and repeat the design review |
| Invalid configuration | The section type or selected processing behavior conflicts with documented support | Correct the section design |
| Enforcement limitation | The requested control is expected to be enforced through HDL | Use the documented interactive evaluation path or revise the expectation |
| Input validation | REST metadata, field, domain, or cross-field validation rejects the request | Correct the payload and restart the selected workflow from validation |
| Auth/authz | Caller lacks permission or the target is locked by authorization or in-use state | Stop and obtain the authorized path; do not retry the mutation automatically |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Design review result | The missing or invalid setting, its affected section type, and the documented corrective action |
| HDL limitation | That the documented comment-limit and manager-justification enforcement does not apply to HDL updates |
| Direct REST refusal | The rejected field or action, the resolved target state when available, and the safe corrective action |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Direct REST execution is requested from this resource set | Do not treat these validation resources as a write contract or execute POST, PATCH, or DELETE; a selected task execution workflow, preview, and current explicit approval are required |
| A validated export/template exists for this CSV-enabled task | Use its unchanged layout and required parent/translation rows through `core.data-loader`; do not invent fields or relationship rows. |
| A prerequisite is missing | Do not treat the section design as complete or ready for calculated ratings or Writing Assistant |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| HRA_SECTIONS.READINESS_GATE | decision | 70 | execution_gate | ready->HRA_SECTIONS.DONE;not_ready->HRA_SECTIONS.HANDLE_ISSUES | HRA_SECTIONS.ENFORCE_DESIGN | continue | Design enforcement passed |
| HRA_SECTIONS.HANDLE_ISSUES | step | 80 | error_handler | reported->RETURN_ISSUES | none | stop | Any validation, dependency, invariant, design, readiness, or REST safeguard issue is found |
| HRA_SECTIONS.DONE | terminal | 90 | terminal | none | HRA_SECTIONS.READINESS_GATE | stop | The documentation-backed design review is complete |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Issues have been disclosed for correction |

## Source Material

| Source | Used For |
|---|---|
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-managers-can-justify-difference-in-manual-and-calculated-ratings.html | Justification enforcement limit for HDL updates |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-set-the-minimum-and-maximum-character-limits-for-evaluation-comments.html | Comment-limit enforcement limit for HDL updates |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-upload-writing-assistant-data-using-spreadsheets.html | Writing Assistant upload and save behavior |
| https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-set-up-writing-assistant-for-performance-documents.html | Writing Assistant prerequisites |
