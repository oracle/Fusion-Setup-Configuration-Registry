# Error Handling

Sources: canonical Profile Rating Models source-backed read contract; developer-provided Dashboard Options export and CSV Template Report used only as authoring examples.

## Error Situations

| Situation | What Should Happen |
|---|---|
| The user requests creation of a Performance Calibration template | Respond that this skill does not yet support creating Performance Calibration templates; stop before target lookups or package creation and do not substitute a Talent Review template. |
| Required parent, Analytic Type, Box Label, Box Rating, metric, or display-preference CSV member is absent | Stop and obtain a complete comparable export package. |
| A template has no XY view or no Single Rating (TALENT_SCORE) view | Stop with input validation failure; identify the missing type and request its configuration before package creation or import. Do not invent a view. |
| Either view type has zero or multiple SubmitBoxAsgnmntFlag=Y values | Stop with input validation failure; report the template, view type, and submitting-view count. Ask the user to choose exactly one submitting view of that type; additional views use N. Do not auto-select a submitting view. |
| A child Box Label or Box Rating row lacks its parent Analytic Type relationship | Stop and correct the alternate-key values from the validated export. |
| Matrix-manager support is selected but IncludeMatrixMgmt or FilterReviewersNParticipants is absent | Stop and obtain an export that represents the selected matrix-manager configuration. |
| A new template omits PersonNumber and the authenticated Fusion user has no unambiguous linked PersonNumber | Stop package materialization and request an explicit owner PersonNumber. Do not use an OAuth client identity, a username alone, or an owner from development evidence. Leave OwnerId blank. |
| A supplied Maximum Records Allowed value is not a positive whole number | Stop package materialization and request a positive whole number, or omit the value to use 500. |
| More than seven combined metrics, a duplicate predefined metric, duplicate custom Name, or duplicate custom SectionId is selected | Stop and identify the duplicate or excess selection; require one through seven distinct metrics. |
| A custom metric Name has no exact case-sensitive target profile-section match | Stop and identify it as unsupported; do not invent a SectionId, MetricCode, or system mapping. |
| A custom metric Name has multiple exact case-sensitive target profile-section matches | Stop and identify the ambiguous Name and matching SectionIds; do not select one arbitrarily. |
| The custom profile-section LOV lookup is unauthorized, fails, or is incompletely paged | Stop and identify the affected custom metric and lookup failure; do not use an authoring export or inferred SectionId. |
| A supplied predefined metric field conflicts with its mapped value | Stop and identify the field, supplied value, expected mapping, and metric label; do not silently overwrite it. |
| A metric-configuration rating-model reference has no exact target match | Stop and identify the row, supplied reference, supplied-field status, and no-match reason. Ask for a corrected explicit RatingModelId, RatingModelCode, or RatingName. |
| A metric-configuration rating-model reference matches different target models | Stop and identify the row, ambiguous reference, and that an explicit RatingModelId, RatingModelCode, or RatingName is required. |
| The Rating Models LOV lookup is unauthorized, fails, or is incompletely paged | Stop and identify the affected row or rows and lookup failure reason; do not infer a RatingModelCode. |
| A referenced RatingModelCode is not present in the authenticated target environment | Stop and complete or correct the target Profile Rating Models configuration. |
| A Single Rating target model has no Rating Levels, or a Box Rating level is not a child of its target model | Stop and correct the selected target model or level relationship. |
| An XY target axis model has no Rating Categories | Stop and correct the selected target axis model or complete its category configuration. |
| A disabled metric supplies a display preference, color, or shape | Stop and identify the metric; ask the user to enable display options explicitly or remove the supplied display configuration. |
| A supplied display rating level is missing, ambiguous, or outside the selected metric model | Stop and show the metric, supplied field/reference, and match reason. Ask only for correction of that reference, never assignments for every level. |
| A display color is not #RRGGBB | Stop and identify the affected metric/level and required six-digit hexadecimal format. |
| A box label or box rating background color is not #RRGGBB | Stop before package creation with input validation failure; identify the entry, view and cell and require a hash followed by exactly six hexadecimal digits. |
| A Box Label or Box Rating schema lacks BoxcellBackgroundColor | Stop with input validation failure and obtain a complete comparable schema; never silently drop a requested background color. |
| A preference or shape lookup has no exact case-sensitive match, multiple matches, or incomplete/failed read coverage | Stop and identify the metric/level, supplied meaning, and lookup failure reason. Do not guess lookup codes or use development CSV data. |
| Repeated assignments conflict for one metric/level | Stop and identify the conflicting color or shape; retain no partial candidate ZIP. Compatible separate assignments may merge into one row. |
| Mobility display configuration is requested | Report it as unsupported; do not derive Mobility behavior from the authoring export. |
| A requested CSV import has no comparable export, CSV Template Report, or ASM_SETUP_CSV_METADATA.xml | Stop; do not invent CSV headers, identifiers, defaults, relationship rows, endpoints, or retries. |
| An import outcome is uncertain | Do not retry automatically. Obtain the documented import result before any further operation. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required CSV member or alternate-key input is absent. | Correct the package before import validation. |
| Dependency blocker | Parent-child relationships or selected matrix-manager values are incomplete. | Correct the supported export values and rerun validation. |
| Dependency blocker | A metric-configuration rating-model reference cannot be resolved exactly to a target RatingModelCode. | Report the row-specific resolution reason and obtain a corrected explicit identity. |
| Dependency blocker | A required rating-model, level, or XY-category capability is absent from the authenticated target environment. | Complete the prerequisite configuration and rerun the target capability lookup. |
| Contract gap | A comparable export, template report, or metadata member is unavailable. | Export a comparable configured template and obtain its CSV Template Report. |
| Process failed | The declared import route reports a failure. | Preserve the sanitized import result and correct the package before a separately authorized rerun. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| CSV source contract is incomplete | Do not infer a CSV mapping, direct REST path, payload, object identifier, or retry. |
| A child relationship is unresolved | Do not import Box Label or Box Rating rows independently of their Analytic Type parent. |

