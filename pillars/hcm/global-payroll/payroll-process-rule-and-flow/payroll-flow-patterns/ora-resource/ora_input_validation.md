# Payroll Flow Patterns Input Validation

## Source Basis

- Developer instruction received 11 November 2026 (backend task-order contract): backend task-order processing is supported when ProcessTasks.taskSequence contains integer values 1 through N matching the final addition-line order. Do not block or request user confirmation for separate orderedProcessing, sameLoadReferences or stopDependentsOnFailure capability evidence. This supersedes only the earlier dependent-batch capability-evidence gate; preserve input, metadata, anchor, sequence and Data Loader preview/approval checks. The owning contract is Backend Task-Order Contract in ora_dependency_readiness.md.

- Developer instruction received 11 November 2026 (ProcessTasks task sequence): after the requested task additions have been sequenced, populate taskSequence with integer values in the same final order starting at 1: first line 1, second line 2, and so on. Preserve unrelated instructions and the separate ProcessTaskKey contract.

- Developer request received 6 November 2026: fix the connection-lookup blocker and proceed with the confirmed Compile Formula -> Calculate Payroll -> End Flow insertion. Authoring decision for that request: add the scoped single-addition route in ora_design_enforcement.md; retain ProcessTasks metadata validation and separate Data Loader approval.

- Developer clarification received 6 November 2026 (backend processing order): the backend processing-order contract is defined for creating a new flow and its parameters through ProcessFlows and adding requested tasks through ProcessTasks in the same ZIP. Prepare the requested DAT files together; use the confirmed contract recorded in ora_dependency_readiness.md rather than requesting that processing-order evidence again. Preserve live selected-object metadata validation and normal Data Loader approval.

- Developer clarification received 6 November 2026: create a flow through ProcessFlows and add tasks through ProcessTasks. This applies when the same request includes a new flow, flow parameters and tasks; preserve the existing common-ZIP, dependency-validation and Data Loader approval requirements.

- Developer instruction received 6 November 2026 (ProcessTasks source key): always populate ProcessTaskKey with a nonblank value unique within the load. This is a local source-record key for ProcessTasks, not a Fusion task identifier; optional metadata requiredness does not permit leaving it blank. Preserve unrelated object contracts and loader approval.

- Developer instruction received 6 November 2026 (mandatory anchor pipeline): resolve every addition's parentNodeName and childNodeName before workbook population, copy planned names exactly, and reject blank captured anchors before approval. New flows in the same load use documented backend boundaries Start Flow and End Flow; existing flows retain the verified-boundary-only exception and clarification for populated flows. Preserve explicit sequence/parallel intent, and cover these cases in acceptance checks. This supersedes optional new-flow anchor handling only; retain normal loader approval.

- Developer instruction received 5 November 2026 (missing insertion anchors): when the complete selected existing flow contains only its Start and End tasks, automatically use those verified boundaries for omitted insertion anchors without asking the user. If other tasks exist, request the missing From and/or To tasks. This narrow exception supersedes conflicting no-implicit-anchor requirements only; preserve explicit relationships, hierarchy/planner checks and core approval.

- Developer instruction received 5 November 2026 (all task parameters as flow parameters): the previously confirmed task-to-flow binding is authoritative for this operation. Use returned BaseFlowTaskParamId for FlowParameter.baseFlowTaskParameterId without asking the user to confirm that mapping again. Preserve unrelated contracts and normal Data Loader preview/approval.

- Developer instruction received 5 November 2026 (DAT transport action): every Payroll Flow Patterns object uses RestAction POST when preparing DAT, including CREATE, UPDATE and DELETE business operations. This task-specific instruction supersedes generic PATCH/DELETE transport inference only; preserve operation routing, OPERATION values, HDL record directives and core approval controls.

- Developer instruction received 5 November 2026: Activity/Category LOV uses PAY_TASK_CATEGORY and Task Group/Sub Category LOV uses PAY_TASK_SUB_CATEGORY through commonLookupsLOV LookupTypeFinder; LookupCode is the code and Meaning is the display value. Preserve unrelated instructions.

- Developer instruction received 5 November 2026 (name-based task additions and common ZIP): all requested task additions use ProcessTasks; populate its metadata-defined flow-name attribute with the exact prompt flow name, without deriving or populating baseFlowId/FlowId for the addition DAT. Package every DAT prepared for the same requested load in one ZIP through core.data-loader. This supersedes conflicting task-creation routing and numeric parent-ID DAT rules only; other component IDs, maintenance/deletion routes and core approval remain unchanged.

- Developer instruction received 5 November 2026 (revised UPDATE/DELETE schema): preserve existing CREATE behavior and temporary IDs; retrieve existing identities/mandatory values; route existing FlowTask UPDATE through ProcessFlows, additions through ProcessTasks and deletions through DeleteFlowTask; enforce the supplied component schema and conditional LDG context. The supplied schema required lists govern UPDATE/DELETE even where illustrative examples omit fields. This instruction supersedes conflicting earlier update routing, broad creation defaults and operation rules only.

- Developer instruction received 5 November 2026: retrieve existing Flow Task Parameters from the supplied Redwood base-flow/base-task endpoint, derive FlowTaskParamId and related data from that response, and send legislativeDataGroupId=null when either the flow or task is not LDG-specific. This endpoint-specific null rule does not replace LDG-query rules for other endpoints.

- Developer instruction received 5 November 2026: resolve FlowChecklist.ChecklistId from the selected task's flowChecklist.BaseChecklistId using the expanded base-flow endpoint; resolve ownership type through ORA_PAY_TASK_OWNERSHIP and owner through payrollChecklistOwnersLOV scoped by OwnerType. Preserve unrelated rules.

- Developer instruction received 2 November 2026: DeleteFlowTask uses RestAction POST and the HDL MERGE record action. Retain the METADATA header; the requested business operation remains deletion of the selected existing flow task. This replaces DELETE transport/action inference for this business object only.

- Developer instruction received 1 November 2026: for tasks already added to a flow, select DeleteFlowTask, derive required attributes through documented endpoints, retain the existing conditional legislativeDataGroupId query, and prepare DAT through core.data-loader. Use top-level BaseFlowId and LegislativeDataGroupId from the expanded flow response and match the requested existing task by FlowTaskName for baseFlowTaskId; preserve unrelated instructions.

- Developer instruction received 30 October 2026 supersedes conflicting existing-flow task-addition rules only: retrieve the complete current hierarchy, require From and To for each addition, interpret before/after in sentence context, and use the deterministic task-local flow-task planner for ordered name-based lines. Baseline-first and branch order are preferences subordinate to dependencies. Keep ProcessTasks, exact names, flow/LDG/base-task ID resolution, unrelated task instructions and core Data Loader approval controls. Earlier prepared records are not proof of creation.



- Developer instruction received 29 October 2026: register ProcessTasks alongside ProcessFlows and use ProcessTasks to add or update a flow task on an existing flow; preserve all other operation routes.

