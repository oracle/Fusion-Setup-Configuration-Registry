---
skill_id: "hcm.talent-review-setup.talent-review-talent-review-template.configure-talent-review-dashboard-options"
name: "Configure Talent Review Dashboard Options Setup Task Guidance"
description: "Prepare create-only Talent Review template FSM packages with metrics, charts, Data options and Display options, including individual/group toggles and potential assessment validation."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Talent Review Template"
functional_area_code: "ORA_TALENT_REVIEW_TALENT_REVIEW_TEMPLATE"
task_code: "HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS"
task_name: "Configure Talent Review Dashboard Options"
parent_skill_id: "hcm.talent-review-setup.talent-review-talent-review-template"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM talent review setup pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_environment_context"
  - "approved_business_specification"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-talent-review-template/configure-talent-review-dashboard-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-talent-review-template/configure-talent-review-dashboard-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Reads current target reference data through declared Core REST lookups when selected by the active workflow."
  - "Writes validated local create-only FSM packages; Core Data Loader owns any approved import."
required_privileges:
  - "Read access to the selected target's rating models, metric references and Talent Review Questionnaire LOV when required."
---

# Configure Talent Review Dashboard Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Talent Review Dashboard Options` under `Talent Review Talent Review Template`.

Currently support **Talent Review templates only**. If the user's intent is to
create a Performance Calibration template, respond: "This skill does not yet
support creating Performance Calibration templates." Stop before target lookups
or package creation; do not substitute a Talent Review template. Determine this
from the requested template type, not words appearing only in its chosen name.
For every supported creation, populate `HRR_DASHBOARD_TMPLS.csv.TemplateType`
with `ORA_HRR_TALENT_REVIEW_MEETING`. The builder's optional
`template.template_type` accepts only this code and defaults to it when omitted.

## Setup Task Skill Contract

- task_code: `HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS`
- task_name: `Configure Talent Review Dashboard Options`
- parent_skill_id: `hcm.talent-review-setup.talent-review-talent-review-template`
- pillar: `HCM`
- offering: `Talent Review Setup`
- functional_area: `Talent Review Talent Review Template`
- functional_area_code: `ORA_TALENT_REVIEW_TALENT_REVIEW_TEMPLATE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure Talent Review Dashboard Options` under `Talent Review Talent Review Template`.

## Setup Task Metadata

- Task name: `Configure Talent Review Dashboard Options`
- Task code: `HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

## Deterministic Create-Package Preparation

### Default template owner

When the owner is omitted or the user says "logged-in user", automatically run
`resolve_authenticated_user_person_number` before asking for an owner. Follow
the [owner resolution procedure](ora-resource/ora_reference_lookups.md#logged-in-owner-resolution),
including the authenticated `sub` fallback when named username claims are absent.
The lack of a dedicated username field on the authentication helper is not a
failed owner lookup. Ask for an explicit PersonNumber only after the declared
resolution cannot establish one uniquely; report auth or transport failures as
such. Populate `template.person_number` before invoking the offline builder and
leave `OwnerId` blank. The builder does not authenticate or resolve the owner.

For a new Talent Review Dashboard Template requested in plain English, first
normalize the request into the builder's JSON input, resolve PersonNumber and every
RatingModelCode through the task's declared lookup workflow, then run the
task-local offline builder:

```text
python scripts/build_talent_review_dashboard_options_fsm_zip.py \
  --request <normalized-request.json> \
  --schema-zip <same-target-comparable-export.zip> \
  --output <candidate-fsm.zip> \
  --dry-run
