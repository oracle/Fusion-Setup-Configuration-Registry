# Design Enforcement

Sources: Oracle, Configure Talent Review Meeting Templates and linked meeting-template topics; canonical Profile Rating Models source-backed read contract; developer-provided Dashboard Options export and CSV Template Report used only as authoring examples.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Metric selection | Retain seven or fewer distinct combined predefined and custom metrics. Custom metrics must resolve to exact case-sensitive target profile sections. |
| 2 | Box charts | Require both rating axes for XY views and permit one submitting XY and one submitting Single Rating view. |
| 3 | Single Rating dimensions | Limit Single Rating views to five rows and seven columns. |
| 4 | Matrix-manager support | Preserve explicit IncludeMatrixMgmt and FilterReviewersNParticipants values when matrix-manager support is selected. |
| 5 | Child-object relationships | Retain Analytic Type parent keys for Box Label and Box Rating child rows. |
| 6 | Rating-model identity | Resolve every metric-configuration identity to a target RatingModelCode before materializing or validating the FSM package. |
| 7 | Rating-model capabilities | Verify target Rating Levels for every referenced model and target Rating Categories for every model selected on an XY axis. |
| 8 | Display options | Enforce display eligibility, resolved level membership, optional assignments, and conflict-free per-level colors/shapes. Mobility display configuration is not supported. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Metrics are configured; custom-section lookup applies only to non-predefined metrics | Blocker | resolve_custom_rating_section | More than seven metrics are selected, a predefined label is duplicated, a custom Name or SectionId is duplicated, or a custom Name cannot resolve uniquely. | Select one through seven distinct metrics and resolve each custom Name exactly. | Yes |
| A custom metric is selected | Blocker | resolve_custom_rating_section | The custom Name has zero or multiple case-sensitive target section matches. | Use a supported exact target section Name. | Yes |
| An XY box chart is configured | Blocker | | The analytic type does not contain both horizontal and vertical rating axes. | Retain the supported XY axis configuration from the validated export. | Yes |
| Template views are configured | Blocker | | The template has no XY view or no Single Rating (TALENT_SCORE) view. | Require at least one view of each type per template; obtain missing configuration from the user. | Yes |
| Submit box assignment is selected | Blocker | | Either XY or Single Rating (TALENT_SCORE) has zero or multiple views with SubmitBoxAsgnmntFlag=Y. | Require exactly one submitting view of each type per template; additional views use N. Ask the user to choose rather than enabling a view automatically. | Yes |
| A Single Rating view is configured | Blocker | | The configured dimensions exceed five rows or seven columns. | Keep the view within the documented dimensions. | Yes |
| Matrix-manager support is configured | Blocker | | IncludeMatrixMgmt or FilterReviewersNParticipants is absent. | Preserve both explicit values from the validated export. | Yes |
| Box labels or ratings are configured | Blocker | | A child row has no matching parent Analytic Type alternate keys. | Preserve the parent template and analytic-type relationship columns. | Yes |
| A box label or box rating supplies a background color | Blocker | | The color is not #RRGGBB or the corresponding schema lacks BoxcellBackgroundColor. | Validate the optional per-cell color and preserve it in BoxcellBackgroundColor; leave omitted colors blank independently of metric display options. | Yes |
| A metric-configuration row identifies a rating model | Blocker | resolve_rating_model_code | The row cannot resolve exactly to one target RatingModelCode. | Provide an explicit ID, code, or name when the untyped reference is ambiguous; otherwise correct the target configuration. | Yes |
| A rating model is referenced | Blocker | verify_target_rating_model_capabilities | The RatingModelCode does not exist in the authenticated target environment. | Use any target model that the runtime lookup resolves; do not restrict to named models. | Yes |
| A Single Rating view or Box Rating mapping is configured | Blocker | verify_target_rating_model_capabilities | The selected target model has no Rating Levels, or a Box Rating RatingLevelCode is not a child of its target model. | Use a target model with the required rating levels. | Yes |
| An XY view is configured | Blocker | verify_target_rating_model_capabilities | Either target axis model has no Rating Categories. | Use target axis models with the required rating categories. | Yes |
| A display preference or level assignment is supplied | Blocker | | UseAsDisplayOptn is N, including its default when omitted. | Ask the user to enable display options or remove the preference/assignments; never enable it implicitly. | Yes |
| Display-level assignments are supplied | Blocker | resolve_metric_rating_levels | A reference is unknown, ambiguous, or belongs to another model; or the same metric/level has conflicting colors or shapes. | Report the affected metric, level reference, and reason. Merge compatible separate color/shape entries into one row per metric/level. | Yes |
| A metric is enabled for display options | Blocker | | Mobility-specific display configuration is requested. | Explain that Mobility is outside the supported display-option scope. | Yes |
| Optional display-level assignments are materialized | Blocker | | Unrequested levels or rows with neither color nor shape are generated, or the preference is used to prohibit an otherwise supplied color or shape. | Permit all, some, or no level assignments; allow color only, shape only, both, or neither. Omit empty rows and retain the CSV header even if there are no rows. | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_custom_rating_section | A selected metric is not predefined | Canonical custom Name and unique target SectionId | ora_reference_lookups.md |
| resolve_rating_model_code | A metric-configuration intake row identifies a rating model by code, ID, name, or untyped reference | Canonical RatingModelCode, matched target identity, and row-specific resolution result | ora_reference_lookups.md |
| verify_target_rating_model_capabilities | A selected Dashboard Options model, Box Rating, Single Rating view, or XY axis needs capability verification | Target model identity, rating-level coverage, rating-category coverage, Box Rating level-to-model result, and read-coverage result | ora_reference_lookups.md |
| resolve_metric_rating_levels | Display-level assignments or Single Rating boxes are supplied | Complete levels of the resolved metric model and unambiguous selected identities | ora_reference_lookups.md |
| resolve_display_option_preference | A metric supplies a display preference | Exact target preference Meaning and LookupCode | ora_reference_lookups.md |
| resolve_display_shape | A display-level assignment supplies a shape | Exact target shape Meaning and LookupCode | ora_reference_lookups.md |

## Create-time option enforcement

Enforce the catalog scopes and specific-exception precedence described in
`../references/data-options.md`. Check final dependency values, exact
potential-assessment code resolution, and presence of all emitted columns in
the live schema. A group enable does not waive the assessment or Proficiency
requirements. All-display changes each configured rating metric's
UseAsDisplayOptn; it never selects new metrics or fabricates level styling.
Existing preference/assignment eligibility checks still apply after expansion.
Keep the offline builder create-only; do not infer an existing-template update
contract or delete preferences to make a disable request pass.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR_TEMPLATE.ENFORCE_DESIGN | decision | 12 | design_enforcement | pass->TR_TEMPLATE.EXECUTION_CONTRACT_GATE;blocked->TR_TEMPLATE.BLOCKED | TR_TEMPLATE.APPLY_DEFAULTS | stop | Enforce both required view types and exactly one submitting view per type per template, Data option group expansion and dependencies, exact assessment code, dashboard limits, parent-child relationships, resolved rating-model capabilities, display eligibility, optional display assignments, and conflict-free metric/level rows. |
