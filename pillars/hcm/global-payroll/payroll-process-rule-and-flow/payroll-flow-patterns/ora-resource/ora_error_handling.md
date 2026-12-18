# Payroll Flow Patterns Error Handling and Execution Gate

## Source Basis

- Developer instruction received 11 November 2026 (backend task-order contract): backend task-order processing is supported when ProcessTasks.taskSequence contains integer values 1 through N matching the final addition-line order. Do not block or request user confirmation for separate orderedProcessing, sameLoadReferences or stopDependentsOnFailure capability evidence. This supersedes only the earlier dependent-batch capability-evidence gate; preserve input, metadata, anchor, sequence and Data Loader preview/approval checks. The owning contract is Backend Task-Order Contract in ora_dependency_readiness.md.

- Developer request received 6 November 2026: fix the connection-lookup blocker and proceed with the confirmed Compile Formula -> Calculate Payroll -> End Flow insertion. Authoring decision for that request: add the scoped single-addition route in ora_design_enforcement.md; retain ProcessTasks metadata validation and separate Data Loader approval.

- Developer clarification received 6 November 2026: creation uses ProcessFlows and task additions use ProcessTasks, including additions requested with a new flow. Report any separate combined-load dependency blocker precisely without implying that this routing is unresolved.

- Developer instruction received 6 November 2026 (ProcessTasks source key): always populate ProcessTaskKey with a nonblank value unique within the load. This is a local source-record key for ProcessTasks, not a Fusion task identifier; optional metadata requiredness does not permit leaving it blank. Preserve unrelated object contracts and loader approval.

- Developer instruction received 6 November 2026 (mandatory anchor pipeline): resolve parentNodeName and childNodeName before workbook population; copy them exactly and reject blank captured anchors before approval. New flows use planned Start Flow and End Flow boundaries. Preserve explicit topology, verified existing-flow rules, and Data Loader approval.

- Developer instruction received 5 November 2026 (missing insertion anchors): when the complete selected existing flow contains only its Start and End tasks, automatically use those verified boundaries for omitted insertion anchors without asking the user. If other tasks exist, request the missing From and/or To tasks. This narrow exception supersedes conflicting no-implicit-anchor requirements only; preserve explicit relationships, hierarchy/planner checks and core approval.

- Developer instruction received 5 November 2026 (all task parameters as flow parameters): the previously confirmed task-to-flow binding is authoritative for this operation. Use returned BaseFlowTaskParamId for FlowParameter.baseFlowTaskParameterId without asking the user to confirm that mapping again. Preserve unrelated contracts and normal Data Loader preview/approval.

- Developer instruction received 5 November 2026 (DAT transport action): every Payroll Flow Patterns object uses RestAction POST when preparing DAT, including CREATE, UPDATE and DELETE business operations. This task-specific instruction supersedes generic PATCH/DELETE transport inference only; preserve operation routing, OPERATION values, HDL record directives and core approval controls.

- Developer instruction received 5 November 2026: Activity/Category LOV uses PAY_TASK_CATEGORY and Task Group/Sub Category LOV uses PAY_TASK_SUB_CATEGORY through commonLookupsLOV LookupTypeFinder; LookupCode is the code and Meaning is the display value. Preserve unrelated instructions.

- Developer instruction received 5 November 2026 (name-based task additions and common ZIP): all requested task additions use ProcessTasks; populate its metadata-defined flow-name attribute with the exact prompt flow name, without deriving or populating baseFlowId/FlowId for the addition DAT. Package every DAT prepared for the same requested load in one ZIP through core.data-loader. This supersedes conflicting task-creation routing and numeric parent-ID DAT rules only; other component IDs, maintenance/deletion routes and core approval remain unchanged.

- Developer instruction received 5 November 2026 (revised UPDATE/DELETE schema): preserve existing CREATE behavior and temporary IDs; retrieve existing identities/mandatory values; route existing FlowTask UPDATE through ProcessFlows, additions through ProcessTasks and deletions through DeleteFlowTask; enforce the supplied component schema and conditional LDG context. The supplied schema required lists govern UPDATE/DELETE even where illustrative examples omit fields. This instruction supersedes conflicting earlier update routing, broad creation defaults and operation rules only.