```

The schema ZIP supplies current CSV headers and the FSM metadata member only.
Require all six task CSV members, including display preferences; members with
no requested rows remain header-only. Dry-run validates the same task metadata
and complete archive contract as preparation. Choose a new candidate output
path: existing files are never overwritten, and a complete ZIP is published
only after validation and construction succeed. Remove `--dry-run` to prepare
the validated package.
The builder never copies its data rows, calls Fusion, reads credentials, or
imports data. It supports create-only packages with one through seven combined
predefined and custom metrics. Before materializing a custom metric, resolve its
case-sensitive profile-section Name through `resolve_custom_rating_section` and
place the resulting SectionId in the normalized request. Required `analytic_types`
must define at least one XY view and at least one Single Rating (`TALENT_SCORE`)
view per template, using the normalized template metric codes. An `XY`
view requires distinct `horizontal_axis_metric_code` and
`vertical_axis_metric_code`; both must be configured on the same template and
have `UseAsAxisFlag=Y`. A `TALENT_SCORE` view requires its configured
`metric_code`, `view_column_count` (1 through 7), and `view_row_count` (1
through 5); its axis fields remain blank. XY views leave `metric_code` and
grid dimensions blank. Every view requires a unique `analytic_view_name`; the
same unordered XY metric pair and the same TALENT_SCORE metric cannot appear
twice. Exactly one analytic type is the default. If no default is supplied,
the first requested view is defaulted; conflicting explicit defaults block.
For each template, exactly one XY view and exactly one Single Rating
(`TALENT_SCORE`) view must explicitly have `submit_box_assignment_flag=Y`
(`SubmitBoxAsgnmntFlag` in the CSV). Additional views of either type are
allowed with `N`; omitted flags on additional views normalize to `N`.
Block validation if either view type is missing or if either type has zero
or multiple `Y` flags. Ask the user to supply the missing view configuration
or choose exactly one submitting view of each type; do not invent views or
automatically enable submission. For every XY view, retain the axis
models' resolved `RatingModelId` values and retrieve their `ratingCategories`
through the filtered expanded `talentRatingModels` lookup declared in
`ora_reference_lookups.md`; sort the returned child values in ascending
`UpperBoundary` order. Require one user-supplied BoxLabel for
every unique pair of exact X- and Y-axis `CategoryName` values. Resolve
those names against the live categories, reject duplicate or missing
cells, and derive `BoxSequence` from the low-Y/low-X cell upward and rightward:
`(yIndex * xCategoryCount) + xIndex + 1`. Run it without `--dry-run` only after the request and
lookups are valid, then use `core.data-loader` for immutable preview,
approval, and import of the generated ZIP.

For every `TALENT_SCORE` view, use its metric's resolved `RatingModelId` to
retrieve live `ratingLevelsLOV` data. The configured grid size must not exceed
the available level count. Require one unique, exact `RatingDescription` per
UI cell, where UI row 1 is the top row and UI column 1 is the leftmost column.
Convert each user coordinate to the import sequence with
`((ViewRowCount - UI_Row) * ViewColumnCount) + UI_Column`; reject an out-of-
range or duplicate cell, unknown level, duplicate selected level, or incomplete
grid. For rating identity, materialize only `RatingLevelCode` and the selected
metric's `RatingModelCode` in the Box Ratings CSV; do not populate generated ID fields.

Each `box_labels[]` (XY) or `box_ratings[]` (Single Rating) entry may optionally
supply `boxcell_background_color`. Accept only `#RRGGBB`, with uppercase or
lowercase hexadecimal digits, and write it to that row's
`BoxcellBackgroundColor` CSV field. Leave the field blank when omitted or blank
so Fusion can use its default background; do not infer a color from a metric's
display preferences. Box background colors are independent of metric display
options and do not require `UseAsDisplayOptn=Y`. Reject invalid colors before
package creation and require the destination column in the corresponding schema.

Before calling the offline builder, execute the read-only resolvers in
`ora-resource/ora_reference_lookups.md`. Retain both `rating_model_code` and
`rating_model_id` for every normalized metric. For XY views, inject the live
ordered axis category arrays and resolve user BoxLabel cells by exact
`CategoryName`. For TALENT_SCORE views, inject live rating levels and resolve
user box assignments by exact `RatingDescription`. Do not infer categories,
levels, IDs, or their ordering from an authoring ZIP. If the required user
cells, labels, assignments, or selection flags are absent, ask the stated
clarifying question before package materialization.

Users may identify an XY horizontal/vertical axis or a TALENT_SCORE metric by
the configured metric's label. Resolve that label against the normalized
metrics of the same template, then place only the resulting `MetricCode` in
`HorizontalAxisCode`, `VerticalAxisCode`, or `MetricCode`. Do not treat a
rating-model name, code, or ID as a metric reference. A label that is absent or
ambiguous within the template blocks materialization and must be clarified.

Use this task metadata when invoking those skills:

- Offering: `Talent Review Setup`
- Functional area / Setup Object: `Talent Review Talent Review Template`
- Setup task name: `Configure Talent Review Dashboard Options`
- Setup task code: `HRR_CONFIGURE_TALENT_REVIEW_DASHBOARD_OPTIONS`

## Display Options

