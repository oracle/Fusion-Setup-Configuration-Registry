# Dependency Readiness

Sources: a validated comparable Talent Review Dashboard Options FSM export and CSV Template Report; canonical Profile Rating Models source-backed read contract.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Talent Review Dashboard Template | Import the parent HRR_DASHBOARD_TMPLS.csv row using its required alternate keys. |
| 2 | Talent Review Dashboard Template Analytic Type | Import HRR_TMPL_ANALYTIC_TYPES.csv rows that reference the parent template. |
| 3 | Talent Review Analytic Box Label | Import HRR_TMPL_ANLYT_BOX_LBLS.csv rows after their owning analytic type. |
| 4 | Talent Review Analytic Box Rating | Import HRR_TMPL_ANLYT_BOX_RATINGS.csv rows after their owning analytic type. |
| 5 | Metric configuration | Import ORA_HRR_TMPL_DASHB_METRIC_CONFIG.csv rows that reference the parent template. |
| 6 | Display preference | Import ORA_HRR_TMPL_DISPLAY_OPTN_PREFS.csv rows that reference the parent template. |
| 7 | Target Profile Rating Models capability | Validate selected rating-model capabilities against the authenticated target environment at execution time before importing Dashboard Options. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DASHBOARD_TEMPLATE | Talent Review Dashboard Template parent row | Yes | Always | Verify | Validated FSM package and CSV Template Report | | The parent Name is the alternate key used by dependent objects. | Preserve the required parent alternate-key values from a validated comparable export. | |
| ANALYTIC_TYPE | Talent Review Dashboard Template Analytic Type | Conditional | Box-chart configuration is present | Verify | Validated FSM package and CSV Template Report | | Box labels and box ratings identify their owning analytic type through parent and analytic-type alternate keys. | Import analytic types before their label and rating children. | |
| ANALYTIC_BOX_LABEL | Talent Review Analytic Box Label | Conditional | Box labels are configured | Verify | Validated FSM package and CSV Template Report | | Label rows are child objects of an Analytic Type. | Preserve parent template, analytic type, analytic view, and BoxSequence keys. | |
| ANALYTIC_BOX_RATING | Talent Review Analytic Box Rating | Conditional | Box ratings are configured | Verify | Validated FSM package and CSV Template Report | | Rating rows are child objects of an Analytic Type. | Preserve parent template, analytic type, analytic view, and BoxSequence keys. | |
| METRIC_CONFIGURATION | Talent Review Dashboard Template Metric Configuration | Conditional | Metrics are configured | Verify | Validated FSM package and CSV Template Report | | Metric rows reference the parent template and define dashboard metric behavior. | Preserve supported export columns and relationships. | |
| DISPLAY_PREFERENCE | Talent Review Template Display Option Preference | Conditional | Display preferences are configured | Verify | Validated FSM package and CSV Template Report | | Preference rows reference the parent template. | Preserve supported export columns and relationships. | |
| RATING_MODEL_IDENTITY | Target Profile Rating Model identity | Conditional | A metric-configuration intake row identifies a rating model by code, ID, name, or an untyped reference | Lookup | Authenticated target Fusion environment at execution time | resolve_rating_model_code | FSM metric-configuration rows require canonical RatingModelCode, regardless of how the user identifies the model. | Resolve each row exactly. If it cannot resolve, state the row and reason; do not infer the identity from numeric shape or a rating level. | Canonical RatingModelCode and matched target identity |
| CUSTOM_RATING_SECTION | Custom Talent Rating profile section | Conditional | A selected metric is not predefined | Lookup | Authenticated target Fusion environment at execution time | resolve_custom_rating_section | A custom metric requires exactly one target profile section with a case-sensitive matching Name and nonblank SectionId. | Do not infer a section from an authoring export, case-insensitive match, or partial text. | Canonical custom Name and SectionId |
| PROFILE_RATING_MODEL | Profile Rating Models (HRT_MANAGE_PROFILE_RATING_MODELS) | Conditional | A Dashboard Options metric, box rating, or box-chart axis references a rating model | Verify | Authenticated target Fusion environment at execution time | verify_target_rating_model_capabilities | Dashboard Options canonical RatingModelCode values must resolve to current target rating-model records. | Match each selected canonical RatingModelCode to one target rating model; do not allowlist model codes. | Target model identity and read coverage |
| RATING_LEVEL_CAPABILITY | Rating Levels for the selected model | Conditional | A Single Rating view or Box Rating mapping is configured | Verify | Authenticated target Fusion environment at execution time | verify_target_rating_model_capabilities | Single Rating boxes select rating levels, and every Dashboard Options model must have rating levels. | Require target rating-level coverage for every selected model and confirm each Box Rating RatingLevelCode belongs to its selected model. | Target level capability evidence |
| RATING_CATEGORY_CAPABILITY | Rating Categories for selected axis models | Conditional | An XY view is configured | Verify | Authenticated target Fusion environment at execution time | verify_target_rating_model_capabilities | XY box-chart dimensions are determined by rating categories in the selected rating models. | Resolve HorizontalAxisCode and VerticalAxisCode through dashboard metric configuration, then require target category coverage for both resolved models. | Target category capability evidence |
| DISPLAY_RATING_LEVELS | Rating Levels for user-supplied display assignments | Conditional | A metric has supplied display-level assignments | Lookup | Authenticated target Fusion environment at execution time | resolve_metric_rating_levels | A supplied level must belong to the metric's selected model even without a Single Rating view. | Validate supplied references only; do not request assignments for every level. | Resolved RatingLevelId and complete metric-level evidence |
| DISPLAY_OPTION_PREFERENCE | Display preference choices | Conditional | A display-enabled metric supplies a preference | Lookup | Authenticated target Fusion environment at execution time | resolve_display_option_preference | DisplayOptnPref stores a current target lookup code. | Omitted preference remains blank. | Canonical preference LookupCode |
| DISPLAY_SHAPE | Display shape choices | Conditional | A display-enabled metric level supplies a shape | Lookup | Authenticated target Fusion environment at execution time | resolve_display_shape | DisplayValueShape stores a current target shape lookup code. | Resolve only supplied shapes. | Canonical shape LookupCode |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | The package contains the required parent and all selected child-object rows with their alternate keys. | No |
| Blocked | A selected child object lacks its parent or Analytic Type alternate-key relationship. | No |
| Blocked | A metric-configuration rating reference has no exact target match, is ambiguous across target models, or cannot be read completely. | No |
| Blocked | A custom metric Name has no exact target section, matches multiple sections, or target section lookup cannot complete. | No |
| Blocked | A CSV-enabled import lacks a validated comparable export, CSV Template Report, or metadata member. | No |
| Blocked | A selected rating model, rating level, or XY-axis category capability is absent from the authenticated target environment or cannot be read completely. | No |

## Create-time Data option dependencies

Proficiency requires explicit enabled Competency. Disabling Competency also
disables Proficiency; an explicit contradictory enable blocks. Potential
assessment requires user input and current exact TR Questionnaire LOV resolution
only when its action is enabled. Validate all these dependencies after group
expansion; the lookup is a declared read-only step before package generation.
Do not require a new assessment creation task when an existing assessment resolves.
See `../references/data-options.md` for the canonical request contract.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR_TEMPLATE.VERIFY_PACKAGE_DEPENDENCIES | step | 2 | resolve_dependency | ready->TR_TEMPLATE.RESOLVE_AUTHENTICATED_USER_PERSON_NUMBER;blocked->TR_TEMPLATE.BLOCKED | TR_TEMPLATE.VALIDATE_INPUT | stop | Verify parent-child import order and alternate-key relationships from the validated FSM package or the normalized metric-configuration intake. |