- Developer instruction received 5 November 2026: retrieve existing Flow Task Parameters from the supplied Redwood base-flow/base-task endpoint, derive FlowTaskParamId and related data from that response, and send legislativeDataGroupId=null when either the flow or task is not LDG-specific. This endpoint-specific null rule does not replace LDG-query rules for other endpoints.

- Developer instruction received 5 November 2026: resolve FlowChecklist.ChecklistId from the selected task's flowChecklist.BaseChecklistId using the expanded base-flow endpoint; resolve ownership type through ORA_PAY_TASK_OWNERSHIP and owner through payrollChecklistOwnersLOV scoped by OwnerType. Preserve unrelated rules.

- Developer instruction received 30 October 2026 supersedes conflicting existing-flow task-addition rules only: retrieve the complete current hierarchy, require From and To for each addition, interpret before/after in sentence context, and use the deterministic task-local flow-task planner for ordered name-based lines. Baseline-first and branch order are preferences subordinate to dependencies. Keep ProcessTasks, exact names, flow/LDG/base-task ID resolution, unrelated task instructions and core Data Loader approval controls. Earlier prepared records are not proof of creation.




- Developer instruction received 29 October 2026: register ProcessTasks alongside ProcessFlows and use ProcessTasks to add or update a flow task on an existing flow; preserve all other operation routes.

