# Manage Subledger Application Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Accounting hub application | Resolve whether the application is new or existing. A new application may be created with its process categories, event classes, and event types in one approved batch. |
| 1a | Current FAH event-model state | After an exact LOV match, read detail only for requested-field comparison or values required by an affected compatibility rule. Include an existing application's transfer target when adding a grouped class. A zero-match new child needs no own detail read, but does not waive required existing-parent state or application-wide event-type uniqueness. Never use creation defaults as existing-state evidence. |
| 1b | Mutation hierarchy and advanced-feature prerequisite | Before an actual mutation, establish complete current-plus-proposed hierarchy counts through inspect_fah_event_model_capacity, or the complete proposed hierarchy for an application proved absent. Apply the design gate for the documented feature default and capacity limits; this does not authorize changing the feature. Read-only queries and fully satisfied no-ops skip these mutation gates. |
| 2 | Process category | For an existing application, resolve whether each process category is new or existing. A new process category may be created with its event classes and event types in one approved batch. |
| 3 | Journal category | For a new event class, default DefaultUserJournalCategoryName to EventClassName without a lookup. Resolve a valid journal category only for an existing event class when the user explicitly supplies a journal category. |
| 4 | Event class | For an existing process category, resolve whether each event class is new or existing. A new event class may be created with its event types in one approved batch. |
| 5 | Event type | For every proposed event type in an existing application, resolve identities across that entire application even when the intended category or class is new. For a confirmed new application, skip live event-type lookup. In both branches require EventTypeCode uniqueness across all proposed classes in that application before preview. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| msa_application | Accounting hub application identity | Yes | Always | Lookup | Fusion subledger applications LOV | find_subledger_application_by_name_or_short_name | The application lookup determines the applicable create branch. Only a reconciled both-create-keys-zero result permits a single approved batch containing the application and all descendants. | Supply an approved unique application name and short name, or resolve the existing application | Reconciled application identity or both-keys-clear create candidacy with per-key receipts |
| msa_event_model_capacity | Complete current/proposed application hierarchy | Conditional | Actual mutation in an existing application | Lookup | Complete current-target accountingHubApplications process-category/event-class hierarchy | inspect_fah_event_model_capacity | Preview needs application-wide cardinality, including categories/classes outside the selected child scope | Resolve complete hierarchy evidence; a new child never waives existing-parent capacity. A new application uses its complete validated proposal instead of a live lookup | Current category/class sets, proposed additions, complete-scope receipt and per-application totals |
| msa_advanced_event_model_feature | Advanced event-model feature enablement | Conditional | Actual mutation where the current or proposed hierarchy contains multiple process categories or multiple event classes | Verify | Documented enabled default and any supplied selected-target exception evidence | verify_fah_advanced_event_model_feature | Use the enabled default unless applicable target evidence contradicts it | No routine confirmation receipt is required. Resolve known disabled state or conflicting selected-target evidence before preview; feature activation belongs to its separately authorized setup workflow | Documented-default basis or selected-target exception disposition |
| msa_event_model_state | Current FAH event-model configuration | Conditional | Exact LOV-matched object needs detailed comparison or affected update compatibility values, or an existing application's transfer target is needed for a new grouped class | Lookup | Fusion Accounting Hub application event-model service | inspect_fah_application_event_model | Current-state evidence preserves omitted fields and evaluates affected compatibility; creating a child does not permit defaulting its existing parent | Resolve required matched-object or existing-parent detail. Missing current evidence blocks the affected decision; do not request unrelated flags for a description-only update | Requested-field comparison, required compatibility values and per-object create/update/no-op classification |
| msa_process_category | Process category identity | Conditional | Only when the containing application already exists | Lookup | Fusion accounting process categories LOV | find_process_category_by_code_or_name | Event classes are scoped by ApplicationId and ProcessCategoryCode. Only a reconciled both-create-keys-zero result permits a single approved batch containing the new process category and its descendants. | Supply or resolve the process category in the selected application | Reconciled process-category identity or both-keys-clear create candidacy with per-key receipts |
| msa_journal_category | Default user journal category | Conditional | Updating an existing event class when the user explicitly supplies DefaultUserJournalCategoryName | Lookup | Fusion journal categories LOV | resolve_default_user_journal_category | An explicit category on an existing event class must resolve before update | Supply one valid journal category name | Validated journal category name |
| msa_event_class | Event class identity | Conditional | Only when the containing process category already exists | Lookup | Fusion accounting event classes LOV | find_event_class_by_code_or_name | Resolve the exact class and parent; a zero match permits new-class candidacy but does not bypass application-wide event-type checks | Resolve supplied code/name through the complete application finder scope and verify process-category membership | Existing event-class identity or new-event-class create candidacy with parent agreement |
| msa_event_type | Application-wide event type identity | Conditional | Event type create, reuse or update in an existing application, including a new category or class | Lookup | Complete Fusion accounting event types LOV scope for the resolved application | find_event_type_by_code_or_name | EventTypeCode uniqueness is application-wide; intended class membership is a separate check. A new parent never waives the whole-application check | Resolve across all classes, reject cross-class collisions and conflicting identities, and validate all proposed codes before preview. A confirmed new application skips the live lookup but still requires request-wide uniqueness | Complete application-wide identity/collision evidence and intended-parent agreement |
| msa_event_type_code_uniqueness | Application-wide event-type code availability | Conditional | Every proposed event type in an existing application, including under a new class or category | Lookup | Fusion accounting event types LOV across the complete application | check_event_type_code_application_uniqueness | A new parent does not bypass application-wide uniqueness; proposed-batch duplicate checks also apply for wholly new applications | Resolve cross-class code collisions before approval | Complete application-wide code availability/collision receipt |


## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact prerequisite identity or evidence already exists | Continue |
| Lookup | A documented read-only Fusion LOV is required | Read-only only |
| Verify | Authoritative prerequisite evidence must be checked | Only when its contract is documented |
| Blocked | Required identity, source, or evidence is missing or ambiguous | No |
| Deferred | Information may be needed by a named downstream task but is not required by this task's documented immediate operation | Continue the active task and record the named downstream task and deferred information |

## Deferred Dependency Handling

| Situation | What Must Happen |
|---|---|
| Information is relevant only to a downstream task, future integration phase, generic product guidance, or an unverified execution route | Record it as a deferred dependency with the named downstream task; do not request it or block the active task |
| Active-task required inputs are complete | Continue the immediate next operation safely without waiting for deferred information |
| A deferred item becomes required by the documented active-task contract | Reclassify it as Required now and request it with that label |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->MSA.APPLY_DEFAULTS;blocked->MSA.HANDLE_ERROR | MSA.RESOLVE_REFERENCES | stop | After reference resolution |