- Oracle Help Center, Introduction to Payroll Flow Patterns: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/payroll-flow-patterns.html
- Oracle Help Center, Flow Pattern Components: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-components.html
- Oracle Help Center, Flow Pattern Parameters: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-parameters.html
- Oracle Help Center, Positive Number Validation for Check Numbers: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/positive-number-validation-for-check-numbers.html
- Oracle Help Center, Flow Submission Support for UCM File Upload: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-submission-support-for-ucm-file-upload.html
- Oracle Help Center, Considerations to Create a Flow Pattern: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/considerations-to-create-a-flow-pattern.html
- Oracle REST API for Oracle Fusion Cloud HCM, Flow Patterns REST endpoints and response metadata: https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-flow-patterns.html
- Developer instruction received 16 September 2026: all setup mutations use core Data Loader with registered business object ProcessFlows.
- Developer instruction received 22 September 2026: reference and List of Values inputs must resolve names or display values to exactly one valid code or ID before create, update, or import; valid supplied codes or IDs are reused without an additional lookup.
- Developer-provided FSCR DAT generation workflow received 22 September 2026 defines the create-only processFlows, Flow, FlowTask, and FlowParameter input and validation contract.
- Developer-provided FSCR REST instruction received 22 September 2026 defines the payrollFlowPatterns describe endpoint and the findByFilterCriteria finder inputs.
- Developer-provided FSCR Payroll Flow Patterns instruction received 25 September 2026 defines mandatory Connector Status, Flow Status to DefaultFlowFlag derivation, object-operation values, and REST-managed task sequencing.
- Developer instruction received 7 October 2026: keep ProcessFlows as the registered business object name, but use processFlows for the top-level DAT discriminator and processFlows.dat for the DAT filename.
- Developer instruction received 28 October 2026: prepare operations only for objects the user requests to create, update, or delete; omit empty child objects from both the payload and DAT file while preserving unrelated instructions.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested operation | Create or copy under the existing creation contract; supported UPDATE or DELETE under Existing-Record Mutation Contract; validation-only request | Block artifact preparation | Resolve one exact business operation for each requested component | Every request |  |
| Flow pattern identity | Exact Flow Pattern name and scope; verified existing FlowId for maintenance | Block existing-record preparation | Resolve one exact target before retrieving requested child identities or values; never infer it from a similar name | UPDATE, DELETE or copy of an existing pattern or component | find_payroll_flow_pattern_by_exact_name |
| Basic information | Flow Pattern name, Description when required, Connector Status, LDG Required choice, and Legislative Data Group when the design is LDG-specific | Block preview | Request the missing business-facing values; derive Flow Status and DefaultFlowFlag from Connector Status under the documented derivation rule | CREATE or copy; UPDATE/DELETE use the existing-record schema and retrieved baseline below | inspect_payroll_flow_setup_metadata |
| Flow composition | Requested activities, task groups, automatic or manual tasks, owners, notification choices, and Process after Error behavior | Do not block | Preserve supplied composition and ownership choices when present; do not require owner, notification, or Process after Error choices solely to create a FlowTask | Create, copy, or structural update | inspect_payroll_flow_setup_metadata |
| Task sequence | Complete ordered addition lines with nonblank parentNodeName and childNodeName for every task; explicit sequence/parallel relationships when multiple tasks are requested | Block workbook population until anchors and topology are resolved | Apply Mandatory Anchor Pipeline and Missing Insertion Anchor Policy in ora_design_enforcement.md. New-flow creation uses the documented planned boundary contract; existing-flow additions use the scoped single-addition route when eligible under Single Addition with Confirmed Existing Anchors in ora_design_enforcement.md, otherwise the complete verified hierarchy and planner. Preserve same-ZIP parent binding and dependency checks | Every task addition, including tasks created with a new flow | inspect_payroll_flow_setup_metadata |
| Flow and task parameters | Parameter name, display option, display format, usage, and sequence; Parameter Basis, Basis Value, and lookup or value-set selection only when supplied or needed by the design | Block only the affected supplied parameter | Supply every required business value; do not require Parameter Basis or Basis Value when neither is supplied | A parameter is added or changed | inspect_payroll_flow_setup_metadata |
| Connector design | Mandatory Connector Status; Connector Name and exact connected flow patterns when connector rules are configured | Block preview | Supply Connector Status at flow level and resolve connected-flow details only when configured | CREATE or copy; UPDATE/DELETE use the existing-record schema and retrieved baseline below | find_payroll_flow_pattern_by_exact_name |
| Translation plan | Installed languages, translated flow names, and optional translated descriptions | Keep translation outside the initial import | Migrate the flow first, then maintain translations in the destination by the documented Translation Editor workflow | User-defined or overridden flow names require multilingual search |  |
| Mutation artifact route | Current selected-object ProcessFlows or ProcessTasks Data Loader sample, attribute-details workbook, key-fields workbook, and immutable validated import artifact | Block preview | Generate current metadata and the sample through core.data-loader; do not hand-author a direct REST mutation payload | Create, copy, or update | inspect_payroll_flow_setup_metadata |
| Existing-flow task maintenance | Exact existing flow/scope and task; requested addition, UPDATE or deletion | Block the affected artifact | Use ProcessTasks for additions, ProcessFlows FlowTask for UPDATE under Existing-Record Mutation Contract, and DeleteFlowTask for existing-task deletion. Do not apply temporary creation keys to existing records | Existing-flow task maintenance | inspect_payroll_flow_setup_metadata |
| Existing-flow task addition | Exact existing flow and LDG; exact new task names; resolved From and To in a baseline or parallel chain for every addition | Defer omitted-anchor resolution until the complete hierarchy is available; block unresolved or ambiguous roles before planner/DAT handoff | Resolve flow/LDG/base-task identities and complete hierarchy, then apply Missing Insertion Anchor Policy in ora_design_enforcement.md and supply both anchors to the normalized planner input. Do not request numeric node IDs | Add tasks to an existing flow | resolve_existing_flow_task_insertion_context |
| Dependent task-creation plan | Local normalized schemaVersion 1.0 planner input: flow, existingHierarchy, newTasks, chains; optional verified loadContract | Block invalid input or contradictory ordering | Use the complete contract in ora_input_validation.md, Planner Input Contract. Mark exactly one baseline, then parallel chains in prompt order; each chain includes both anchors and its sequential nodes. Every addition is defined once; shared new anchors are boundary references, not duplicate definitions | Multiple ProcessTasks additions to an existing flow; new-flow planning follows Mandatory Anchor Pipeline |  |
| Reference or LOV identity | A valid code or ID; or a reference name or display value with a documented field-specific resolver | Block the affected create, update, or import row | Use the field-specific read-only resolver in ora_reference_lookups.md; do not place an unresolved name in a code or ID field | Any create, update, or import containing a reference or LOV attribute |  |
| DAT create scope | Exactly one requested Flow and only requested nonempty FlowParameter records in processFlows; prepare all requested task additions separately under ProcessTasks | Block unsupported or extra records | Preserve Flow and FlowParameter creation contracts and temporary IDs. Do not emit ProcessFlows FlowTask CREATE rows; include the separate task DAT in the same load ZIP | A new flow and optional tasks/parameters are requested | inspect_payroll_flow_setup_metadata |
| Object-operation scope | The user's requested create, update, or delete targets and operation for each business record | Block unrequested targets or ambiguous operation intent | Include only requested operations; ProcessTasks task additions use one operation record per added task in the same DAT. Do not generate a parent Flow mutation merely to carry a task addition. Preserve existing operation-support gates | Every payload and DAT preparation |  |
| Flow record attributes | Existing CREATE/copy requirements: OPERATION, temporary FlowId, FlowName, BaseFlowName, LdgRqdFlag, Connector Status business input and derived DefaultFlowFlag; LDG when scoped. UPDATE/DELETE requirements are owned by Existing-Record Mutation Contract below | Return a validation error and no partial DAT content | Preserve the creation contract; retrieve existing mandatory values for maintenance rather than applying creation defaults | A Flow record is generated | inspect_payroll_flow_setup_metadata |
| FlowTask record attributes | Every requested task addition uses the current ProcessTasks contract and exact prompt flow name; existing FlowTask UPDATE uses ProcessFlows maintenance schema and deletion uses DeleteFlowTask | Block unsupported or unresolved mapping | Follow Task Addition Flow Name and Common ZIP Contract below. Do not populate numeric parent flow IDs or ProcessFlows task-creation records for additions | Each requested task operation | inspect_payroll_flow_setup_metadata |
| FlowParameter record attributes | OPERATION and the current metadata-required identifiers and fields; Parameter Basis and Basis Value are optional | Return a validation error and no partial DAT content | Do not require Parameter Basis or Basis Value unless the supplied design uses them; resolve every supplied reference value | Each requested FlowParameter record | inspect_payroll_flow_setup_metadata |
| payrollFlowPatterns describe metadata | One complete describe response containing every returned attribute and finder definition with data type, requiredness, validation, accepted values, format, length restriction, reference or LOV dependency, finder name, and finder attributes | Block metadata-backed validation and field documentation | Retrieve the supplied payrollFlowPatterns describe endpoint and retain the complete response contract | Before the payrollFlowPatterns collection or finder response is interpreted | inspect_payroll_flow_patterns_describe |
| findByFilterCriteria finder inputs | LegislativeDataGroupId; optional FlowName searchText | Block the finder request when LegislativeDataGroupId is absent | Supply the target LDG ID; add FlowName only when search text is provided | GET payrollFlowPatterns through findByFilterCriteria | list_payroll_flow_patterns_by_filter |
| Existing-flow task deletion | Exact existing flow name, LDG context when applicable, and each existing task name to remove | Block missing or ambiguous selection | Resolve the flow and requested task identities through resolve_existing_flow_task_deletion_context; use current DeleteFlowTask metadata for all required DAT fields | Delete tasks already added to a flow | resolve_existing_flow_task_deletion_context |

