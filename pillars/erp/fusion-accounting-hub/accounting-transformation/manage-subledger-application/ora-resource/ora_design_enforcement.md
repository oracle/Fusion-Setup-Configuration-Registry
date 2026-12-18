# Manage Subledger Application Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity gate | Always check application identity. Category/class parent checks apply when the containing parent exists. Check event types across every class of an existing application even when their intended parent is new; also validate uniqueness across the entire proposed application before preview. New parents and descendants may still share one approved batch. |
| 1a | Current-state gate | Resolve exact identities first and classify each object as create, update or unchanged. Read matched-object detail for requested comparisons and current values required by affected compatibility rules, including existing-parent state for a new child. A zero-match child needs no own detailed read. Never default an existing object because its child is new; an FSM export is not a detailed-state route. |
| 1b | Advanced-model prerequisite and capacity gate | For an actual mutation, use complete current and validated proposed hierarchy evidence. Enforce application-wide category/class limits and apply the documented feature default and selected-target exception check when the current or proposed model is advanced, before preview readiness. These are task prerequisites, not approval or authority to enable a feature. |
| 2 | Journal-category gate | For a new event class, default a missing DefaultUserJournalCategoryName to EventClassName and do not run a journal-category lookup. For an existing event class, run the lookup only when the user explicitly supplies DefaultUserJournalCategoryName. |
| 3 | Event-class compatibility gate | For new classes, resolve creation values and the application's transfer target as applicable. For updates, evaluate only affected compatibility rules using current state merged with explicit changes; preserve omitted fields. A description-only update does not trigger unrelated flag requirements. Grouping cannot silently change the application-level transfer target. |
| 4 | Scope gate | Treat all objects other than Application, Process Category, Event Class, Event Type, and the DefaultUserJournalCategoryName Event Class field dependency as deferred to their corresponding setup tasks. The advanced-feature gate verifies prerequisite evidence only; enabling or changing that feature is outside this task |
| 5 | Preview-readiness gate | For accountingHubApplications, require current registered Data Loader operations, keys and hierarchy mappings, completed applicable read-only task checks, and agreement between the validated request and the verified preflight's prepared archive records. Return ordered task-rule results to that same session for preview; this gate does not authorize a mutation. Core Data Loader prepares the final archive before Task Hook and submits those retained exact bytes only after approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Application create or reuse | Error | find_subledger_application_by_name_or_short_name | Resolver has not proved both create keys clear, or every supplied reuse/update identifier does not agree on one existing application | Require the complete reconciled resolver result before candidacy; resolve conflicting identifiers instead of proceeding on one key's zero match | Yes |
| Actual mutation in a current or proposed model with more than one process category or more than one event class | Error | verify_fah_advanced_event_model_feature | The feature is known disabled or explicit selected-target evidence conflicts with its documented enabled default and remains unresolved | Use the documented enabled default for Flexible Configuration of Accounting Hub Cloud Service End to End Flow; do not require a separate human confirmation receipt. Resolve only applicable target-specific exceptions before preview. A single-category/single-class model, read-only query or fully satisfied no-op does not activate this feature gate | Resolve exception evidence only; never activate the feature or substitute a different execution route automatically |
| Actual event-model mutation in an existing application | Error | inspect_fah_event_model_capacity | Complete current hierarchy or full validated proposal is unavailable, or the final application would exceed 10 process categories or 10 event classes across all categories | Count distinct current identities plus all validated new identities per exact application; include unselected categories/classes, count reused/updated objects once, reject duplicate/conflicting proposed identities separately and never subtract unsupported deletions. Exactly 10 is allowed, 11 is blocked. Preserve totals and complete-scope evidence through archive-record validation; changed preapproval evidence requires cancellation and revalidation | Reduce the requested additions explicitly or resolve missing evidence; do not silently omit rows, delete configuration or split loads to evade the final-state limit |
| Actual new-application event-model creation after complete absence proof | Error | | The complete proposed hierarchy exceeds 10 process categories or 10 event classes, or requested identities/parentage are incomplete or conflicting | Count every proposed category and event class across the new application before capture; apply the same 10/10 limits and advanced-feature gate without querying an application proved absent. Multiple new applications are evaluated independently | Correct the proposal before preview; no fabricated existing-state receipt |
| Update or no-op decision when detailed state is needed | Error | inspect_fah_application_event_model | Required current comparison/compatibility state is unavailable, incomplete or ambiguous, or an existing object would change without explicit intent | Compare requested fields and affected compatibility state; treat an exact requested-state match as no-op. Preserve all omissions. An absent child needs no own detailed read, but required existing-parent compatibility still applies | Yes |
| Partial update or existing parent of a new child | Error | inspect_fah_application_event_model | Creation defaults or generated descriptions add unrequested changes to an existing object, or current-value evidence is emitted as extra writable changes | Apply defaults only to individually new objects. Keep existing omitted values unchanged and include only explicit supported changes plus required loader identity/linkage. Missing relevant current evidence blocks; it never authorizes defaulting | Correct before capture, or correct the source and repeat preflight/Task Hook validation |
| Process category create or reuse in an existing application | Error | find_process_category_by_code_or_name | Resolver has not proved both create keys clear, or every supplied reuse/update identifier does not agree on one category in the resolved application | Require the complete reconciled resolver result before candidacy; resolve conflicting identifiers instead of proceeding on one key's zero match | Yes |
| Event class create or reuse in an existing process category | Error | find_event_class_by_code_or_name | EventClassCode or EventClassName is not unique in the application and process-category context | Resolve the existing class or select approved unique values. A zero match permits its event types in the same approved batch. | Yes |
| Existing event class update with user-supplied journal category | Error | resolve_default_user_journal_category | The explicitly supplied DefaultUserJournalCategoryName is not exactly one valid journal category | Supply or resolve one valid journal category | Yes |
| New event class or an update affecting grouping compatibility, with resolved GroupSourceDataOnImportFlag=Y | Error | | Explicit or preserved current CalculateGainLossAmountsFlag is Y | Disclose the incompatible supplied/current value and propose N for explicit correction. Do not silently change an omitted existing flag; creation-only derivation still applies to an omitted flag on a new class | Yes |
| New event class or an update affecting grouping compatibility, with resolved GroupSourceDataOnImportFlag=Y | Error | | The containing application's explicit or preserved current TransferToPeoplesoft is Y or E | Disclose the incompatible target and propose an explicit application-level correction or revised class request. Never reset an existing application's transfer target to N merely because a class is new or updated | Yes |
| New event class or update affecting a flag compatibility rule | Error | inspect_fah_application_event_model | Values required for that affected check remain unresolved after new-object defaults or current-state resolution, as applicable | Use creation defaults only for new objects. Resolve omitted existing values as evidence and retain them unchanged; require explicit correction of conflicts. Do not impose unrelated flag completeness on description-only updates | Yes |
| Event type create, reuse or update in an existing application, including new parent branches | Error | find_event_type_by_code_or_name | Proposed new EventTypeCode already exists anywhere in the application, existing identity belongs to another class, supplied lookup identities conflict, or complete application scope is unproved | Check the whole application without narrowing by class/category. An exact existing row under the intended class may be compared for reuse/no-op/update; a cross-class collision blocks new creation. Do not move or recreate it, and do not use partial results as absence | Resolve the conflict before preview; no automatic code change or reparenting |
| Entire proposed application event model, whether the application is new or existing | Error | | Two proposed new event types use the same EventTypeCode anywhere in that application's class/category hierarchy | Compare all proposed new codes grouped by exact resolved application identity, or validated new application name/short-name identity when no ID exists. Reject duplicates across and within classes before capture; do not fabricate IDs or rename codes. The same code in different applications is not an application-wide collision | Correct the exact duplicate before preview |
| Before Task Hook preview | Error | | Required task checks or current loader mappings are incomplete, the task context or target differs from the selected workflow, or prepared operations, application/process-category/event-class/event-type values, row counts or parent-child links differ from the validated request | Evaluate only the exact retained archive records against the validated request and registered mappings. Reject missing, extra, duplicate or conflicting rows and unsupported fields. Return ordered ruleResults through that session; cancel and recapture corrected inputs on any required change | Yes |
| At Core Data Loader upload or initiation | Error | | The retained preflight, final ZIP or verified Task Hook envelope is missing, changed, unapproved or mismatched to the selected target/task/operation | Follow core file-based preflight and Task Hook build/approve/verify commands. Persist the returned taskValidationEnvelope unchanged and submit the retained exact archive through approved-preflight. Do not regenerate or repeat live validation after approval. Changed source, mapping, target, task context or artifact requires fresh preflight and approval | Yes |
| Every proposed event type in an existing application, including new class/category branches | Error | check_event_type_code_application_uniqueness | EventTypeCode already belongs to another class, conflicts with supplied existing identity, or complete application-wide evidence is unavailable | Block approval until the code is available application-wide or exactly matches the intended existing object for reuse/update/no-op | Yes |