For individual or group Data option commands and all-metric display toggles,
read [Create-time Data options and Display options](references/data-options.md).
Use its single [field catalog](references/data-option-fields.json) for UI names,
CSV columns and groups. Expand `data_options.all`, `data_options.groups`, and
`data_options.fields` into the template row, enforce Competency/Proficiency and
the required potential assessment, and resolve the latter through the declared
TR Questionnaire LOV lookup before final builder invocation. `all_display_options`
sets `UseAsDisplayOptn` for all configured metrics; specific metric choices
override it. These extensions support creation only. Do not use the create
builder to modify an existing template; update validations remain out of scope.

Before materialization, load the task-local [input validation](ora-resource/ora_input_validation.md),
[dependencies](ora-resource/ora_dependency_readiness.md), [lookups](ora-resource/ora_reference_lookups.md),
[defaults](ora-resource/ora_defaulting_rules.md), [design rules](ora-resource/ora_design_enforcement.md),
and [error handling](ora-resource/ora_error_handling.md). Display options apply to
the supported predefined and custom metrics; Mobility display configuration is
outside this scope.

Each metric accepts `use_as_display_optn` (`Y` or `N`; omitted uses `all_display_options` when supplied, otherwise `N`) and optional
`display_optn_pref` (`Colors` or `Shapes`). Resolve a supplied preference through
`resolve_display_option_preference`; write its live code to `DisplayOptnPref`.
If omitted, leave it blank even when display is enabled. Reject a supplied
preference or level assignment when display is disabled; never enable it implicitly.

For enabled metrics, users may assign a color, shape, or both to any subset of
their model's rating levels without configuring a box chart. Resolve the metric
label against this template's metrics to obtain its `MetricCode`. Fetch complete
live levels using `resolve_metric_rating_levels` and retain their model IDs.
Validate only the user-supplied level references; do not ask for assignments for
every level. Accept an explicitly identified `NumericRating`, `RatingDescription`,
`RatingLevelCode`, `RatingLevelId`, or `RatingShortDescr`. Text matches are
case-sensitive; numeric appearance never determines which field the user meant.
For an untyped reference, compare all five fields and require one distinct level,
then normalize to an explicit field. Ambiguous or invalid references block with
the metric, supplied reference, and reason.

Accept colors only as `#RRGGBB` (six hexadecimal digits). Resolve supplied shape
meanings case-sensitively through `resolve_display_shape`. Preference and shape
codes come from their live lookup results, not fixed mappings. A Colors/Shapes
preference does not restrict which level colors/shapes the user may supply.

The offline builder accepts this normalized input in addition to its existing fields:

| Input | Content |
|---|---|
| metrics[].use_as_display_optn | Y or N; omitted uses all_display_options when supplied, otherwise N |
| metrics[].display_optn_pref | Optional exact preference meaning Colors or Shapes |
| metrics[].rating_levels | Complete live level rows mapped to numeric_rating, rating_description, rating_level_code, rating_level_id, rating_model_id, rating_short_descr, and review_rating_descr; no source-export values |
| display_option_lookups.preferences | Live preference rows mapped from LookupCode and Meaning to lookup_code and meaning; required only for supplied metric preferences |
| display_option_lookups.shapes | Live shape rows mapped from LookupCode and Meaning to lookup_code and meaning; required only for supplied shapes |
| display_preferences[] | metric_code; one or more explicit level selector fields numeric_rating, rating_description, rating_level_code, rating_level_id, or rating_short_descr; optional color and shape (exact meaning) |

Reuse complete level reads for the same model in the current run. A Single Rating
view can reuse its metric's `rating_levels` when its own level array is omitted.
Do not pass partially paged, unauthorized, or failed lookup data to the builder.

For each selected level with a color and/or shape, generate one row in
`ORA_HRR_TMPL_DISPLAY_OPTN_PREFS.csv`: `DisplayOptnValue` is the resolved
`RatingLevelId`; `DisplayOptnType` and `MetricCode` are the metric's code;
`DisplayValueColor` is the supplied valid color; `DisplayValueShape` is the
resolved shape code. Populate both template Name fields,
`ViewInstanceName=TemplateDisplayOptionPreferences`, and
`GroupingKey={TemplateName},{MetricCode},{RatingLevelId}`. Set
`Roldisplayoptnvalue` and `Ioldisplayoptnvalue` to literal `#null`; leave generated
IDs, `RatingLevelCode`, and `Mobilitydisplayoptnvalue` blank. Merge compatible
separate color/shape assignments for one metric/level, rejecting conflicts.
Omit rows with neither color nor shape. If there are no assignments, retain the
display CSV header without data rows. Preview and import still use `core.data-loader`.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.talent-review-setup.talent-review-talent-review-template` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