## Create-time Data option failures

- Unknown option/group, invalid flags, ambiguous UI names or conflicting
  instructions: input validation; request the exact correction.
- Proficiency enabled without Competency: dependency blocker; ask whether to
  enable Competency or disable Proficiency. Explicit Competency disable cascades
  to Proficiency disable unless contradicted by an explicit Proficiency enable.
- Potential assessment enabled without a user reference: input validation; ask
  for a name, code or ID, including after all-actions/all-data expansion.
- Missing, ambiguous, incomplete, wrong-subscriber or code-less assessment LOV
  readback: catalog/dependency blocker. Auth and transport failures retain their
  actual class. Stop before generation; no guessed ID/code, alternate endpoint
  or assessment creation fallback.
- An emitted CSV column is absent from the current schema ZIP: contract gap;
  obtain the correct current schema, never drop a requested flag silently.
- Display disable with supplied preference/level assignments: input validation;
  request a consistent design, never silently discard the user's assignments.
- Existing-template update requested: unsupported scope; explain create-only
  support and stop before generation or external mutation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR_TEMPLATE.EXECUTION_CONTRACT_GATE | decision | 13 | execution_gate | package_ready->TR_TEMPLATE.READY_FOR_IMPORT;package_invalid->TR_TEMPLATE.BLOCKED | TR_TEMPLATE.ENFORCE_DESIGN | stop | A validated FSM package, owner/model resolutions, target capability results, conditional live display preference/shape/level evidence, CSV Template Report, and metadata member are present before shared validation and core.data-loader import. |
| TR_TEMPLATE.READY_FOR_IMPORT | terminal | 14 | terminal | none | TR_TEMPLATE.EXECUTION_CONTRACT_GATE | continue | The package is ready for the task's declared export-validation and core.data-loader import workflow. |
| TR_TEMPLATE.BLOCKED | terminal | 15 | terminal | none | none | continue | A package, dependency, design, lookup, or import-contract blocker is reached. |