## Data Loader Artifact Handoff

Follow core/data-loader/SKILL.md and its Task Hook contract. Complete preparation
and defaulting before core conversion. Require the persisted final archive and
verified task-routed preflight, then inspect that exact archive and current
registered mappings. Reconcile all hierarchy rows, operations, keys, counts and
values with the validated request before reporting ordered ruleResults.

Use build-data-load-preview with finalData.archiveSha256. After core's contextual
approval, obtain approve-data-load-preview and verify-approved-data-load-archive
outputs through Task Hook. Persist the returned taskValidationEnvelope unchanged
and submit the exact artifact through the retained approved preflight. Never
fabricate an envelope or invoke Task Validator directly. MSA.READY_FOR_PREVIEW
confirms task readiness only and never authorizes a write. Changed source,
mapping, target, task context or archive requires fresh preflight/validation and
approval. Core owns private artifact storage, integrity checks and cleanup.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_subledger_application_by_name_or_short_name | Every application create or reuse | Existing application identity or new-application create candidacy | ora_reference_lookups.md |
| inspect_fah_application_event_model | Exact matched-object comparison or current values required by an affected compatibility rule, including existing-parent transfer state for a new grouped class | Requested comparison values, required current compatibility values and per-object operation classification; omissions remain unchanged | ora_reference_lookups.md |
| inspect_fah_event_model_capacity | Actual event-model mutation in an existing application, including new category/class branches | Complete current hierarchy, exact proposed additions, application-wide category/class totals and pagination proof; reuse a complete equivalent current hierarchy read | ora_reference_lookups.md |
| verify_fah_advanced_event_model_feature | Actual mutation when either current or proposed hierarchy has multiple process categories or multiple event classes | Documented enabled-default basis or selected-target exception disposition; known disabled state or unresolved conflicting evidence blocks advanced mutation | ora_reference_lookups.md |
| find_process_category_by_code_or_name | Only when the containing application already exists | Existing process-category identity or new-process-category create candidacy | ora_reference_lookups.md |
| find_event_class_by_code_or_name | Only when the containing process category already exists | Existing event-class identity or new-event-class create candidacy | ora_reference_lookups.md |
| resolve_default_user_journal_category | Every event class update with a journal category | Validated journal category name | ora_reference_lookups.md |
| find_event_type_by_code_or_name | Event type create, reuse or update in an existing application even when its intended category/class is new | Complete application-wide existing type/code evidence and intended-parent agreement; proposed codes are additionally checked across the whole request | ora_reference_lookups.md |
| check_event_type_code_application_uniqueness | Every proposed event type in an existing application, including new class/category branches | Complete application-wide code counts, owning classes and terminal-pagination evidence | ora_reference_lookups.md |