## Flow Task Activity and Task Group Inputs

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task Activity or Category | Valid category code, or exact Activity/Category display value | Do not require an omitted optional selection; block an invalid supplied selection | Resolve the display value through the dedicated category resolver and preserve the returned code | Activity/Category is supplied for a requested task operation | resolve_flow_task_category |
| Task Group or Sub Category | Valid subcategory code, or exact Task Group/Sub Category display value | Do not require an omitted optional selection; block an invalid supplied selection | Resolve the display value through the dedicated subcategory resolver and preserve the returned code | Task Group/Sub Category is supplied for a requested task operation | resolve_flow_task_subcategory |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Alias consistency | Activity and Category refer to the same selection; Task Group and Sub Category refer to the same selection. If both aliases are supplied, require agreement after resolution; report conflicting values rather than selecting one silently | Both aliases for a selection are supplied |  |
| Task presentation field mapping | For ProcessFlows FlowTask UPDATE use CategoryType and SubCategoryType with resolved codes under the existing maintenance schema. For ProcessTasks additions populate only supported metadata-defined fields; do not copy ProcessFlows field names into ProcessTasks by assumption. Omitted optional fields on UPDATE retain existing values without adding unrelated attributes | Requested task category/subcategory preparation | inspect_payroll_flow_setup_metadata |

## Task Addition Flow Name and Common ZIP Contract

This section supersedes conflicting earlier numeric flow-ID DAT binding and ProcessFlows task-creation instructions. It applies to every requested task addition, including tasks requested together with a new flow. Existing flow/parameter creation constants, FlowTask UPDATE through ProcessFlows and DeleteFlowTask deletion remain unchanged.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact prompt flow name | Populate the exact flow name given in the prompt in the flow-name attribute confirmed by the full current ProcessTasks UCM template and attribute metadata. Do not uppercase, normalize, replace the name with a base name, derive a numeric flow ID for DAT or put the name into an ID-typed field | Every task addition | inspect_payroll_flow_setup_metadata |
| Name-field support | Require the current ProcessTasks contract to publish a supported flow-name attribute and parent-binding semantics. Do not assume its exact label or add a guessed FlowName/baseFlowName column. If metadata only permits numeric parent binding or contradicts this required name binding, report the specific catalog mismatch and stop; do not silently restore baseFlowId/FlowId binding | Before addition DAT mapping | inspect_payroll_flow_setup_metadata |
| Read identity versus DAT identity | IDs returned for existing-flow selection or used by documented hierarchy-read paths remain read context only. Do not call a lookup solely to turn the prompt flow name into a DAT parent ID; preserve hierarchy completeness, exact scope and existing planner validations without copying those flow IDs into the addition DAT | Existing-flow task additions | resolve_existing_flow_task_insertion_context |
| Selected load contents | Collect all nonempty DAT members prepared for the same user-requested load, including ProcessTasks and any separately requested ProcessFlows or DeleteFlowTask operations. Keep each registered business object's own discriminator, schema, filename and records; never merge unrelated columns or add unrequested business operations | One requested load containing one or multiple DATs | inspect_payroll_flow_setup_metadata |
| One ZIP submission unit | Pass the complete selected source set together to one core.data-loader preparation session, using its supported multi-source inputs, so all selected DAT members are included in the same ZIP. Validate every member before one common preview and approval; do not split them into separate ZIPs or submit separate loads automatically. DAT/ZIP serialization and memory retention remain owned by core.data-loader | Preparing the requested HDL load | inspect_payroll_flow_setup_metadata |
| Filename collisions and invalid members | Ensure every member has its metadata-supported filename and no duplicate case-insensitive basename or duplicate business-object root. Consolidate compatible records under the same supported DAT only through the loader's declared workflow. An invalid, missing or incompatible member blocks the selected load rather than being silently dropped | Common ZIP validation | inspect_payroll_flow_setup_metadata |
| New flow and dependent tasks in one ZIP | Routing is already resolved: ProcessFlows creates the Flow and requested FlowParameters; ProcessTasks adds every requested task using the exact prompt flow name. Apply the confirmed new-flow combined-load contract in ora_dependency_readiness.md. Continue validating current registered name-field support, keys, anchors and compatible ZIP membership; do not request backend processing-order evidence again for this confirmed route. Stop on a conflicting live contract or unresolved input. Do not invent parent IDs or submit a parent-only load automatically; the processing-order confirmation does not establish atomicity or replace Data Loader approval | A requested task depends on a flow created by the same load | inspect_payroll_flow_setup_metadata |

## Existing-Record Mutation Contract

Source: revised developer-provided application schema and maintenance rules dated 5 November 2026. This section governs UPDATE and DELETE, superseding conflicting earlier maintenance requirements only. Flow and FlowParameter CREATE behavior, including temporary IDs and required references, remains unchanged. Task additions now follow the later Task Addition Flow Name and Common ZIP Contract through ProcessTasks, including tasks requested with a new flow. The supplied CREATE samples do not override these scoped rules.

