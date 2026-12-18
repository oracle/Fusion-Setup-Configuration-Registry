# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Parent template SubCategory is omitted | Apply the documented Touchpoints default and resolve its unique LOV code; do not request a SubCategory from the user. |
| Parent template SubCategory is supplied blank or a value other than Touchpoints or its uniquely resolved LookupCode | Report the value as not valid and stop before source preparation, preview, upload, or initiation; require Touchpoints or its uniquely resolved LookupCode. |
| Parent template Name is missing | Stop and request Name. Apply documented defaults for omitted Category, Archive Period, Purge Period, Code, and Status. |
| Category does not match the resolved Survey meaning or LookupCode | Stop before source preparation; do not replace an explicitly supplied unsupported value with a default. |
| Survey category lookup, or the required Touchpoints SubCategory lookup, fails or is ambiguous | Stop before source preparation; report the failed resolver and do not infer a code. |
| Archive Period or Purge Period fails input validation | Stop before preview, report which period failed and why, and require a corrected value or refreshed target metadata before validation runs again. |
| Parent template Status does not resolve to one LOV value | Stop before source preparation; do not write Draft as a display value or infer a stored code. |
| A child task field is missing or invalid | Stop and request the missing task value, unless the omitted field is covered by `ora_defaulting_rules.md`. |
| A child task lacks parent checklist identity | Stop before source preparation and require the missing parent identity input. Resolve the Checklist ID under `ora_defaulting_rules.md`; do not query for a Checklist ID. |
| Parent and child records are not prepared together | Stop before preview or submission; prepare one source archive containing both the parent template and its child tasks. Do not wait for parent completion. |
| A child task type is not the resolved Survey meaning or LookupCode, or a default or status value is unsupported by the current source contract | Stop before preview and resolve the current accepted source value; do not infer a code. |
| A child task Questionnaire Type is missing or does not resolve to one HRE subscriber LOV value | Stop before source preparation and require a Questionnaire Type that resolves exactly once; do not infer a value. |
| A Checklist schedule has a missing required field, a Start Date or End Date that does not use `YYYY/MM/DD`, a blank or non-numeric Repeat Frequency, Analysis Period, or Threshold Score, an invalid ScheduleOwner, GeneratePeriodFlag, or ExpirePreviousPeriodFlag, an unsupported or unresolved Repeat Type, a blank or unresolved Repeats On Day when Repeat Type is `week`, a blank or unresolved Repeat in Month when Repeat Type is `year`, an invalid Monthly Option, an invalid Day of the Month, or unresolved Week of the Month or Day of the Week when monthly option 2 is selected, an unresolved LOV value, or an unmet End Recurrence condition | Stop before source preparation, validation, preview, upload, or initiation. Require Start Date and, when End Recurrence is Specific Date, End Date in `YYYY/MM/DD` format. Allow Repeat Type only as `day`, `week`, `calendar month`, `year`, or `specific`; when it is `week`, default omitted Repeats On Day to `sunday` and resolve it through `ORA_CHK_DAY_OF_WEEK`; when it is `calendar month` or `year`, default an omitted Monthly Option to option 1, Day of the Month to `1`, and, for option 2, Week of the Month to `first` through `ORA_CHK_WEEK_OF_MONTH` and Day of the Week to `sunday` through `ORA_CHK_DAY_OF_WEEK`; when it is `year`, default omitted Repeat in Month to `January` and resolve it through `ORA_CHK_MONTH_OF_YEAR`. Default omitted GeneratePeriodFlag to `Y` and ExpirePreviousPeriodFlag to `N`, and validate both against current metadata. Apply the documented defaults only when their fields are omitted; require correction for supplied blank or invalid values. |
| Source validation fails | Stop before preview, upload, or initiation and report the validation findings. |
| The source or archive changes after validation | Stop and require fresh validation and approval. |
| Approval is missing or does not match the final archive | Stop before upload or initiation. |
| The user requests a direct import route | Stop and route through core.data-loader. |
| A Fusion upload or initiation result is uncertain | Stop and do not automatically retry the write. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation gap | The source does not meet the current Checklist contract | Correct the source and revalidate. |
| LOV resolution gap | A required LOV value does not map to exactly one valid returned LOV value | Supply a value that resolves uniquely. |
| Approval blocker | The approved archive is absent, stale, or does not match the final source | Create a fresh validation and approval lifecycle. |
| Execution-route blocker | The requested operation bypasses core.data-loader | Use the declared Data Loader route. |
| Process failure | Upload or initiation is rejected or its outcome is uncertain | Preserve the safe diagnostic and do not replay the write automatically. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation blocker | The failed validation stage and a safe corrective action; never credentials or tokens. |
| LOV blocker | The supplied LOV value, resolver name, match result, and safe corrective action; never credentials or tokens. |
| Approval blocker | The affected source artifact and the required fresh approval action. |
| Process failure | Environment, operation, returned request identifier when available, last status, and safe next action. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| The current source contract is unavailable | Do not infer checklist fields, defaults, dependencies, or payloads. |
| A mutation is requested without current approval | Do not upload, initiate, retry, or create a substitute request. |
| A direct REST or browser route is requested | Do not bypass core.data-loader. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHKT.HANDLE_ISSUE | step | 50 | error_handler | handled->CHKT.RETURN_ISSUES | none | stop | Any validation, dependency, route, approval, or process issue |
| CHKT.RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A blocking issue was classified and disclosed |
| CHKT.DONE_VALIDATED | terminal | 70 | terminal | none | CHKT.ENFORCE_ROUTE | stop | Combined Checklist source is validated and ready for one Data Loader call |

## Invalid User Input Responses

When user input violates a Pulse Survey Configuration rule, say that the input
is not valid and identify the rule and required correction. Stop the affected
workflow before source preparation, preview, upload, or initiation, as required
by the failed rule. Continue only after corrected input passes validation.

Do not offer, request, or accept a user waiver of these input rules. Do not
suggest an override, record a failed input rule as `overridden`, or treat upload
approval as permission to bypass validation. This task-specific policy applies
even when a shared or core workflow describes general waiver mechanisms.

For example: "The questionnaire 'pulse survey' is not valid because it does not
resolve to one available questionnaire. Select an available questionnaire."
