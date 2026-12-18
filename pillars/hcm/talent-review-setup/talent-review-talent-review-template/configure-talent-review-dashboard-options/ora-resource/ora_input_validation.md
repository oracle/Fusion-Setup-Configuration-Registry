# Input Validation

Sources: Oracle, Configure Talent Review Meeting Templates and linked rating and box-chart topics; a validated comparable Talent Review Dashboard Options FSM export and CSV Template Report.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| FSM package identity | HRR_DASHBOARD_TMPLS.csv with Name, ViewInstanceName, and GroupingKey | Block package validation | Export a comparable Talent Review Dashboard Template configuration. | Always | |
| New template parent configuration | Unique template Name; optional TemplateStatusCode, PersonNumber, MaxMarkersAllowed, and PopulationSizeForEss values | Block package materialization | Supply the template name. Omitted status, owner person number, maximum-records, and submission-threshold values use the documented task defaults. Leave OwnerId blank. | A new template is being created from plain-language input | resolve_authenticated_user_person_number |
| Analytic Type configuration | HRR_TMPL_ANALYTIC_TYPES.csv with parent template Name, AnalyticTypeCode, AnalyticViewName, ViewInstanceName, and GroupingKey | Block package validation | Include the analytic type rows that own configured box charts. | Analytic Types are imported | |
| Analytic Type children | HRR_TMPL_ANLYT_BOX_LBLS.csv and HRR_TMPL_ANLYT_BOX_RATINGS.csv with parent template and analytic-type alternate keys | Block package validation | Include child rows for every configured analytic type. | Box labels or box ratings are configured | |
| Metric configuration | ORA_HRR_TMPL_DASHB_METRIC_CONFIG.csv with parent template Name, Name, MetricCode, ViewInstanceName, and GroupingKey | Block package validation | Include supported dashboard metric rows. | Metrics are configured | |
| Metric intake | Template name and one through seven combined predefined or custom metric selections; a rating-model identity for each selected metric when its RatingModelCode is not already supplied | Block metric-row materialization | Select a supported predefined label or a case-sensitive custom profile-section Name, and provide each required rating-model identity for target resolution. | Metric rows are being created or completed from user intent | resolve_custom_rating_section |
| Display preferences | ORA_HRR_TMPL_DISPLAY_OPTN_PREFS.csv with parent template Name, DisplayOptnType, DisplayOptnValue, ViewInstanceName, and GroupingKey | Block package validation | Include supported display-preference rows. | Display preferences are configured | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Package contains all six CSV Template Report business objects | Reject an incomplete import package. | Always | |
| Parent alternate keys are present | Reject parent rows without the required Name, ViewInstanceName, or GroupingKey values. | Always | |
| New template name is present | Reject a create request without a nonempty template name. | A new template is being created | |
| Supported template type | Accept only ORA_HRR_TALENT_REVIEW_MEETING for TemplateType; omission uses the documented default. Reject Performance Calibration or any other explicit type before target lookups or materialization. A name alone does not establish template type. | A new template is being created | |
| Owner person number is usable | Reject a supplied PersonNumber that is blank after normalization. If PersonNumber is omitted, require the authenticated Fusion user to resolve exactly one linked PersonNumber. Leave OwnerId blank for a new FSM row. | A new template is being created | resolve_authenticated_user_person_number |
| Maximum records is a positive whole number | Reject a supplied MaxMarkersAllowed value that is not a positive whole number. | A new template supplies Maximum Records Allowed | |
| Submission threshold is optional | Accept an omitted or explicit null PopulationSizeForEss value; do not require or invent a submission threshold. | A new template is being created | |
| Analytic Type alternate keys are present | Reject analytic rows without the required parent Name, AnalyticTypeCode, AnalyticViewName, ViewInstanceName, or GroupingKey values. | Analytic Types are imported | |
| Required view types per template | Require at least one XY view and at least one Single Rating (TALENT_SCORE) view. Reject omitted or empty analytic_types and a template missing either type. | Template setup is validated or materialized | |
| Submit Box Assignment per view type | Require exactly one XY and exactly one TALENT_SCORE view with SubmitBoxAsgnmntFlag=Y (submit_box_assignment_flag in normalized input). Additional views may use N; omitted flags normalize to N only after an explicit Y is selected for that type. Reject zero or multiple Y flags per type. | Template setup is validated or materialized | |
| Box child alternate keys are present | Reject label or rating rows without parent template, analytic type, analytic view, or BoxSequence keys. | Box labels or box ratings are imported | |
| Matrix-management values are explicit | Require IncludeMatrixMgmt and FilterReviewersNParticipants values when matrix-manager support is configured. | Matrix-manager support is configured | |
| Package retains its metadata member | Reject a package without ASM_SETUP_CSV_METADATA.xml. | Always | |
| Rating-model references are complete | Reject a metric, box-rating, or box-chart axis row that omits a required RatingModelCode, MetricCode, HorizontalAxisCode, or VerticalAxisCode relationship. | A rating model, box rating, or box-chart axis is configured | |
| Metric-configuration identity normalizes to RatingModelCode | For non-ZIP intake, accept an explicitly labelled RatingModelCode, RatingModelId, or RatingName, or one untyped rating-model reference. Resolve it exactly before materializing the FSM row. A validated FSM package continues to carry RatingModelCode. | A metric-configuration row identifies a rating model | resolve_rating_model_code |
| Predefined metric label normalizes exactly | Accept these canonical labels: Performance, Potential, Impact of Loss, Risk of Loss, Overall Competencies Rating, Overall Goals Rating, and Talent Score. Also accept an unambiguous canonical label followed by the descriptive word Rating or Metric, then store the canonical label. | A user supplies a predefined metric in plain language | |
| Metric selection limit | Reject more than seven selected metrics, duplicate predefined labels, duplicate custom Names, or duplicate custom SectionIds. | Metric rows are being created or completed | |
| Custom metric Name resolves exactly | A non-predefined metric must match exactly one case-sensitive Name in profileTypeSectionsLOV. | Custom metric rows are being created or completed | resolve_custom_rating_section |
| Custom metric mapping | Assign custom metrics in request order to slots 3 through 10: MetricCode=SECTION_RATINGS_CUSTOM_{N}; DashboardColumnName=EXTN_METRIC_VALUE{N}; ContextName and VarContextName=CUSTOM_TALENT_RATING; SectionContext=CUSTOM_TALENT_RATING_{SectionId}; GroupingKey={TemplateName},SECTION_RATINGS_CUSTOM_{N},{Name}. | Custom metric rows are being created or completed | resolve_custom_rating_section |
| Metric axis availability | Accept only Y or N for UseAsAxisFlag. Default an omitted value to Y. | Metric rows are being created or completed | |
| Predefined field mapping agreement | When Label, MetricCode, DashboardColumnName, ContextName, VarContextName, or GroupingKey is supplied for a predefined metric, reject a value that conflicts with its documented mapping. Populate only missing mapped values. | A predefined metric row is being created or completed | |
| Metric display availability | Accept only Y or N for UseAsDisplayOptn; omission uses the documented default. | Metric rows are being created or completed | |
| Metric display preference | Accept optional Colors or Shapes, with case-sensitive lookup resolution. Omission remains blank and does not prompt the user. | A metric supplies DisplayOptnPref | resolve_display_option_preference |
| Display level references | Accept NumericRating, RatingDescription, RatingLevelCode, RatingLevelId, or RatingShortDescr. Validate every supplied level against that metric's live model; do not request assignments for other levels. | A user supplies display-level assignments | resolve_metric_rating_levels |
| Display colors | Accept only a hash followed by exactly six hexadecimal digits (#RRGGBB); hex digits may be uppercase or lowercase. Reject color names, missing hash, shorthand, alpha values, and non-hexadecimal characters. | A display-level assignment supplies a color | |
| Display shapes | Resolve each supplied case-sensitive shape meaning through the target shape lookup. | A display-level assignment supplies a shape | resolve_display_shape |
| Display preference row mapping | Set DisplayOptnValue to resolved RatingLevelId; DisplayOptnType and MetricCode to the selected metric's MetricCode; DisplayValueColor to the valid supplied color and DisplayValueShape to the resolved shape code. Set both template Name fields, ViewInstanceName=TemplateDisplayOptionPreferences, and GroupingKey={TemplateName},{MetricCode},{RatingLevelId}. Leave DashboardTmplId, DisplayOptnPrefId, RatingLevelCode, and Mobilitydisplayoptnvalue blank. Apply documented null-field defaults. | A display-preference row is generated | |

## Create-time option validation

For each XY `box_labels[]` or Single Rating `box_ratings[]` entry, accept optional
`boxcell_background_color` only as `#RRGGBB` (uppercase or lowercase hex digits).
Reject color names, missing hash, shorthand, alpha values and non-hex digits.
Write the value to that row's `BoxcellBackgroundColor`; omission or blank input
leaves the CSV field blank. Require that column in the corresponding schema.
Validate independently of metric display eligibility and display preferences.

Use `../references/data-option-fields.json` through `../references/data-options.md`
for all Data option labels, groups and CSV columns. Accept all-data, per-group
and qualified individual Y/N commands; normalize broad choices before explicit
exceptions. Reject unknown/ambiguous fields and conflicting same-scope intent.
Validate Competency/Proficiency after expansion. Require a user-specified
assessment when UsePotAssessFlag resolves to Y, including all-data/all-actions
enable. A disabled action must not carry a questionnaire reference. Final
materialization requires exact current lookup evidence and QuestionnaireCode.
`all_display_options` sets UseAsDisplayOptn on every configured metric, with
explicit metric exceptions. Data and Display scopes remain independent. This
extension supports create only; existing-template update requests are blocked.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR_TEMPLATE.VALIDATE_INPUT | step | 1 | validate_input | valid->TR_TEMPLATE.VERIFY_PACKAGE_DEPENDENCIES;invalid->TR_TEMPLATE.BLOCKED | none | stop | Reject unsupported template types, including Performance Calibration, before target lookups. Require both XY and Single Rating views per template and exactly one submitting view of each type. Validate create-time Data option groups, dependencies and required assessment input, the FSM package or intake, display fields, accepted level references, and hexadecimal color syntax. Collect model references without comparing them to authoring examples. |
