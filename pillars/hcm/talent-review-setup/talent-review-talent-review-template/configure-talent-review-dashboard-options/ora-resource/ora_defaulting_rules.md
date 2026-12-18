# Defaulting Rules

Sources: Oracle, Specify General Information About the Meeting Template; developer-provided Dashboard Options metric-configuration export.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Template status / TemplateStatusCode | ACTIVE | A new template omits status | No | |
| Template type / TemplateType | ORA_HRR_TALENT_REVIEW_MEETING | Every supported new Talent Review template; no other template type is supported | No | |
| Template owner / PersonNumber | Current authenticated Fusion user PersonNumber; leave OwnerId blank | A new template omits PersonNumber | No | resolve_authenticated_user_person_number |
| Maximum Records Allowed / MaxMarkersAllowed | 500 | A new template omits the maximum review-population limit | No | |
| Submission process threshold / PopulationSizeForEss | null | A new template omits the submission threshold | No | |
| Metric axis availability / UseAsAxisFlag | Y | A metric omits its box-chart axis availability; set N only when the user explicitly excludes it from box-chart axes | No | |
| Metric display availability / UseAsDisplayOptn | N | A metric omits its display-option availability | No | |
| Metric display preference / DisplayOptnPref | blank | A metric omits its display preference, including when UseAsDisplayOptn is Y | No | |
| Box background / BoxcellBackgroundColor | blank | An XY box label or Single Rating box rating omits boxcell_background_color or supplies a blank value; do not copy metric display colors | No | |
| Display preference null fields / Roldisplayoptnvalue and Ioldisplayoptnvalue | #null | A rating-level display-preference CSV row is generated | No | |
| Predefined metric: Performance | Label=Performance; MetricCode=PERFORMANCE_RATING; DashboardColumnName=PERF_RT_LVL_ID; ContextName=PERFORMANCE_RATING; VarContextName=PERFORMANCE_RATING; GroupingKey={TemplateName},PERFORMANCE_RATING,Performance | The selected metric normalizes to Performance and one or more mapped fields are missing | No | |
| Predefined metric: Potential | Label=Potential; MetricCode=POTENTIAL; DashboardColumnName=POT_RT_LVL_ID; ContextName=POTENTIAL; VarContextName=POTENTIAL; GroupingKey={TemplateName},POTENTIAL,Potential | The selected metric normalizes to Potential and one or more mapped fields are missing | No | |
| Predefined metric: Impact of Loss | Label=Impact of Loss; MetricCode=RISK_IMPACT_OF_LOSS; DashboardColumnName=IMPACT_LOSS_RT_LVL_ID; ContextName=RISK; VarContextName=RISK; GroupingKey={TemplateName},RISK_IMPACT_OF_LOSS,Impact of Loss | The selected metric normalizes to Impact of Loss and one or more mapped fields are missing | No | |
| Predefined metric: Risk of Loss | Label=Risk of Loss; MetricCode=RISK_RISK_OF_LOSS; DashboardColumnName=RISK_LOSS_RT_LVL_ID; ContextName=RISK; VarContextName=RISK; GroupingKey={TemplateName},RISK_RISK_OF_LOSS,Risk of Loss | The selected metric normalizes to Risk of Loss and one or more mapped fields are missing | No | |
| Predefined metric: Overall Competencies Rating | Label=Overall Competencies Rating; MetricCode=SECTION_RATINGS_COMPETENCIES; DashboardColumnName=EXTN_METRIC_VALUE2; ContextName=PERFORMANCE_RATING; VarContextName=COMPETENCY; GroupingKey={TemplateName},SECTION_RATINGS_COMPETENCIES,Overall Competencies Rating | The selected metric normalizes to Overall Competencies Rating and one or more mapped fields are missing | No | |
| Predefined metric: Overall Goals Rating | Label=Overall Goals Rating; MetricCode=SECTION_RATINGS_GOALS; DashboardColumnName=EXTN_METRIC_VALUE1; ContextName=PERFORMANCE_RATING; VarContextName=PERFORMANCE_RATING; GroupingKey={TemplateName},SECTION_RATINGS_GOALS,Overall Goals Rating | The selected metric normalizes to Overall Goals Rating and one or more mapped fields are missing | No | |
| Predefined metric: Talent Score | Label=Talent Score; MetricCode=TALENT_SCORE; DashboardColumnName=TALENT_SCORE_RT_LVL_ID; ContextName=TALENT_SCORE; VarContextName=TALENT_SCORE; GroupingKey={TemplateName},TALENT_SCORE,Talent Score | The selected metric normalizes to Talent Score and one or more mapped fields are missing | No | |
| Custom metric | Label={case-sensitive resolved Name}; MetricCode=SECTION_RATINGS_CUSTOM_{N}; DashboardColumnName=EXTN_METRIC_VALUE{N}; ContextName=CUSTOM_TALENT_RATING; VarContextName=CUSTOM_TALENT_RATING; SectionContext=CUSTOM_TALENT_RATING_{SectionId}; GroupingKey={TemplateName},SECTION_RATINGS_CUSTOM_{N},{Name}; where N begins at 3 and increments in custom-metric request order | The selected metric is not predefined and the target section resolves exactly | No | resolve_custom_rating_section |

## Automatic Owner Default

An omitted owner or "logged-in user" selection triggers automatic resolution
through `resolve_authenticated_user_person_number`; follow the
[logged-in owner procedure](ora_reference_lookups.md#logged-in-owner-resolution)
before asking for an explicit owner. Named username claims may be absent even
when the authenticated `sub` identifies the Fusion login. The caller supplies
the resolved `template.person_number` to the offline builder; the builder
performs no authentication or live owner lookup.

## Create-time Data and Display group commands

Use the single catalog in `../references/data-option-fields.json`. Enable maps
to Y and disable to N. Expand all-data, group, then explicit individual choices;
all-data covers exactly the 26 mapped template flags. All-display covers only
UseAsDisplayOptn on configured metrics; explicit metric choices override it.
Omitted Data options remain blank; never copy export sample values. Omitted
metric display uses its existing N default unless all_display_options supplies
Y/N. Disabling Competency additionally sets Proficiency=N. Do not automatically
enable Competency to satisfy a request for Proficiency. Require a user-selected,
exactly resolved assessment whenever UsePotAssessFlag=Y. QuestionnaireCode is a
reference, not a flag; leave generated QuestionnaireId blank. No reference is
emitted when the action is disabled. Creation only; no update defaulting.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR_TEMPLATE.APPLY_DEFAULTS | step | 11 | apply_default | applied->TR_TEMPLATE.ENFORCE_DESIGN;not_needed->TR_TEMPLATE.ENFORCE_DESIGN | TR_TEMPLATE.RESOLVE_POTENTIAL_ASSESSMENT | stop | Apply documented mappings and defaults to each predefined or custom metric, including Data option group expansion and all-display flags with explicit metric exceptions, otherwise omitted UseAsDisplayOptn=N and a blank omitted DisplayOptnPref. Set the documented null markers only on generated display-preference rows. |
