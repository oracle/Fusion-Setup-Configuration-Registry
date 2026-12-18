# Manage Subledger Application Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Application identity | ApplicationName and ApplicationShortName | Block | Supply both values; ApplicationName must not exceed 25 characters, and ApplicationShortName must be 1 through 15 uppercase letters, digits, or underscores | Create accounting hub application | find_subledger_application_by_name_or_short_name |
| Process category identity | ProcessCategoryCode and ProcessCategoryName | Block | Supply both values; ProcessCategoryName must not exceed 80 characters, and ProcessCategoryCode must be 1 through 30 uppercase letters, digits, or underscores | Create process category | find_process_category_by_code_or_name |
| Event class identity | ProcessCategoryCode, EventClassCode, and EventClassName; DefaultUserJournalCategoryName is optional | Block | Supply the required values; resolve CalculateAccountedAmountsFlag through its user value or default. For a new event class, EventClassName must not exceed 25 characters. EventClassCode must be 1 through 30 uppercase letters, digits, or underscores | Create event class | find_event_class_by_code_or_name |
| Event type identity | EventClassCode, EventTypeCode, and EventTypeName | Block | Supply all values; EventTypeName must not exceed 80 characters, and EventTypeCode must be 1 through 30 uppercase letters, digits, or underscores | Create event type | find_event_type_by_code_or_name |
| Advanced-feature exception evidence | Target environment, exact feature name and state when exception evidence is supplied | Use the documented enabled default; do not request a confirmation receipt | The reference resolver evaluates supplied target-specific exceptions; design enforcement owns applicability | Advanced-model mutation selected by the design gate | verify_fah_advanced_event_model_feature |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Generated and parent-derived identifiers | Do not provide ApplicationId, EventMappingId, or parent-derived ApplicationId values unless the operation explicitly allows them | Every create or update | |
| Application name length | Reject ApplicationName longer than 25 characters | Value supplied | |
| Application short name length and pattern | Reject ApplicationShortName longer than 15 characters or containing characters other than uppercase letters, digits, or underscores | Value supplied | |
| Application description length | Reject ApplicationDescription longer than 256 characters | Value supplied | |
| Process category name length | Reject ProcessCategoryName longer than 80 characters | Value supplied | |
| Process category code length and pattern | Reject ProcessCategoryCode longer than 30 characters or containing characters other than uppercase letters, digits, or underscores | Value supplied | |
| Process category description length | Reject ProcessCategoryDescription longer than 240 characters | Value supplied | |
| Event class name length | Reject EventClassName longer than 25 characters | Create new event class | |
| Event class code length and pattern | Reject EventClassCode longer than 30 characters or containing characters other than uppercase letters, digits, or underscores | Value supplied | |
| Event class description length | Reject EventClassDescription longer than 255 characters | Value supplied | |
| Event type name length | Reject EventTypeName longer than 80 characters | Value supplied | |
| Event type code length and pattern | Reject EventTypeCode longer than 30 characters or containing characters other than uppercase letters, digits, or underscores | Value supplied | |
| Event type description length | Reject EventTypeDescription longer than 240 characters | Value supplied | |
| Default user journal category name length | Reject DefaultUserJournalCategoryName longer than 25 characters | Value supplied or defaulted | |
| Generated functional descriptions | For an individually new object only, generate a concise functional description when omitted; keep it within the field maximum without truncation. Omitted descriptions on existing objects remain unchanged, including existing parents of new children | New Application, Process Category, Event Class or Event Type with omitted description | |
| Task-scope relevance gate | Limit object identity prerequisites to Application, Process Category, Event Class, and Event Type. Resolve DefaultUserJournalCategoryName only as the documented Event Class field dependency and evaluate supplied advanced-feature exception evidence only when its design gate applies. Feature configuration remains outside this task; defer all other setup objects to their corresponding tasks | Before requesting additional user input | |
| Input request label | Label each requested item Required now, Optional, or Deferred to a named downstream task. Request only Required now items; do not treat an Optional or Deferred item as a blocker unless this task's documented contract explicitly requires it | Every user-input request | |
| Y or N flags | Reject values other than Y or N for AllowReversalsFlag, ValuationMethodFlag, AutomaticallyDeleteInvalidTransactionsFlag, MaintainSupportingReferenceBalancesFlag, CalculateAccountedAmountsFlag, GroupSourceDataOnImportFlag, and CalculateGainLossAmountsFlag | Applicable value supplied | |
| Transfer target | Reject values other than Y, N, or E for TransferToPeoplesoft | Value supplied | |
| New event-class flag completeness | Resolve the new class's CalculateAccountedAmountsFlag, GroupSourceDataOnImportFlag and CalculateGainLossAmountsFlag from explicit input or creation defaults. TransferToPeoplesoft belongs to its application: use explicit/new-application values or verified current parent state only when required for grouping compatibility; never default an existing parent's target | Create event class | |
| Existing-object partial update | Validate supplied changes and preserve omissions. Creation defaults and generated descriptions must not populate an existing object's update. An affected compatibility rule may require current values through inspect_fah_application_event_model, but those evidence values do not become additional writes; a description-only change needs no unrelated flags | Update existing application, process category, event class or event type | inspect_fah_application_event_model |
| Read-only mapping identifier | Reject EventMappingId in create or update input | Every explicitly requested user transaction identifier operation | |
| Application and process-category alternate keys | Validate supplied key shape first, then require independent complete checks and a reconciled identity from the owning reference resolver before create/reuse/update or descendant preparation. Both keys are mandatory for create; a single exact reuse key may suffice. Do not combine predicates to hide a collision or infer create from a single zero match | Identity selection or mutation preparation | |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.VALIDATE_INPUT | step | 10 | validate_input | valid->MSA.RESOLVE_REFERENCES;invalid->MSA.HANDLE_ERROR | none | stop | Before any lookup or task execution |