### Operation Routing

This table covers creation and maintenance. A request to create a flow with parameters and tasks selects both ProcessFlows and ProcessTasks; the business objects have distinct responsibilities within the same setup task.

| Object or Intent | Business Object | Supported Operation | Rule |
|---|---|---|---|
| Create a flow and its requested flow parameters | ProcessFlows | CREATE | Create the Flow and nonempty requested FlowParameter records. Do not emit FlowTask CREATE records; requested task additions use ProcessTasks even when the flow is new |
| Flow | ProcessFlows | UPDATE, DELETE | Resolve the exact existing flow and include schema-required fields below |
| FlowParameter | ProcessFlows | UPDATE, DELETE | Resolve the exact existing parameter under its selected flow |
| FlowTask on an existing flow | ProcessFlows | UPDATE | This explicitly replaces earlier ProcessTasks update routing; use the existing task-instance identity, not a base-task definition ID |
| Add a task to a new or existing flow | ProcessTasks | Current addition contract | Populate the metadata-defined flow-name attribute with the exact name from the prompt; use the planned boundary rules for a new flow and the existing planner rules for an existing flow. Package this DAT with the other requested DATs |
| Delete a task already added to a flow | DeleteFlowTask | Existing deletion contract | Preserve RestAction POST and HDL MERGE; do not add an unsupported OPERATION column. DleteFlowTask in the source text refers to the already registered DeleteFlowTask object |
| FlowTaskParameter | ProcessFlows | UPDATE, DELETE | Resolve the exact existing task parameter through resolve_flow_task_parameters |
| FlowChecklist | ProcessFlows | UPDATE | Resolve ChecklistId and any requested ownership changes through the documented checklist resolvers |
| Task addition requested with a new flow | ProcessTasks | Current addition contract | This latest task-addition instruction supersedes the earlier ProcessFlows new-flow FlowTask CREATE exception. Preserve Flow/FlowParameter temporary creation IDs; validate name-based new-parent binding and dependencies under the current loader contract before approving the common ZIP |

### Supplied Maintenance Schema

All listed component attribute values have string type. Required lists below apply to each supported UPDATE and DELETE, not only UPDATE; a minimal sample omitting a required field is not load-ready. Retrieve omitted required existing values before generation. This table defines the supplied application contract; current selected-object Data Loader metadata must also support every generated field and operation.

| Object | Supported OPERATION | Required Attributes for UPDATE and DELETE | Allowed Component Attributes |
|---|---|---|---|
| Flow | UPDATE, DELETE | OPERATION, FlowId, ConnectorStatusRaw, FlowName, DefaultFlowFlag | OPERATION, FlowId, FlowName, BaseFlowName, Description, LegislativeDataGroupId, LdgRqdFlag, DefaultFlowFlag, ConnectorStatusRaw, MtWithoutSoaFlag |
| FlowParameter | UPDATE, DELETE | OPERATION, FlowParameterId, ParamSequence, DisplayFlag, ParamDispType | OPERATION, FlowParameterId, LegislativeDataGroupId, BaseFlowId, BaseFlowParameterName, ParameterName, ContextParamFlag, DisplayFlag, ParamDispType, ParamUsageType, ParamValueSet, DefaultType, DefaultVal, ParamLookup, ParamSequence, ParameterCode, baseFlowTaskParameterId |
| FlowTask | UPDATE | OPERATION, FlowTaskId | OPERATION, FlowTaskId, FlowTaskName, CategoryType, SubCategoryType, IgnorePreReq, StartNotifFlag, EndNotifFlag, ErrorNotifFlag, VerifyFlag, WarningNotifFlag, CriticalAlertsNotifFlag, CmpletdAlrtsNotifFlag, SubmittingUserFlag, CorrProcessesNotifFlag, LegislativeDataGroupId |
| FlowTaskParameter | UPDATE, DELETE | OPERATION, FlowTaskParamId | OPERATION, FlowTaskParamId, DefaultType, DefaultVal, LegislativeDataGroupId |
| FlowChecklist | UPDATE | OPERATION, ChecklistId | OPERATION, ChecklistId, RunSequence, OwnerType, OwnerId, LegislativeDataGroupId |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| LDG applicability | A record whose verified existing LegislativeDataGroupId is populated is LDG-specific and must retain that ID. For enterprise records preserve the documented blank or omitted representation; never fabricate an LDG or demand one solely because the component is present | Existing-record maintenance | resolve_existing_process_flow_component |
| Existing identity | Resolve every operation-required ID and verify flow/task/parameter/checklist parentage; require one exact target. Read-side field names and payload ID names are not interchangeable without an explicit mapping | UPDATE or DELETE | resolve_existing_process_flow_component |
| Required and requested fields | Include every required schema field, the conditional scoped LDG ID, current metadata-required transport/references and every explicitly requested supported modification. Retrieve existing required values that the user did not change. DELETE contains only its required business fields and any API-required references; do not drop required fields merely because a sample omits them | ProcessFlows UPDATE or DELETE | inspect_payroll_flow_setup_metadata |
| Preservation and dependencies | For FlowParameter and FlowTaskParameter, retain verified existing dependent attribute values when they remain required for the resulting parameter configuration. Do not default omitted basis, lookup, value-set or binding values. If a controlling attribute is explicitly changed, revalidate its dependencies through their documented resolvers; missing mapping or ambiguous dependencies block only the affected preparation | Existing parameter maintenance | resolve_existing_process_flow_component |
| Schema and loader reconciliation | Use exact case-sensitive labels, uppercase OPERATION and listed string types; serialize IDs as exact decimal strings without floating-point conversion. Reject an unsupported or unknown component attribute. Required application fields must exist in the full target UCM template and attribute metadata; absence from a partial generated sample alone does not prove unsupported. A genuine application-schema/loader mismatch blocks preparation and must be reported specifically | Every maintenance artifact | inspect_payroll_flow_setup_metadata |
| Empty or unrelated content | Reject an empty root payload and empty arrays. Include only requested components, without synthesizing a Flow mutation for a child-only operation. Root transport structure and required parent references do not authorize extra mutations | Every payload or DAT preparation |  |
| Required existing data is unavailable | Collect all currently missing values, ambiguous identities and undocumented response mappings, then request clarification before final payload or DAT generation. Do not repair them with temporary IDs, sample values, names in ID fields or creation defaults | UPDATE or DELETE | resolve_existing_process_flow_component |

