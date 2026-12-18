# Manage Subledger Application Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required field, length, character pattern, enum, or system-owned identifier rule fails | Stop and disclose the exact invalid or missing field; do not truncate or invent a value |
| Advanced-model feature is known disabled or selected-target evidence conflicts with its documented enabled default | Stop before mutation preview and identify the target-specific exception requiring verification. Do not block solely because a confirmation receipt is absent. Do not enable the feature, guess a feature-status endpoint, launch browser navigation or treat generic approval as resolving the exception |
| Category/class capacity is exceeded or cannot be established completely | Report application scope, current and proposed category/class totals when known, the 10/10 limits, and missing-page or identity evidence. Block before preview; do not drop requested rows, subtract unsupported deletions, silently create another application or split submissions to evade limits |
| Scoped LOV returns zero or many matches | Disclose normalized values, actual lookup scope and result count. Event-type absence must cover the entire existing application, including when the intended parent is new, and does not replace proposed-request duplicate checks. Complete zero establishes only create candidacy and skips the absent object's detail read; required existing-parent compatibility still applies. Many matches block; never select by list order |
| Needed detailed FAH event-model lookup is incomplete or ambiguous after a scoped LOV match | Stop the update or no-op decision and record incomplete hierarchy or comparison evidence. Do not substitute an FSM export as the detailed-state lookup |
| Application, process-category, event-class, or event-type LOV finds an existing record | Stop creation. Read detailed current configuration only when needed for the request; an exact requested-state match is no-op, while a difference requires an explicit update or approved new-key decision |
| Explicit journal category on an existing event class does not resolve exactly once | Stop before updating that existing event class; do not apply this lookup to a new event class whose category is defaulted from its event class name |
| New-class or requested flag-update state conflicts with grouping compatibility | Evaluate current state plus explicit changes. Show each conflicting supplied or preserved value and the proposed compatible correction; obtain explicit correction before changing it. Never silently overwrite an omitted existing flag, description or application-level transfer target |
| A partial update lacks required current compatibility evidence | Stop only the affected decision and identify the missing current field/read. Do not replace it with a creation default or request unrelated flags for a description-only update. Corrected prepared archive data requires cancellation and fresh preflight/Task Hook validation |
| Event-type code collides across classes or within the proposed application | Identify the application, repeated code and involved classes/categories. Block before preview, including for new parent branches; never rename, move, recreate or submit only a nonconflicting subset automatically |
| Event-class name cannot be filtered in q, or a predicate/finder request returns HTTP 400 | Use the declared describe-verified application finder and exact local name comparison over complete pagination. Preserve all supplied identities and parent checks. Do not repeat the invalid predicate, drop the name, infer absence from failure or create to probe the contract |
| An out-of-scope setup dependency is requested | Defer it to its corresponding setup task; do not add it as a prerequisite for this task |
| Required Data Loader registration, operation, keys or hierarchy mapping is unavailable | Stop before preview and report the exact missing accountingHubApplications contract. Do not guess a payload or substitute direct REST, UI or FSM writes |
| Read-only lookup has auth, transport, or service failure | Classify the failure, preserve redacted evidence, and retry only a known idempotent read when authorized |
| Prepared archive records differ from the validated request, or task context or target does not match | Return actionable issues before preview. Do not mark the rule passed, modify prepared archive rows through ruleResults or reopen sources; cancel and start a fresh preflight and Task Hook validation with corrected inputs |
| Source, mapping, target or task context changes after capture | Cancel the pending preflight and validate the changed request in a fresh preflight and Task Hook validation with fresh approval; a disk edit cannot change the retained capture |
| Session handle is lost, EOF occurs, the process exits or the pending preflight expires | Stop. A saved preview or affirmative cannot resume a load; start fresh validation and approval through core.data-loader |
| Core preview is ready and approval is pending | Return control to the same core workflow for its approval handoff. Pending approval is not a failed task rule and does not authorize submission |
| Upload or initiation is accepted | Return core's complete accepted-initiation report and Request ID immediately. Use core status and matching terminal-success verification only on a later explicit request; never poll or replay the load automatically |
| Application or process-category alternate keys have mixed zero/existing matches, divergent identities or incomplete coverage | Stop create/reuse/update and descendant preparation. Disclose each supplied key, its safe exact count and the disagreement or missing coverage. Never let a first free key or the optional detailed-state resolver stand in for reconciliation of all supplied keys |


## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required, format, length, enum or system-ownership rule fails, or prepared archive rows differ from the validated request | Correct the exact input; cancel and start fresh capture and validation when prepared archive data must change |
| Existing match | A documented uniqueness LOV finds an existing identity | Read detail only if needed; return no-op for an exact requested-state match, otherwise resolve update or a new approved identity |
| Lookup ambiguity | A documented lookup returns many matches | Narrow the supplied scoped values |
| Design conflict | An application-wide/proposed-request event-type collision exists, or a new class/requested flag update conflicts with supplied or preserved grouping/calculation/transfer values | Disclose the conflicting identities or current/proposed values and require explicit correction; preserve omissions and stop before preview |
| Execution contract gap | Current Data Loader registration, requested operation, keys or hierarchy mapping is unavailable | Resolve the exact core loader contract before preview; do not substitute a direct write route |
| Approval blocker | No current approval bound to the verified preflight and exact pending preview exists when submission is requested | Follow core's artifact-bound approval contract; do not submit or reuse saved approval |
| Auth or transport | A read-only lookup cannot complete | Preserve redacted evidence and stop or make one bounded idempotent-read retry |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Blocking result | Task code, stage, source rule, normalized non-sensitive values, lookup result count when applicable, and one safe next action |
| Execution-contract gap | Task code, requested operation and the exact missing registered business-object, key or hierarchy mapping; no guessed endpoint or payload |
| Before Core Data Loader submission | Display core's returned Business Object Validation Markdown verbatim and follow its approval contract in the same validated load. Preserve task details in the verified preflight; do not add a second task approval or save an approval envelope |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing registered Data Loader contract | Do not guess a payload, operation, key or hierarchy mapping, choose a direct write endpoint or perform a Fusion mutation |
| Lookup failure or ambiguity | Do not assume availability, select the first result, or substitute a local lookup |
| Generated or read-only field supplied | Do not send ApplicationId or EventMappingId unless an explicit operation contract authorizes it |
| Existing object or parent omits a value | Do not apply creation defaults, regenerate its description, infer clearing or expand the requested update. New descendants do not authorize changing an existing parent |
| New event-type parent or partial lookup | Do not skip the existing application's whole-application duplicate check, or treat failed/incomplete evidence as zero matches. Request-wide duplicate validation also applies to new applications |
| Application or process-category alternate keys disagree or required key coverage is incomplete | Do not create, reuse, update or continue descendants using one key's result; report per-key counts and the conflict or missing evidence, then request corrected identifiers or a complete supported read |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.EXECUTION_CONTRACT_GATE | decision | 60 | execution_gate | ready->MSA.READY_FOR_PREVIEW;blocked->MSA.HANDLE_ERROR | MSA.ENFORCE_DESIGN | stop | After applicable read-only task checks, archive-record validation, current mapping and task-context checks pass, before core's artifact-bound preview and approval; no mutation is authorized |
| MSA.HANDLE_ERROR | step | 70 | error_handler | handled->MSA.RETURN_ISSUES | none | stop | Any validation, lookup, dependency, design, or execution-contract failure |
| MSA.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | A blocking issue was classified and disclosed |
| MSA.READY_FOR_PREVIEW | terminal | 90 | terminal | none | MSA.EXECUTION_CONTRACT_GATE | stop | Applicable task checks, archive-record validation, mappings and task context are ready; return ordered ruleResults to the verified core preflight for preview and approval, with no Fusion mutation authorized |