- Oracle Help Center functional sources listed in the companion Payroll Flow Patterns resource files.
- Repository Data Loader approval, execution, status, and retry controls apply to every ProcessFlows or ProcessTasks import.
- Developer instruction received 16 September 2026: always use the Data Loader route for setup mutations.
- Developer-provided FSCR DAT generation workflow received 22 September 2026 defines all-or-nothing JSON validation-error behavior for processFlows DAT generation.
- Developer instruction received 28 October 2026: reject unrequested business-object operations and omit empty child objects from both payloads and DAT files.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Declared task-inventory response contains no directed connections | Do not claim graph completeness or infer edges from task-array order. Use the scoped single-addition route only when its confirmed-anchor conditions pass; otherwise report the missing supported connection contract and stop before the graph planner |
| ProcessTasks local record key validation fails | Identify the affected row(s) and missing, malformed or duplicate ProcessTaskKey under ora_input_validation.md. Block approval even if schema validation passed. Populate omitted keys through the owning allocation rule before capture, or correct supplied conflicts. If a pending session contains invalid keys, cancel it and revalidate corrected sources for fresh approval; do not mutate captured records, silently renumber explicit keys, substitute a Fusion ID or retry a submitted load automatically |
| Planned or captured task anchors are missing, blank or inconsistent | Apply Mandatory Anchor Pipeline in ora_design_enforcement.md and its owning input checks. Stop workbook population for incomplete plans and stop approval for invalid captured rows. Cancel the pending session, correct the sources and obtain fresh validation and approval; do not silently fill captured rows or reuse stale approval |
| Task-to-flow parameter promotion cannot obtain the source ID required by resolve_flow_task_parameters | Stop the affected preparation and report the missing or ambiguous source parameter identity or unsupported target field. The binding is already confirmed: do not ask which ID attribute to use again, invent an ID or substitute a task-definition ID. Mapping confirmation does not waive metadata, preview, approval or uncertain-load reconciliation controls |
| A DAT transport value violates the DAT RestAction transport contract in ora_input_validation.md | Stop before preview or submission and identify the affected object, section and value. Correct the source through the owning contract; keep its requested business operation and HDL directive. Cancel a pending session containing the old value and require fresh validation, preview and approval. A prior HTTP 405 does not authorize an automatic retry or a direct REST write |
| DeleteFlowTask transport or record action violates its DAT contract in ora_input_validation.md | Stop before preview or submission, identify the invalid value and correct it under that owning contract. Cancel any pending preview containing superseded values and validate a new session; previous approval cannot authorize the corrected artifact. Do not change the requested deletion into a task addition or alter other business objects' action rules |
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return PFP.RETURN_ISSUES. For a verified lower release, classify as input_validation, report status unavailable and detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |
| Existing flow or task-addition input is unresolved | Stop before DAT preparation and report the missing flow/LDG/base-task identity, ambiguous supplied task name or node role, or metadata mismatch. Do not request parentNode or childNode IDs as a remedy |
| A multi-record task-addition load is submitted but not confirmed successful | Accepted initiation is not proof that any or all tasks were created. Keep core Data Loader status-request rules; do not automatically poll or resubmit. Name-based task preparation itself does not require per-task load completion checks |
| A task-addition load fails, is partial or times out | Report confirmed successes, failures and unresolved records distinctly. Do not claim batch atomicity, automatically reload successful records, roll back tasks or replay an uncertain load. Reconcile through core Data Loader before preparing a corrective artifact |
| Planner exit and result status | Exit 0 with status planned permits result inspection under Backend Task-Order Contract in ora_dependency_readiness.md and normal Data Loader gates. A capability-only executionReadiness warning is handled by that contract without another confirmation. Invalid input returns exit 2, status blocked, issues and empty lines; never consume partial lines. File or JSON read failures follow the same blocked output contract |
| The deterministic planner rejects input or returns blocked execution readiness | Apply Backend Task-Order Contract in ora_dependency_readiness.md first: capability-only diagnostics on an otherwise valid planned result do not block or require a waiver. For all other failures stop before DAT mapping, preview or submission and report the actual issues. No partial task lines may be used. Apply Missing Insertion Anchor Policy in ora_design_enforcement.md before planner invocation; resolve remaining duplicate names, missing From/To roles, ambiguous baseline, cycles, self-links, unknown references or incomplete hierarchy. A plan is not evidence that earlier records were created |
| A prerequisite task-addition record fails | Report confirmed successes, failed records and unresolved dependents distinctly. Backend task-order support follows Backend Task-Order Contract in ora_dependency_readiness.md; absent independent capability evidence does not reinstate a pre-approval blocker. Do not infer batch atomicity, successful dependent processing or a stop-on-failure guarantee from taskSequence. Retain core status-request, reconciliation and no-automatic-retry controls |
| Checklist target or BaseChecklistId cannot be uniquely resolved | Stop the affected checklist preparation; identify the selected flow, scope and task and request a supported discriminator when multiple checklists exist. Do not substitute another object's ID or select the first child |
| Checklist Owner Type or owner lookup has no exact match or multiple matches | Report the affected field and OwnerType scope, require a valid selection or clarification and stop before DAT preview. Do not default an owner, substitute its name for OwnerId or retry under another ownership type |
| OwnerType changes after an owner was resolved | Discard that stale owner resolution and apply the owning FlowChecklist input and lookup contracts again before a new preview; do not carry an ID from the old type into the new assignment |
| A required FlowChecklist attribute is unsupported by current selected-object metadata | Classify as catalog mismatch and stop the affected artifact; these read-only lookup contracts do not authorize adding unsupported DAT columns, overriding the supplied maintenance operation-schema contract by assumption or bypassing core Data Loader |
| Task-parameter endpoint has missing or ambiguous parent, parameter identity or response-to-FlowTaskParamId mapping | Stop affected preparation; report the exact unresolved identity or mapping and require authoritative metadata or clarification. An empty or incomplete collection is not permission to fabricate a parameter ID |
| Task-parameter LDG specificity is missing or conflicts with the selected context | Stop before the dependent request and apply the endpoint-specific scope contract in ora_reference_lookups.md; do not silently omit the query or classify an unknown scope as non-LDG-specific |
| An existing maintenance identity, mandatory value or response-to-payload mapping is missing or ambiguous | Stop final payload/DAT generation and request clarification with every currently known missing item. Preserve existing-record evidence; never substitute sample IDs, creation defaults or another object identity |
| A sample omits fields required by the supplied maintenance schema | Treat the sample as illustrative, not an exception. Retrieve and include schema-required existing values; Flow DELETE retains FlowName, ConnectorStatusRaw and DefaultFlowFlag, and FlowParameter DELETE retains ParamSequence, DisplayFlag and ParamDispType under the supplied schema. Missing values block generation |
| A requested component operation is unsupported | Report the supported operations in Existing-Record Mutation Contract and emit no partial artifact. FlowTask UPDATE uses ProcessFlows; task addition/deletion use their separate existing contracts |
| Application schema disagrees with current full UCM template or attribute metadata | Classify as catalog mismatch, identify the component and conflicting attribute/operation and stop before preview; no guessed alias, dropped required field or direct REST mutation fallback |
| ProcessTasks metadata lacks the required name-based flow reference or instead mandates numeric parent flow binding | Stop the affected preparation as catalog mismatch; identify the exact unsupported attribute or binding contract. Do not place the name into a numeric column, derive a flow ID for DAT, restore old FlowTask CREATE records or use another loader object as fallback |
| The requested common ZIP contains a missing, invalid or incompatible DAT member | Block the whole selected load before approval, identify the member and its actual failure and correct through core.data-loader. Do not silently omit the member or split into additional submissions |
| New-flow/task dependency resolution is unsupported or unverified in one ZIP | State that routing is resolved: ProcessFlows creates the flow and requested flow parameters; ProcessTasks adds the requested tasks. Separately identify the exact missing dependency-processing evidence under Task Addition Flow Name and Common ZIP Contract, its source and the safe resume stage. Do not report routing confusion, ask the user to choose a business object again, invent parent IDs, claim ZIP order establishes processing order, or submit a parent-only load automatically |
| Activity/Category or Task Group/Sub Category has zero or multiple exact lookup matches | Stop the affected task preparation and identify the field, supplied value and owning resolver. Require a valid selection or disambiguation; never search the other lookup type, use a display value as the code or fabricate a category/subcategory filter |
| A supplied task category/subcategory field is absent from the selected loader contract | Report a component/attribute catalog mismatch and stop the affected artifact; successful LOV resolution alone does not establish that a ProcessFlows or ProcessTasks DAT supports that field |
| Required business information is missing | Report every currently missing business-facing value together and stop before mapping or preview |
| Selected ProcessFlows or ProcessTasks metadata or generated sample is missing or stale | Regenerate the current sample, attribute-details workbook, and key-fields workbook through core.data-loader; do not infer columns |
| Existing flow-pattern lookup returns no update target or multiple targets | Stop and request the exact displayed pattern name and LDG context; do not select by similarity |
| A predefined pattern is targeted for update | Stop and require a user-defined copy |
| A referenced task, parameter source, lookup, value set, LDG, or connected flow is unavailable | Identify the unresolved dependency and stop before preview |
| Fusion read-only lookup returns 401 or 403 | Classify as authentication or authorization failure, not absence |
| Data Loader validation rejects an artifact | Preserve the immutable artifact identity, report sanitized row and field diagnostics, correct the source, and generate a new preview |
| Data Loader import fails or is partial | Retrieve and persist available sanitized status and diagnostics; stop without automatic resubmission |
| Import status times out or is uncertain | Report target environment, selected business object and operation, request identifier, last status, and elapsed wait; reconcile status before considering another submission |
| Post-load read-back differs from the approved preview | Classify as verification failure and stop; do not report success or replay the import |
| DAT validation finds one or more missing, invalid, ambiguous, or unresolved values | Generate no partial DAT content; return only one JSON validation-error object containing every currently known error |
| A required reference lookup returns no match or multiple matches | Identify the attribute, object, reason, and required clarification; do not guess a code or ID and do not generate the DAT content |
| A new-flow ProcessFlows FlowParameter record has an invalid temporary ID, duplicate ID, or BaseFlowId other than 101 | Identify the affected FlowParameter attribute and stop before generation; task additions use the separate ProcessTasks name-binding contract |
| Object-operation or empty-object validation fails | Classify as input validation, identify the affected object and extra, mismatched, or empty operation, and stop before preview or submission. Rebuild from the requested objects using ora_input_validation.md; invalidate any previous preview or approval. Do not invent a child operation to satisfy a service error and do not retry a previous load automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required values, supported formats, a missing mandatory Connector Status, or invalid supplied parameter relationships are missing or invalid | Correct the affected input set and revalidate; retain optional Parameter Basis and Basis Value; new-flow additions require the mandatory anchor pipeline; for existing-flow additions require the planner From/To and hierarchy contract |
| Catalog or metadata mismatch | The selected ProcessFlows or ProcessTasks object is unregistered, stale, or inconsistent with the proposed mapping | Refresh Data Loader metadata and remap |
| Auth or authz | Fusion returns 401, 403, or hides required secured patterns | Refresh authorized access once when the active workflow permits; otherwise stop |
| Fusion API | Read-only lookup returns an unexpected service error | Preserve sanitized diagnostics and stop |
| Process failed | Data Loader reaches a failed or partial terminal status | Retrieve diagnostics, preserve partial outcomes, and stop |
| Process timeout | Data Loader doesn't reach a terminal status within the allowed wait | Record the last status and safe next-check path |
| Approval blocker | The immutable preview or explicit Data Loader approval is absent or stale | Re-preview and obtain approval through core.data-loader |
| Verification failed | Persisted flow configuration doesn't match the approved business design | Report the mismatch and require a new corrective plan |
| DAT validation error | One or more selected-object input, hierarchy, identifier, derivation, enum, metadata, lookup, or supplied-parameter checks fail | Return the complete JSON validation-error result and request the listed required inputs |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before preview | Exact target environment, operation, pattern name, LDG scope, requested task-composition summary, parameter summary, Connector Status and derived DefaultFlowFlag only when a Flow mutation is requested, and unresolved items |
| Before approval | Immutable Data Loader artifact identity, selected business-object name ProcessFlows or ProcessTasks, row counts, create or update intent, defaults applied, warnings, and validation status |
| Before approving a multi-record task-addition artifact | Validate all requested records in the same fresh Data Loader session and preview. Approval covers that exact captured artifact only; changes to names, order, target or records require fresh validation and approval under the core contract |
| After failure | Failure class, affected business record or field, sanitized Oracle diagnostics, partial-success state, and one safe next action |
| After completion | Terminal Data Loader status and read-only business-facing verification against the approved configuration |
| DAT validation failure | Show status validation_error and an errors array; each error contains attribute, object, reason, and requiredInput, with no Markdown, comments, explanatory text, or partial DAT arrays |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A direct REST setup mutation is requested | Do not POST, PATCH, or DELETE setup through a direct REST client; route the setup change through core.data-loader |
| A public flowPatterns attribute appears writable by name | Do not treat read-only API attributes as ProcessFlows import columns without current registered metadata |
| Approval is missing, stale, or bound to another artifact | Do not submit the import |
| A prior submission has an uncertain result | Do not retry until read-only reconciliation proves the prior outcome |
| A destructive change is proposed | Do not proceed without exact target, effect, rollback plan, and the Data Loader workflow's explicit approval |
| Credentials or protected values are present | Do not persist or disclose tokens, secrets, private keys, opaque URLs, or sensitive payload data |
| DAT validation has failed | Do not emit Flow, FlowParameter, FlowTask, FlowTaskParameter or FlowChecklist content, and do not continue to Data Loader preview or submission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PFP.EXECUTION_GATE | decision | 60 | execution_gate | ready->PFP.READY_FOR_DATA_LOADER;blocked->PFP.HANDLE_ERROR | PFP.ENFORCE_DESIGN | stop | After validation, reference resolution, dependencies, defaults, and design enforcement, including passed object-operation and empty-object checks; this gate hands an approved preview candidate to core.data-loader and does not itself perform a Fusion write |
| PFP.HANDLE_ERROR | step | 70 | error_handler | handled->PFP.RETURN_ISSUES | none | stop | Any validation, lookup, dependency, defaulting, design, approval, process, or verification failure |
| PFP.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return all blocking items and one safe next action |
| PFP.READY_FOR_DATA_LOADER | terminal | 90 | terminal | none | PFP.EXECUTION_GATE | stop | Task-local requirements are complete and the artifact is ready for the separate core.data-loader preview and approval workflow; multiple ProcessTasks additions remain records in the same artifact. This terminal does not submit or monitor a load |