## Authoring Regression Scenarios

These are static review scenarios for the authored rules, not live Fusion test
receipts or a separate executable rule engine.

| Scenario | Expected Result |
|---|---|
| Existing application contains CLASS_A / TEST_PAYMENT; create TEST_PAYMENT under CLASS_B | Application-wide lookup finds the existing code; block before preview instead of treating class-B absence as availability |
| New category and new class under an existing application reuse an existing event-type code | The new-parent branch still performs the whole-application event-type lookup and blocks the collision |
| New application proposes TEST_PAYMENT in two different classes, or twice within one class | The full proposed-request check rejects the duplicate before capture; no event-type lookup for an application proved absent |
| Two different applications each propose TEST_PAYMENT | No cross-application duplicate is inferred; validate each application's own scope independently |
| Existing class has grouping Y and gain/loss N; change its description only | Emit only the requested description change plus required loader keys; preserve grouping Y, gain/loss N, parent transfer target, other options and descriptions; no unrelated flag question |
| Existing class has grouping N and gain/loss Y under transfer target E; request grouping Y only | Read the required current values, disclose both compatibility conflicts and require explicit correction; do not silently write gain/loss N or transfer N |
| New grouped class is added under an existing application with transfer target E | Apply only new-class defaults; preserve the parent, disclose the target conflict and require explicit correction before preview |
| Existing application transfer target changes from N to E and one of its classes has grouping Y | Check every affected existing class using complete current hierarchy evidence, disclose the conflict and block without implicitly changing any class flags |
| A relevant omitted current flag or transfer target cannot be read during a flag update | Block the affected compatibility decision; do not use creation defaults as substitutes for missing current state |
| EventClassName is non-queryable and the exact requested class appears on a later application-finder page | Page the full application result and match the name exactly in memory; never issue q on EventClassName |
| Supplied event-class code/name identify different records or the matched class belongs to another category | Block the identity/parent conflict; do not drop a criterion, choose the first row or report absence |
| New application proposes two categories/classes and selected-target evidence shows the feature disabled or conflicts with its enabled default | Block before preview until the target-specific exception is resolved; an otherwise valid proposal, successful describe or generic approval does not resolve it |
| Same advanced proposal has no feature confirmation receipt and no selected-target exception evidence | Use the documented enabled default without a feature-enablement question; continue only when identity, capacity, mapping and all other task checks pass |
| Current application has 9 categories or 9 classes; add one with no feature-default exception | Exactly 10 passes the capacity gate after complete application-wide enumeration; evaluate category and class totals independently |
| Current application has 10 categories or 10 classes; add one, including beneath a new parent | Reject final total 11 even when the selected category has spare capacity; do not split loads or omit unselected categories/classes |
| New application proposes 11 categories or 11 classes across several categories | Reject before capture without a live detail query for the absent application |
| Existing application already has 10 classes; update one description or reuse an existing class | Do not count the same class again; apply the documented feature default and exception check without unrelated option questions or automatic flag changes |
| Existing hierarchy is paginated, a nested page fails, or a current/proposed identity conflicts | Block capacity readiness; never treat a partial count, duplicate or failed read as spare capacity |
| Read-only query or fully satisfied no-op lacks a feature receipt | Return the requested facts/no-op through its existing route without mutation-capacity validation or a feature-enablement question |
| Application one free key: ApplicationName=NEW_APP is absent; ApplicationShortName=TAKEN_APP belongs to an existing application | Check both keys; block mixed zero/existing results regardless of search order, before detailed-state lookup or approval |
| Application reverse free key: ApplicationName names an existing application; supplied ApplicationShortName is unused | Block; neither name-first matching nor short-name-first zero permits reuse/create |
| Application divergent keys: Supplied name resolves to application A; supplied short name resolves to B | Block; do not choose either identity or silently drop a key |
| Application both free: Both required create keys have complete successful zero-match results | Allow application create candidacy, subject to remaining task gates |
| Application same existing identity: Both supplied keys resolve exactly once to the same ApplicationId with agreeing values | Reuse/update/no-op comparison only; no duplicate create |
| Category one free key: In the selected application, new ProcessCategoryCode and existing ProcessCategoryName, or existing code and new name | Check both within that application and block either mixed-zero ordering |
| Category divergent keys: Supplied code resolves to category A; supplied name resolves to category B in the same application | Block instead of choosing a category or proceeding with descendants |
| Category both free or same existing identity: Both required keys are absent, or both resolve to the same category in the selected application | Respectively allow create candidacy or reuse/update/no-op comparison; never treat an existing category in another application as the selected identity |
| Incomplete second key: First key is free or has one match; second supplied key lookup fails, is ambiguous, or lacks terminal coverage | Block; no early success or create candidacy |
| Single supplied reuse key: Only application short name or only category code supplied | Exactly one complete match may establish reuse; zero cannot establish create candidacy without the other required create key |
| Later-page collision: First application-wide page has no TEST_PAYMENT; a later page contains it under A | Exhaust pagination, detect collision and block; first-page zero never proves availability |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->MSA.EXECUTION_CONTRACT_GATE;blocked->MSA.HANDLE_ERROR | MSA.APPLY_DEFAULTS | stop | Before task execution |
