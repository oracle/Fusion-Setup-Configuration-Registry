# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Parent template fields | Name; SubCategory, Category, Archive Period, Purge Period, Code, and Status are defaultable under `ora_defaulting_rules.md` | Stop | Supply Name. Apply documented defaults to omitted fields, including Touchpoints for SubCategory. A supplied SubCategory must be Touchpoints or its uniquely resolved LookupCode; reject blank or other values. | Every parent-level Checklist Template create or update request | resolve_checklist_template_category |
| Combined parent and child task fields | Parent Checklist identity resolved under `ora_defaulting_rules.md`; Task Name; Questionnaire Type; Task Type, Required, and Status are defaultable under `ora_defaulting_rules.md` | Stop | Prepare parent and child records in one source archive. Resolve the parent Checklist ID under `ora_defaulting_rules.md`. Supply Questionnaire Type and resolve it through the HRE subscriber LOV. Default an omitted Task Type to Survey and Required to No; validate both populated values against the current source contract. Do not query for a checklist ID or wait for parent completion. | Every combined parent-and-child Checklist Template create request | resolve_checklist_template_category |
| Schedule fields | Start Date; Analysis Period; Threshold Score; the defaultable fields listed in `ora_defaulting_rules.md`; and conditionally, Repeats On Day, Monthly Option, Day of the Month or Week of the Month and Day of the Week, Repeat in Month, Number of Occurrences, or End Date | Stop | Apply only the documented defaults for omitted fields, then perform the schedule field checks below. | Every Checklist create or update request that adds a schedule | resolve_checklist_schedule_lovs |
| Loader source | A source artifact for the registered Checklist business object | Stop | Prepare the source through the task's established HCM Data Loader workflow | A create, update, import, or validation request supplies checklist data | |
| Current field contract | Fields and values accepted by the current Checklist template and metadata | Stop | Validate the source with core.data-loader; do not infer fields from a prior archive or similarly named object | A source artifact contains checklist data | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| No loader source is available | Blocked | Prepare a source artifact before validation or preview | |
| Parent template Name is missing, or a supplied Category, Archive Period, or Purge Period is blank or invalid | Blocked | Supply Name; reject supplied blank or invalid values and apply defaults only to omitted fields | resolve_checklist_template_category |
| Parent template Category, Archive Period, or Purge Period is omitted | Continue | Apply documented defaults, resolve Survey, and validate both periods against the current source contract | resolve_checklist_template_category |
| Parent template SubCategory is omitted | Continue | Apply the documented Touchpoints default and resolve its unique LOV code before source preparation. | resolve_checklist_template_subcategory |
| Parent template SubCategory is supplied blank or a value other than Touchpoints or its uniquely resolved LookupCode | Blocked | Report the value as not valid; require Touchpoints or its uniquely resolved LookupCode. Do not replace supplied invalid input with a default. | resolve_checklist_template_subcategory |
| Parent template Code is omitted | Continue | Derive Code according to `ora_defaulting_rules.md` and validate it against the current source contract | |
| Parent template Status is omitted | Continue | Resolve the Draft default to one returned LOV code and meaning pair according to `ora_defaulting_rules.md` | resolve_checklist_template_status |
| A child task lacks a parent Checklist ID or the inputs required to generate it | Blocked | Supply the missing parent identity input and resolve the Checklist ID under `ora_defaulting_rules.md`. | resolve_checklist_template_category |
| A child task omits a required value other than a field covered by `ora_defaulting_rules.md` | Blocked | Supply Task Name | |
| A child task omits Questionnaire Type | Blocked | Supply a Questionnaire Type that resolves exactly once through the HRE subscriber LOV | resolve_checklist_task_questionnaire_type |
| A child task omits a field covered by `ora_defaulting_rules.md` | Continue | Apply the documented default and validate its current source value before preparing the source | |
| Survey Category, or the required Touchpoints SubCategory, does not resolve to exactly one allowed LOV value | Blocked | Stop and correct the target LOV or supplied value; do not substitute another category or subcategory | resolve_checklist_template_subcategory |
| Category is not the Survey meaning or its returned LookupCode, or SubCategory is not Touchpoints or its returned LookupCode | Blocked | Reject the value before source preparation, preview, upload, or initiation | resolve_checklist_template_subcategory |
| A child task Type is not Survey or its returned LookupCode, or Status does not resolve to one valid LOV value | Blocked | Reject the task type or supply a value that resolves uniquely through the registered child-task LOV | resolve_checklist_task_type |
| A supplied Questionnaire Type does not resolve to one HRE subscriber LOV value | Blocked | Supply a Questionnaire Type that resolves exactly once | resolve_checklist_task_questionnaire_type |
| A Checklist schedule fails a required-field, conditional-field, data-format, metadata, or LOV check | Blocked | Correct the reported field or relationship; apply a documented default only when the field was omitted; then rerun schedule LOV resolution and validation. | resolve_checklist_schedule_lovs |
| The source has not passed the current Data Loader schema validation | Blocked | Correct the source and revalidate through core.data-loader | |
| The source passes current Data Loader schema validation and Survey and the required Touchpoints SubCategory are resolved | Continue | Evaluate import-route and approval readiness | resolve_checklist_template_subcategory |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact field identity | Accept only fields returned by the current Checklist template and metadata | Every supplied checklist value | |
| Field shape | Validate supplied values against the current data type, length, mandatory, key, reference, and lookup contract | Every supplied checklist value | |
| Parent template fields | Require Name. Default omitted Category to the Survey meaning and resolve its LookupCode, Archive Period to 1, Purge Period to 1, and SubCategory to Touchpoints. Resolve the SubCategory to its unique LOV code. Reject a supplied blank or value other than Touchpoints or that code. Validate all populated values against current metadata. Derive omitted Code and Status under `ora_defaulting_rules.md`; map the resolved Status LookupCode to `Checklist.ActiveInactiveFlag` in HDL. | Every parent-level Checklist Template create or update request | resolve_checklist_template_subcategory |
| Child task cardinality | Allow exactly one Checklist Task for each Checklist. Reject a source that adds more than one task to the same Checklist. | Every parent-and-child Checklist source | |
| Child task fields | Require a parent Checklist ID resolved under `ora_defaulting_rules.md`, plus Name, resolved Survey Type and TypeMeaning, Questionnaire Type, and resolved Status and StatusMeaning; map the Status LookupCode to `ChecklistTask.ActiveInactiveFlag` in HDL. | Every child checklist task create or update request | resolve_checklist_task_type |
| Child task Required | Require a populated Required value in the prepared source. Default an omitted value to `No`; validate a supplied value against the current Checklist business-object metadata. | Every child checklist task create or update request | |
| Child defaults | Apply and validate defaults only as defined in `ora_defaulting_rules.md` | Every child checklist task create or update request | |
| Child task Questionnaire Type | Require a nonblank Questionnaire Type and use the exactly matched HRE subscriber LOV value. | Every child checklist task create or update request | resolve_checklist_task_questionnaire_type |
| Checklist schedule | Apply defaults only as defined in `ora_defaulting_rules.md`. Require Start Date in `YYYY/MM/DD` and not earlier than the current date; when End Recurrence is Specific Date, require End Date in `YYYY/MM/DD` and later than the current date. Require numerical Analysis Period and Repeat Frequency, Threshold Score greater than or equal to `0`, and validate ScheduleOwner, GeneratePeriodFlag, and ExpirePreviousPeriodFlag against current metadata. Resolve Repeat Type, Number of Runs per Period, and End Recurrence through their registered LOVs. For `week`, resolve Repeats On Day. For `calendar month` or `year`, enforce monthly option 1 with a Day of the Month whole number from 1 through 31, or option 2 with resolved Week of the Month and Day of the Week; for `year`, also resolve Repeat in Month. For an End Recurrence of Number of Occurrences, require a numerical Number of Occurrences greater than or equal to `1`. | Every Checklist create or update request that adds a schedule | resolve_checklist_schedule_lovs |
| Survey category and required Touchpoints SubCategory LOV mapping | Resolve the unique Survey category LOV row. Resolve the supplied or defaulted Touchpoints SubCategory to its unique child LOV row and use the returned code; reject blank or every other supplied value. | Every parent-level Checklist Template create or update request | resolve_checklist_template_subcategory |
| Parent template linkage | Resolve the parent Checklist ID under `ora_defaulting_rules.md`; do not query for a Checklist ID. | Every child checklist task create or update request | resolve_checklist_template_category |
| Source immutability | Revalidate when the source, mapping, schema, or prepared archive changes | Before upload or initiation | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHKT.VALIDATE_INPUT | step | 20 | validate_input | valid->CHKT.CHECK_DEPENDENCIES;invalid->CHKT.HANDLE_ISSUE | CHKT.RESOLVE_SCHEDULE_LOVS | stop | Before preview, upload, or initiation |