## Existing Flow Task Parameter Inputs

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Existing task-parameter identity | Exact flow and scope, exact existing flow-task identity and one uniquely identified existing parameter within that task | Block only the affected task-parameter preparation | Resolve existing parameter data through the documented endpoint; require the returned parameter's authoritative identity mapping to FlowTaskParamId, never a sample or another object's ID | A requested existing FlowTaskParameter operation requires current values or FlowTaskParamId | resolve_flow_task_parameters |
| Task-parameter LDG scope | Verified flow/task LDG-specificity and applicable resolved LDG ID, or explicitly verified non-LDG-specific context | Block the request on unresolved scope | Apply the endpoint-specific LDG query rule in ora_reference_lookups.md; do not treat missing scope as global | Existing task-parameter retrieval | resolve_flow_task_parameters |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Existing task-parameter DAT identity and values | Validate the returned identity mapping, exact attribute labels, types, required values and operation support against the current selected-object contract. Preserve required existing values unless explicitly changed through a supported operation; omit unrequested optional values and unrelated objects | A task-parameter record is prepared | inspect_payroll_flow_setup_metadata |
| All task parameters promoted to flow parameters | Require one source task parameter per requested FlowParameter addition and the metadata-supported baseFlowTaskParameterId field. Consume the confirmed binding from resolve_flow_task_parameters without requesting another user confirmation. Preserve exact ID text and selected task/flow scope; normal duplicate, parameter-design, metadata and POST transport checks still apply. Do not add an unrequested FlowTaskParameter mutation solely to carry this binding | User asks to add all task-level parameters as flow parameters | resolve_flow_task_parameters |

## FlowChecklist Identity and Ownership Input

