# Profile Rating Models Input Validation

## Required Groups

| Task Code | Task Name | Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Operation | create_or_reuse | Block | Use one supported V1 operation; route update, delete, bulk, and downstream setup elsewhere | Every request |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Request identity | Project, request ID, source type/name/version | Block | Supply durable traceability values | Every request |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Business intent | Plain-language outcome, workforce or process context, effective date, and stated exceptions | Ask only for the missing business fact | State what the workforce or process must be able to do, who or what is rated, and when it begins; do not request Fusion objects or technical fields | Business-first intake before discovery |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Consumer resolution | One or more consumers inferred from business evidence or explicitly supplied by an expert | Continue discovery when one supported hypothesis exists; block normalization only if material ambiguity remains | Explain the competing business behaviors and ask one plain-language choice | Before proposal confirmation | discover_rating_model_patterns |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Assumption ledger | Value, source, evidence, confidence, materiality, and review status for every inferred consumer or technical field | Review required | Populate provenance and expose material assumptions in one business review | Before proposal confirmation |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Business proposal | Outcome, population or process, effective date, scale summary, exclusions, handoffs, and material assumptions | Review required | Present Prepare model and Review assumptions; do not treat proposal review as import approval | Before technical normalization |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Model header | Purpose, population, code, name, description, start date, languages supplied explicitly or confirmed from the proposal | Block technical normalization | Confirm or correct the proposal; do not demand these technical values during initial business intake | After proposal review |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Levels | Two or more unique ordered codes, labels, short and full descriptions supplied explicitly or confirmed from the proposal | Block technical normalization | Confirm or correct the proposed low-to-high scale | After proposal review |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Numeric scale | Whole-number increasing numeric value, highest-number-is-best confirmation, and Skills Center level identifier when applicable | Block | Correct the scale | Performance calculated ratings or Skills Center |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Review points and ranges | Review point and contiguous point range per level | Block | Complete the rating-model Review Points and Ranges | Performance calculation method is average, sum, or band |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Performance section handoff | Calculation method, decimal places, decimal rounding rule, mapping metric, mapping method, and Target Ratings Distribution ownership | Block handoff | Complete the downstream Performance section handoff; do not represent section-owned settings as rating-model fields | Performance uses calculated ratings |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Categories | Category assignment for every applicable level | Block | Complete Rating Categories | Talent Review uses the model on an X or Y axis |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Direct distributions | Per-level minimum/maximum and threshold | Block | Complete Compensation-owned distribution values | Compensation direct distributions |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Translations | Model and level values for every non-base language | Block | Complete Translations | More than one language |  |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Handoffs | One structured handoff per selected consumer, including the association point, owner, prerequisites, verification tests, and any documented association lock | Block | Complete Consumer Handoffs | Every request |  |

## Validation Rules

| Task Code | Task Name | Check | Blocking Condition | Business Impact | Correction |
|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Sequence and code uniqueness | Sequence is not consecutive from 1 or a level code repeats | Scale and read-back mapping are ambiguous | Renumber and assign stable unique codes |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Numeric direction | Required values are not unique whole numbers increasing toward the best level | Performance calculation or Skills Center semantics are invalid | Correct numbers and confirm highest number is best |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Skills Center identifiers | A Skills Center level identifier is missing, repeated, nonnumeric, decreasing, or outside 1 through 9 | The Skills Center proficiency scale is unsupported | Use unique increasing integer identifiers within 1 through 9 |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Calculation ranges | A range is missing, reversed, overlapping, or has an unexplained precision gap | Calculated values can map twice or not at all | Align contiguous ranges to declared precision |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Performance handoff completeness | A calculated-rating handoff omits calculation method, decimal places, decimal rounding rule, mapping metric, mapping method, or the owner of Target Ratings Distribution | The downstream Performance section cannot reproduce the intended calculation and distribution behavior | Complete the Performance-owned handoff fields without adding them to the rating-model payload |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Distribution values | A percentage is outside 0 through 100, direct minimum exceeds maximum, or Performance target percentages do not total 100 | Downstream distribution behavior is invalid | Correct the applicable owner-specific values |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Skills-only scope | Review points, ranges, categories, or distributions are supplied without another consumer | Unneeded components expand downstream impact | Remove the values or select the requiring consumer |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Customer mapping | A source sheet or column is missing, ambiguous, or only similar | Requirements can be assigned to the wrong field | Require explicit mapping review; never auto-map uncertainty |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Initial technical completeness | Code, name, descriptions, languages, numeric values, or optional components are absent before discovery but a supported proposal can be produced | Users are forced to understand Fusion configuration before stating the outcome | Continue to a review-only proposal and record provenance; block only before technical normalization if unresolved |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | Question materiality | A follow-up requests a skill, task, consumer, loader route, field name, or other technical value that can be inferred or proposed without changing business behavior | The interaction becomes a technical questionnaire | Do not ask it; infer or propose the value and expose it under Review assumptions |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | PRM.INTENT | decision | 2 | validate_input | sufficient->PRM.DISCOVER;needs_business_input->PRM.ERROR;unsupported->PRM.ERROR | none | stop | Validate one business outcome, workforce or process context, effective date, and one-model V1 scope before read-only discovery; do not require technical completeness |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | PRM.INPUT | decision | 6 | validate_input | valid->PRM.EXISTING;invalid->PRM.ERROR | PRM.PROPOSAL | stop | Validate the confirmed normalized technical request and all resolved-consumer rules after proposal review |

## Supplied Native Sources

The [shared native-source route](../../profile-management-data-load-migration-and-maintenance/references/native-server-source-route.md) governs user-supplied loader-ready sources. Generated proposals/packages keep the existing task-specific checks; do not relabel a generated candidate to bypass them. Evaluate only Core-captured records and native members. Mark inactive generator branches not_applicable with source-mode evidence. Native imports use current server support rather than this builder's finite coverage.

## Native Source Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | HRT_MANAGE_PROFILE_RATING_MODELS.SOURCE_MODE | decision | 1 | evaluate_result | generated_configuration->PRM.INTENT;native_source->HRT_MANAGE_PROFILE_RATING_MODELS.NATIVE.VALIDATE | none | stop | Classify from trusted request and confirmed native FSM task ZIP format only; requirements/guided workbooks and pillar-generated packages follow generated_configuration |
| HRT_MANAGE_PROFILE_RATING_MODELS | Profile Rating Models | HRT_MANAGE_PROFILE_RATING_MODELS.NATIVE.VALIDATE | step | 23 | validate_input | valid->HRT_MANAGE_PROFILE_RATING_MODELS.NATIVE.GATE;invalid->HRT_MANAGE_PROFILE_RATING_MODELS.NATIVE.BLOCKED | HRT_MANAGE_PROFILE_RATING_MODELS.SOURCE_MODE | stop | Supplied native FSM task ZIP only; validate current Core event with native_profile_source.py; retain all server-confirmed sections/columns and reject unauthorized DELETE or conflicting task metadata |