These requirements apply only when the user requests checklist changes. They supply read and reference-resolution knowledge; Existing-Record Mutation Contract owns maintenance operation support and the current selected-object schema must confirm writable attributes.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Existing checklist target | Exact flow name and scope, exact existing flow-task name, and one uniquely selected checklist beneath that task | Block only the affected checklist preparation | Resolve the selected task's returned BaseChecklistId to ChecklistId; ask for a checklist discriminator when multiple children exist | A requested existing FlowChecklist operation requires ChecklistId | resolve_flow_checklist_by_task |
| Checklist Owner Type | Valid resolved GROUP or USER code, or exact supported display value; verified existing type when unchanged | Block owner resolution when type cannot be established | Resolve a supplied display value without inventing a default; do not require a new owner type for an unrelated checklist change | Owner Type is requested or required to resolve an owner | resolve_flow_checklist_owner_type |
| Checklist owner selection | Valid resolved OwnerId, or exact owner DisplayName within the selected OwnerType | Block the affected owner assignment | Resolve the owner only after OwnerType is established; do not reuse a result from another type | Owner is explicitly requested for modification | resolve_flow_checklist_owner |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Checklist identity and parent context | Require ChecklistId to originate from the uniquely matched task's BaseChecklistId and verified flow/LDG context; never apply new-flow temporary IDs to an existing checklist | A requested existing checklist change | resolve_flow_checklist_by_task |
| Ownership context changes after lookup | Invalidate the old owner resolution and resolve any requested owner again under the final OwnerType. Preserve unrelated existing fields and do not infer a replacement owner from the old name | OwnerType changes after OwnerId was resolved | resolve_flow_checklist_owner |
| Checklist DAT mapping | Validate ChecklistId, OwnerType and OwnerId against the current selected business-object schema before populating an explicitly requested checklist record. Omit unrequested checklist objects; do not create a parent Flow or FlowTask mutation solely to carry lookup context | A checklist record is prepared through core.data-loader | inspect_payroll_flow_setup_metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A predefined pattern is selected for modification | Direct editing is not permitted | Copy the delivered pattern, rename the copy, and apply changes only to the user-defined copy | find_payroll_flow_pattern_by_exact_name |
| LDG Required restricts the pattern to an LDG | Require an exact authorized LDG context and legislation | Resolve the target context before preparing the import artifact | inspect_payroll_flow_setup_metadata |
| A task parameter is bound to another flow or task parameter | Require the source parameter to exist and be available before the dependent parameter | Correct parameter sequence and binding before preview | inspect_payroll_flow_setup_metadata |
| A connector references another flow | Require one exact accessible connected pattern; connected predefined flows must be in the same LDG | Resolve the connected pattern and verify required flow security | find_payroll_flow_pattern_by_exact_name |
| The import schema or key semantics differ from the current metadata for the selected business object | The artifact is stale or unsupported | Regenerate the Data Loader sample and remap source data before preview | inspect_payroll_flow_setup_metadata |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| ProcessTasks local record key | Require the metadata-supported ProcessTaskKey column and a nonblank string value on every ProcessTasks operation row, even when metadata marks it optional. Reject missing, null, empty, whitespace-only or surrounding-whitespace keys. Require exact key uniqueness across every ProcessTasks row for all flows and source members included in the same load/ZIP, not merely within each worksheet. Validate prepared sources and captured session records before approval. Allocate missing keys before workbook population under ora_defaulting_rules.md; never derive Fusion task/flow IDs from this local key | Every ProcessTasks DAT preparation or validation, including XLSX/CSV conversion | inspect_payroll_flow_setup_metadata |
| Prepared and captured ProcessTasks.taskSequence | Require the exact metadata-supported taskSequence column on every prepared addition row and captured ProcessTasks record. Validate its integer value against the 1-based final line-position assignment owned by Standard Defaults in ora_defaulting_rules.md. Reject missing, blank, fractional, zero, negative, duplicate, skipped or out-of-order values in the ordered addition list. Metadata optionality does not waive this rule. If preparation is wrong, apply the owning assignment and revalidate; if captured values are wrong or task order changes, cancel and validate a corrected source in a fresh session before approval. Do not repair captured data in place | ProcessTasks task additions to new or existing flows after their order is resolved; not existing-task UPDATE or DeleteFlowTask deletion | inspect_payroll_flow_setup_metadata |
| Planned and captured task anchors | Require parentNodeName and childNodeName on every planned addition and every corresponding captured ProcessTasks record. Missing, null, empty or whitespace-only values fail validation. Match both captured names exactly to their planned values and preserve planned record order. Read captured session records, not the source workbook, for the pre-approval check; no in-session repair is permitted | Every task addition, including a new flow and tasks submitted together |  |
| DAT RestAction transport contract | Require the exact uppercase value POST in every emitted RestAction attribute for all Payroll Flow Patterns business objects: ProcessFlows (processFlows root and populated Flow, FlowTask, FlowParameter, FlowTaskParameter and FlowChecklist sections), ProcessTasks and DeleteFlowTask. Apply this to CREATE, UPDATE and DELETE business operations. Do not derive PATCH or DELETE from the business operation or generic Data Loader conventions. RestAction is transport only: retain each route, supported OPERATION and HDL record directive; do not add an unsupported OPERATION field or an unrequested object. Missing or non-POST values block preview until corrected | Every task DAT preparation or validation, including XLSX/CSV sources converted to DAT |  |
| Flow Pattern name is absent | Block the row and request a business-facing name | Create or copy |  |
| A predefined flow is targeted for an in-place edit | Reject the operation and require a user-defined copy | Update | find_payroll_flow_pattern_by_exact_name |
| Connector Status is absent | Reject the Flow record because Connector Status is mandatory at flow level | A Flow record is requested for create or update | resolve_connector_status |
| Flow Status and Connector Status are available | CREATE retains the existing derivation and Active default. On UPDATE preserve existing DefaultFlowFlag and ConnectorStatusRaw unless explicitly changed; invoke derivation only for an explicitly requested supported status change. DELETE preserves schema-required existing values without applying Active | A Flow record is prepared | derive_default_flow_flag |
| LDG Required is supplied | Accept only a current value confirmed by ProcessFlows metadata; do not equate the public read-side codes Y, B, and N with writable loader values without metadata confirmation | Create or update | inspect_payroll_flow_setup_metadata |
| Display is supplied for a parameter | Require the intended behavior: Mandatory, optional display, or hidden-derived value | Parameter maintenance | inspect_payroll_flow_setup_metadata |
| Display Format is Positive Number | Require a non-decimal positive whole number with no letters, special characters, or comma separators | Start Check Number or End Check Number on a user-defined Generate Check Payments task |  |
| Display Format is UCM | Permit it only for a flow that uploads data; require the submitted value to be the UCM Content ID generated by the upload | File-upload flow parameter |  |
| Parameter sequence is supplied | Require each dependency source to have a lower sequence than the parameter that depends on it; hidden parameters are processed after required or dependent inputs | Parameter maintenance |  |
| Parameter Basis or Basis Value is supplied | Validate the supplied value against the design and current metadata. Do not require either attribute when it is not supplied | Parameter maintenance | inspect_payroll_flow_setup_metadata |
| Process after Error is selected | Require an explicit business decision that subsequent processing may continue after the predecessor errors; never enable it implicitly | Task maintenance |  |
| A technical field is included in the Data Loader artifact | Require the field, operation support, requiredness, type, length, key role, and parent-child mapping to be present in the current metadata for the selected business object | Every import artifact | inspect_payroll_flow_setup_metadata |
| ProcessTasks addition identifiers are prepared | Use the exact prompt flow name in the metadata-supported flow-name attribute. Do not derive or populate baseFlowId, BaseFlowId, FlowId or a temporary parent flow ID for the addition DAT. Resolve baseTaskId and applicable LDG only under current ProcessTasks metadata and their existing documented resolvers | Add a task to a flow | inspect_payroll_flow_setup_metadata |
| Multiple task-addition records are prepared | Prepare one DAT operation record per planner output line in returned order. Each line supplies task, parentNodeName and childNodeName. Do not emit order, chainId, dependsOn, requestedEdges or readiness as DAT attributes. Do not consume blocked output or omit requested tasks | ProcessTasks additions after planning |  |
| ProcessTasks node names are prepared | From Task or Parent Task identifies the parent. In add A after B, B is the parent; in add A before B, B is the child. Do not use generic Before Task or After Task labels without sentence context. Require both parentNodeName and childNodeName as nonblank strings in every addition, even when loader metadata marks them optional. Preserve exact names; validate unique task instances and reject missing references, duplicate-name ambiguity, self-links and cycles | ProcessTasks additions |  |
| A From or To task is omitted | Keep both anchors mandatory in the normalized planner chain. Resolve missing values through Missing Insertion Anchor Policy in ora_design_enforcement.md after complete hierarchy retrieval; do not block intake solely because the prompt omitted an anchor that the policy can resolve. If unresolved, request the missing business-facing task name before DAT preparation; do not omit childNodeName | Existing-flow ProcessTasks additions |  |
| ProcessTasks sample is mapped to DAT | Map the exact prompt flow name to the registered ProcessTasks flow-name field, successful planner lines or the scoped single-addition line to exact parentNodeName and childNodeName when applicable, and documented task/LDG references to their supported attributes. Do not populate parentNode, childNode or numeric parent flow IDs. Use the exact current metadata labels and filename; never insert a name into a numeric baseFlowId column | ProcessTasks addition DAT preparation | inspect_payroll_flow_setup_metadata |
| ProcessTasks LDG attribute label is selected | Derive the value from the top-level LegislativeDataGroupId. The supplied sample key includes a trailing space; use the exact registered ProcessTasks attribute label in the DAT, preserving a trailing space only if current metadata requires it. Do not treat sample whitespace as a different business attribute | ProcessTasks addition DAT preparation | inspect_payroll_flow_setup_metadata |
| A direct REST create, update, or delete is proposed | Reject the route; prepare the change only through core.data-loader | Every mutation |  |
| OPERATION is populated | Require the exact uppercase operation permitted for the selected component and route. Existing-record ProcessFlows support follows Existing-Record Mutation Contract; preserve CREATE rules and DeleteFlowTask POST/MERGE without inventing OPERATION | Every requested component; selected-object transport fields remain separate |  |
| DAT top-level identity is prepared | Require processFlows as the top-level business object discriminator and processFlows.dat as the DAT filename; reject ProcessFlows in either case-sensitive position | ProcessFlows DAT artifacts only; obtain ProcessTasks identity and filename from its own metadata | inspect_payroll_flow_setup_metadata |
| DAT object hierarchy contains an invalid parent-child relationship | Reject the relationship. New Flow and requested FlowParameter operations retain their existing links; task additions are ProcessTasks name-based records in their own DAT. A child-only maintenance operation retains verified required parent references without creating an unrequested parent mutation | Requested operation-specific DAT generation | inspect_payroll_flow_setup_metadata |
| A payload or DAT object has no requested operation records | Omit the object entirely: no empty arrays, empty object placeholders, null child values, blank operation rows, or child-only METADATA sections without operation rows. Header-only worksheets in editable samples may remain visible, but must not become payload objects or DAT sections | Every payload and DAT preparation, including conversion from generated samples |  |
| A generated object-operation pair differs from the user's request | Reject the extra or mismatched operation before preview; each business record must correspond to a requested create, update, or delete with its metadata-supported identity and required references. Required selected-object transport fields and parent references do not authorize additional business-object mutations | Every generated Flow, FlowParameter, FlowTask, FlowTaskParameter and FlowChecklist record | inspect_payroll_flow_setup_metadata |
| DAT output contains an attribute absent from current business-object metadata | Reject the attribute and block generation until the current metadata for the selected business object supports it | Every generated Flow, FlowParameter, FlowTask, FlowTaskParameter and FlowChecklist record | inspect_payroll_flow_setup_metadata |
| DAT scalar value is not a string | Reject the value unless current ProcessFlows metadata explicitly requires another data type | Every generated ProcessFlows attribute; ProcessTasks uses its own metadata and the addition contract | inspect_payroll_flow_setup_metadata |
| FlowId or a child BaseFlowId differs from 101 | Reject generation; FlowId and every child BaseFlowId must be the string 101 | New-flow ProcessFlows DAT create request only; not ProcessTasks task maintenance |  |
| FlowTask creation identity is prepared | Use only the current ProcessTasks addition contract. Do not allocate 201-series ProcessFlows FlowTask IDs or reuse an existing task-instance ID to create a task. UPDATE/DELETE retain their separate resolved existing identities | A task is added to a flow | inspect_payroll_flow_setup_metadata |
| FlowParameterId allocation is invalid | For CREATE only, preserve existing temporary ID allocation. For UPDATE/DELETE, require the existing parameter ID from its documented read response and mapping, never a 301-series constant | FlowParameter records | inspect_payroll_flow_setup_metadata |
| BaseFlowName, BaseFlowTaskName, or BaseFlowParameterName is generated | Preserve existing creation derivation only for CREATE. On UPDATE/DELETE preserve existing identity/name values unless the user explicitly requests a supported modification; do not regenerate a base name from an unchanged or renamed display name without documented support | ProcessFlows component preparation | inspect_payroll_flow_setup_metadata |
| LdgRqdFlag, DefaultFlowFlag, IgnorePreReq, VerifyFlag, ContextParamFlag, or DisplayFlag is populated | Validate against the current operation-specific schema and documented lookup. DefaultFlowFlag supports the existing Y/N/H/I derivation; do not apply the Y/N-only flag rule to H or I. Preserve unrelated existing values on maintenance | Applicable ProcessFlows component | inspect_payroll_flow_setup_metadata |
| ParamDispType or ParamUsageType is populated | Require a value supported by current ProcessFlows business-object metadata | A FlowParameter record is generated | inspect_payroll_flow_setup_metadata |
| ParamSequence is populated | Require a numeric value that is unique among all FlowParameter records in the same Flow | A FlowParameter record is generated |  |
| LegislativeDataGroupId is absent or unresolved while LdgRqdFlag is Y | Return a validation error and generate no partial DAT content | A Flow record is generated with LdgRqdFlag Y | resolve_legislative_data_group_by_exact_name |
| DAT validation succeeds | Return the JSON DAT object with nonempty arrays only for requested supported components, including FlowTaskParameter and FlowChecklist when requested; omit empty and unrequested objects. A validation result does not replace core Data Loader preview and approval | processFlows DAT generation |  |
| payrollFlowPatterns attribute metadata is absent from the describe response | Treat the attribute contract as undocumented; do not infer its data type, requiredness, accepted values, format, length, or reference or LOV dependency | REST metadata capture or response validation | inspect_payroll_flow_patterns_describe |
| A finder name or finder attribute is absent from the describe response | Reject its use as undocumented until a complete describe response confirms it | Any payrollFlowPatterns finder invocation | inspect_payroll_flow_patterns_describe |
| findByFilterCriteria is invoked without LegislativeDataGroupId | Block the request and ask for ldgId | GET payrollFlowPatterns | list_payroll_flow_patterns_by_filter |
| FlowName searchText is absent | Invoke findByFilterCriteria with LegislativeDataGroupId only; do not invent a FlowName filter | GET payrollFlowPatterns | list_payroll_flow_patterns_by_filter |
| Display Type is Value Set and Lookup is supplied | Require exactly one exact ValueSetCode match from the documented module-scoped valueSets endpoint and place ValueSetCode in Lookup | FlowParameter create, update, or import | resolve_flow_parameter_value_set_lookup |
| DeleteFlowTask DAT attributes are prepared | Require resolved baseFlowId, LegislativeDataGroupId and baseFlowTaskId under the documented resolver and current DeleteFlowTask requiredness. Validate every additional required attribute, key, exact label, discriminator, operation and filename against its own registered metadata. Preserve identifier precision; block unresolved values. Include only requested task deletions and verified parent references; keep unrelated tasks and the flow unchanged. Route DAT preparation, validation, preview and approval through core.data-loader | Delete tasks already added to a flow | inspect_payroll_flow_setup_metadata |
| DeleteFlowTask DAT transport and record action | Set RestAction to POST and emit the task operation row with the HDL MERGE directive. Retain the METADATA header and metadata-supported attribute labels. Do not use RestAction DELETE or an HDL DELETE directive for this business object, and do not add an unsupported OPERATION attribute. MERGE and POST are loader/transport values; the business intent remains deletion of the uniquely selected existing flow task. Invalidate a pending preview containing superseded values and require fresh validation and approval after correction | Every DeleteFlowTask DAT preparation or validation |  |

## Planner Input Contract

For the scoped single-addition route defined in ora_design_enforcement.md, validate one task/parentNodeName/childNodeName line directly; the graph-planner input contract below is not used.

The local planner consumes explicit relationships interpreted by FSCR from the
user prompt. The following contract is evaluated by PFP.VALIDATE_INPUT for input
shape; invocation waits for the verified hierarchy at PFP.CHECK_DEPENDENCIES.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Planner schema and flow | Supply a JSON object with schemaVersion equal to 1.0, flow.name and flow.legislativeDataGroupName. Use an explicit null LDG for a global flow. Match the exact selected flow and LDG to existingHierarchy.flowName and existingHierarchy.legislativeDataGroupName | Existing-flow task-addition planning |  |
| Existing hierarchy shape | Supply existingHierarchy.complete true, tasks as every existing task-instance name, edges as every directed [from, to] name pair, and startTaskName and endTaskName as distinct existing tasks. complete is a caller attestation after the declared live lookup, not an independent server check by the script. Never infer connections from array order | Existing-flow task-addition planning | resolve_existing_flow_task_insertion_context |
| Exact task names and boundaries | Require nonblank strings unique across existingHierarchy.tasks and newTasks. Preserve case, spaces and punctuation; reject pipe delimiters, CR, LF and NUL. Start cannot have incoming connections and End cannot have outgoing connections. Start and End are existing anchors, never additions | Existing-flow task-addition planning |  |
| Chain definitions | Supply a nonempty newTasks array and chains array. Each chain has a unique id, kind baseline or parallel, and nodes describing its intended final path including both anchors. Require exactly one baseline, identified by the prompt or the unambiguous single-task boundary insertion authorized by Missing Insertion Anchor Policy in ora_design_enforcement.md; other chains are parallel in prompt order. Each new task is an interior node of exactly one defining chain with immediate From and To. Existing tasks may be interior nodes. A new task defined elsewhere may be a boundary anchor of another chain | Existing-flow task-addition planning |  |
| Duplicate instances and unsupported joins | Reject duplicate-name ambiguity and repeated definitions; do not rename tasks, append IDs or silently distinguish instances by base-task ID. This name-only contract does not represent multiple definitions of one addition to create a multi-parent or multi-child join. Ask for clarification when the requested graph cannot be represented by unique defining chains | Existing-flow task-addition planning |  |
| Optional legacy load contract | loadContract, when supplied to the existing-flow planner, contains only boolean orderedProcessing, sameLoadReferences and stopDependentsOnFailure. Retain this input-shape check, but do not require these fields or invent true values. Apply Backend Task-Order Contract in ora_dependency_readiness.md to capability-only diagnostics; these flags are not an additional readiness or user-confirmation prerequisite | Existing-flow task-addition planning |  |

### Planner Input Example

This example defines a baseline and a parallel branch containing its own sequential
tasks. It is illustrative input, not a persisted runtime payload.

```json
{
  "schemaVersion": "1.0",
  "flow": {"name": "Example Flow", "legislativeDataGroupName": "Example LDG"},
  "existingHierarchy": {
    "complete": true,
    "flowName": "Example Flow",
    "legislativeDataGroupName": "Example LDG",
    "startTaskName": "Start Task",
    "endTaskName": "End Task",
    "tasks": ["Start Task", "End Task"],
    "edges": [["Start Task", "End Task"]]
  },
  "newTasks": ["A", "B", "C", "D"],
  "chains": [
    {"id": "main", "kind": "baseline", "nodes": ["Start Task", "A", "B", "End Task"]},
    {"id": "branch1", "kind": "parallel", "nodes": ["Start Task", "C", "D", "End Task"]}
  ]
}
```

## Business-to-REST Mapping Requirements

The public flowPatterns REST resource is a read and submission model, not the writable setup contract for ProcessFlows. Use these attributes for read-only comparison only. Resolve every writable Data Loader column from current registered metadata.

| Business Concept | Public Read-Side Attribute | Public Contract | Writable ProcessFlows Mapping |
|---|---|---|---|
| Flow pattern name | FlowPattern | Required, read only, maximum length 250 | Resolve from current ProcessFlows metadata |
| Description | Description | Read only, maximum length 250 | Resolve from current ProcessFlows metadata |
| Flow identifier | FlowId | Read-only integer identifier | Use only as current metadata permits; never invent |
| Base flow | BaseFlowId and BaseFlowName | Read-only inheritance identity | Resolve copy semantics from current ProcessFlows metadata |
| Flow status | FlowStatus | Do not pass in the Flow payload; default to Active when absent and derive DefaultFlowFlag with Connector Status | Use the documented DefaultFlowFlag derivation; verify writable columns against current ProcessFlows metadata |
| LDG requirement | LDGRequired | Read-only values Y, B, and N; documented default Y | Resolve writable value from current ProcessFlows metadata |
| Legislative context | LegislativeDataGroupId and LegislationCode | LDG identifier and country code | Resolve key and validation rules from current ProcessFlows metadata |
| Connector | ConnectorName and ConnectorStatus | Read-only connector tag and connector behavior | Resolve writable attributes from current ProcessFlows metadata |
| Flow parameter | FlowParameter and BaseFlowParameterName | Display name and base parameter code | Resolve parent-child columns and keys from current ProcessFlows metadata |
| Parameter presentation | Display and DisplayFormat | Display values Y, M, N; documented formats include date, lists, number, text, UCM, and value set | Resolve loader values from current ProcessFlows metadata |
| Parameter derivation | ParameterBasis and BasisValue | Binding type and its associated source or constant | Resolve loader values and dependency keys from current ProcessFlows metadata |
| Parameter order and direction | Sequence and Usage | UI processing order and input/output usage | Resolve loader values from current ProcessFlows metadata |
| Tasks, activities, owners, notifications, and sequence graph | Not exposed by the cited flowPatterns response schema | Functional behavior is documented in Payroll Flow Patterns pages | Resolve child objects, keys, and associations from current metadata for the selected ProcessFlows or ProcessTasks object |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PFP.VALIDATE_INPUT | decision | 10 | validate_input | passed->PFP.RESOLVE_REFERENCES;missing->PFP.HANDLE_ERROR;invalid->PFP.HANDLE_ERROR | PFP.CHECK_RELEASE | stop | Every Payroll Flow Patterns request before lookup, dependency resolution, or artifact preparation; validate each requested object-operation pair and omit unrequested or empty child objects from payloads and DAT, including sections originating from header-only sample worksheets; apply Existing-Record Mutation Contract and Operation Routing for requested maintenance components; never apply CREATE defaults to existing records; task additions require exact prompt flow-name binding through ProcessTasks and all DATs for the requested load belong to one core Data Loader ZIP under Task Addition Flow Name and Common ZIP Contract; enforce the DAT RestAction transport contract for every emitted object and operation before preview; validate all-task-parameter promotion through the confirmed resolver binding without a repeated mapping question; require resolved nonblank anchors before workbook population and validate captured addition anchors against the ordered plan before approval under Mandatory Anchor Pipeline; enforce ProcessTasks local record key on every prepared and captured ProcessTasks row and reject missing or duplicate keys across the load before approval; before approval validate prepared and captured ProcessTasks.taskSequence under Prepared and captured ProcessTasks.taskSequence, after the owning post-sequencing assignment |

## Anchor Acceptance Cases

These cases are required coverage for preparation and captured-record validation. They specify expected behavior; this resource update does not create or claim execution of Python tests.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| New flow with one task and omitted boundaries | Produce one planned line with parentNodeName Start Flow and childNodeName End Flow; copy both into workbook and captured DAT fields | New flow plus task in the same load |  |
| New flow with an explicit sequential chain | Preserve the requested chain and creation dependencies; every emitted line has its actual planned parent and available downstream child. Do not give all sequential tasks the same parent | Multiple tasks requested in sequence |  |
| New flow with explicit parallel branches | Preserve each branch and its internal sequence with the documented outer boundaries; clarify unspecified branch topology | Parallel task additions with a new flow |  |
| Existing boundary-only flow | Use the verified actual Start and End names, including names different from Start Flow and End Flow, without another anchor question | Complete hierarchy has only its two boundaries |  |
| Populated existing flow with an omitted anchor | Block preparation and request only the missing From/To task; do not automatically select End | At least one other task exists |  |
| Valid explicit anchors | Preserve the supplied task relationships exactly and validate their unique identities | Explicit From/To or before/after relationships |  |
| Missing, blank or mismatched captured anchors | Reject before approval, even if the workbook or metadata treated the fields as optional; cancel and revalidate corrected sources | Captured ProcessTasks row fails the owning validation contract |  |

## ProcessTasks Task Sequence Acceptance Cases

These cases specify the authoring contract; they do not claim execution of a runtime test.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Three task-addition lines are sequenced | Populate taskSequence as 1 for the first final line, 2 for the second and 3 for the third; preserve their planned anchors and order | ProcessTasks addition preparation | |
| One task is added through the scoped single-addition route | Populate taskSequence with 1 without changing the confirmed anchors | One ProcessTasks addition | |
| Existing supplied ProcessTaskKey values differ from line positions | Retain valid keys under their existing contract and derive taskSequence independently from final line positions; do not copy one field into the other | ProcessTasks addition preparation | |
| Captured sequence values are blank, fractional, duplicated, skipped or out of order | Block approval under Prepared and captured ProcessTasks.taskSequence; cancel and revalidate a corrected source | Captured ProcessTasks addition records | |
| The final task order changes | Reassign taskSequence from the revised order before source population; any already captured source or approval requires fresh validation and approval | Task-addition order is revised | |
| An existing task is updated or deleted | Preserve its existing operation-specific rules; do not renumber existing flow tasks using the addition-only assignment | Existing-task maintenance | |

## Backend Task-Order Acceptance Cases

These cases specify the authoring contract; they do not claim execution of a runtime test. The dependency policy is owned by Backend Task-Order Contract in ora_dependency_readiness.md.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| New-flow tasks have taskSequence 1, 2 and 3 in final line order | After other required checks pass, continue to normal Data Loader preview without requesting backend capability evidence or a task-order waiver | New flow and three ordered additions | |
| An existing-flow planner returns valid planned lines and only missing legacy capability flags | Apply the owning backend contract, assign and validate taskSequence in final line order, and continue without a separate capability confirmation; do not alter the planner result or fabricate flags | Existing-flow dependent additions | |
| loadContract is omitted or its well-typed flags are false | Do not add a confirmation or evidence gate for those flags; apply the owning backend contract and retain all other validations | Otherwise valid task additions | |
| Captured taskSequence is missing, duplicated, fractional, skipped or out of order | Block under Prepared and captured ProcessTasks.taskSequence; backend ordering support does not waive valid source data. Cancel and validate corrected sources in a fresh session | Captured additions fail sequence validation | |
| Planner input or anchors are invalid | Preserve the existing blocker; the backend contract does not waive ambiguous relationships, incomplete hierarchy, invalid names or failed planning | Task planning fails for a reason other than legacy capability flags | |
| Task-order checks pass but load approval is absent | Present the normal Data Loader preview and wait for its approval; no extra task-order confirmation is requested | Ready task-addition load | |
