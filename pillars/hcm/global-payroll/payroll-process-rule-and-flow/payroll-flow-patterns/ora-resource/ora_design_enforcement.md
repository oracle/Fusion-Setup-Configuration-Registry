# Payroll Flow Patterns Design Enforcement

## Functional Knowledge Summary

Payroll flow patterns define reusable orchestration for automatic payroll processes, reports, and manual verification tasks. A submitted flow is an instance of a predefined or user-defined pattern. User-defined patterns can be created from scratch or copied from delivered patterns; delivered patterns aren't edited in place. The pattern owns task composition, activity and task-group presentation, owners, notifications, Process after Error behavior, the directed task sequence, parameters and bindings, connector rules, and security context.

Flow and task parameters must be designed together. Display behavior, format, usage, sequence, and any supplied basis or basis value determine what the submitter enters, what Fusion derives, and how one task passes output to another. Parameter Basis and Basis Value are optional. Positive Number and UCM formats carry specific validation and file-upload semantics.

Flow connectors persist reusable consolidation rules on the pattern, whereas linked flows are selected during flow submission. Task Flow connector status is required when connected-flow results must contribute to processing; Parameters Only doesn't provide that result-consolidation behavior. Flow sequencing must account for tasks that lock earlier payroll results. Multilingual user-defined names are maintained after migration through the Translation Editor.

The public flowPatterns REST resource supports read-only discovery and payroll-flow submission. It does not publish the writable setup schema for ProcessFlows. All Payroll Flow Patterns setup mutations use core.data-loader with current metadata for the selected registered object. Use ProcessTasks for every task addition with exact prompt flow-name DAT binding, ProcessFlows for existing FlowTask UPDATE, and DeleteFlowTask for existing-task deletion; retain ProcessFlows new-flow creation and other supported operations. Direct REST setup mutation is prohibited.

## Source Basis

- Developer instruction received 11 November 2026 (backend task-order contract): backend task-order processing is supported when ProcessTasks.taskSequence contains integer values 1 through N matching the final addition-line order. Do not block or request user confirmation for separate orderedProcessing, sameLoadReferences or stopDependentsOnFailure capability evidence. This supersedes only the earlier dependent-batch capability-evidence gate; preserve input, metadata, anchor, sequence and Data Loader preview/approval checks. The owning contract is Backend Task-Order Contract in ora_dependency_readiness.md.

- Developer instruction received 11 November 2026 (ProcessTasks task sequence): after the requested task additions have been sequenced, populate taskSequence with integer values in the same final order starting at 1: first line 1, second line 2, and so on. Preserve unrelated instructions and the separate ProcessTaskKey contract.

- Developer request received 6 November 2026: fix the connection-lookup blocker and proceed with the confirmed Compile Formula -> Calculate Payroll -> End Flow insertion. Authoring decision for that request: add the scoped single-addition route in ora_design_enforcement.md; retain ProcessTasks metadata validation and separate Data Loader approval.

- Developer instruction received 6 November 2026 (mandatory anchor pipeline): resolve parentNodeName and childNodeName before workbook population; copy them exactly and reject blank captured anchors before approval. New flows use planned Start Flow and End Flow boundaries. Preserve explicit topology, verified existing-flow rules, and Data Loader approval.

- Developer instruction received 5 November 2026 (missing insertion anchors): when the complete selected existing flow contains only its Start and End tasks, automatically use those verified boundaries for omitted insertion anchors without asking the user. If other tasks exist, request the missing From and/or To tasks. This narrow exception supersedes conflicting no-implicit-anchor requirements only; preserve explicit relationships, hierarchy/planner checks and core approval.

- Developer instruction received 5 November 2026 (name-based task additions and common ZIP): all requested task additions use ProcessTasks; populate its metadata-defined flow-name attribute with the exact prompt flow name, without deriving or populating baseFlowId/FlowId for the addition DAT. Package every DAT prepared for the same requested load in one ZIP through core.data-loader. This supersedes conflicting task-creation routing and numeric parent-ID DAT rules only; other component IDs, maintenance/deletion routes and core approval remain unchanged.

- Developer instruction received 5 November 2026 (revised UPDATE/DELETE schema): preserve existing CREATE behavior and temporary IDs; retrieve existing identities/mandatory values; route existing FlowTask UPDATE through ProcessFlows, additions through ProcessTasks and deletions through DeleteFlowTask; enforce the supplied component schema and conditional LDG context. The supplied schema required lists govern UPDATE/DELETE even where illustrative examples omit fields. This instruction supersedes conflicting earlier update routing, broad creation defaults and operation rules only.

- Developer instruction received 1 November 2026: for tasks already added to a flow, select DeleteFlowTask, derive required attributes through documented endpoints, retain the existing conditional legislativeDataGroupId query, and prepare DAT through core.data-loader. Use top-level BaseFlowId and LegislativeDataGroupId from the expanded flow response and match the requested existing task by FlowTaskName for baseFlowTaskId; preserve unrelated instructions.

- Developer instruction received 30 October 2026 supersedes conflicting existing-flow task-addition rules only: retrieve the complete current hierarchy, require From and To for each addition, interpret before/after in sentence context, and use the deterministic task-local flow-task planner for ordered name-based lines. Baseline-first and branch order are preferences subordinate to dependencies. Keep ProcessTasks, exact names, flow/LDG/base-task ID resolution, unrelated task instructions and core Data Loader approval controls. Earlier prepared records are not proof of creation.




- Developer instruction received 29 October 2026: register ProcessTasks alongside ProcessFlows and use ProcessTasks to add or update a flow task on an existing flow; preserve all other operation routes.

- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/payroll-flow-patterns.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-components.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-parameters.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/positive-number-validation-for-check-numbers.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-submission-support-for-ucm-file-upload.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/sequencing-rules-for-flows-and-locked-tasks.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/traslate-payroll-flow-names.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/considerations-to-create-a-flow-pattern.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/examples-of-editing-flow-patterns.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/examples-of-adding-a-new-parameter-to-a-payroll-flow.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/considerations-to-configure-flow-connectors.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/examples-of-flow-pattern-connectors-and-rules.html
- https://docs.oracle.com/en/cloud/saas/human-resources/faupf/options-to-link-flows.html
- https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-flow-patterns.html
- Developer instruction received 28 October 2026: include business-object operations only for the user's requested create, update, or delete targets and omit empty child objects from payloads and DAT files.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm supported operation | Preserve existing CREATE/copy behavior and validate maintenance through Existing-Record Mutation Contract, including component-specific UPDATE/DELETE support and existing-task routes |
| 2 | Resolve writable metadata | Select ProcessTasks for additions to existing flows, DeleteFlowTask for existing-task deletion, and ProcessFlows for existing FlowTask UPDATE and other supported components; retrieve current metadata and key fields for the exact operation |
| 3 | Validate composition | Confirm requested tasks and supported composition choices. All task additions use ProcessTasks; preserve the existing-flow planner rules and verify new-parent name binding when a flow is created in the same requested ZIP |
| 4 | Validate parameter design | Confirm display, format, usage, and any supplied binding, basis, basis value, lookup, and value-set behavior |
| 5 | Validate connectors and security | Confirm connector semantics, exact connected flows, LDG scope, and access |
| 6 | Build Data Loader preview | Pass all DAT sources selected for the requested load to one core.data-loader session for a common ZIP, complete validation and one normal approval gate before import |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing-flow task additions omit a From or To task | Error | resolve_existing_flow_task_insertion_context | Missing Insertion Anchor Policy cannot establish both unique anchors, or an automatic choice violates that policy | Apply the policy below before normalized planner input; preserve explicit user relationships and require clarification when additional existing tasks make anchors unspecified | Yes; resolve the hierarchy and only the missing anchors |
| Minimum-release eligibility is checked by PFP.CHECK_RELEASE | Error | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at PFP.RETURN_ISSUES before task input validation, pattern reads, ProcessFlows metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |
| Any setup mutation is requested | Error | inspect_payroll_flow_setup_metadata | A direct REST setup write, hand-authored payload, or non-Data Loader route is proposed | Use core.data-loader with the selected ProcessFlows, ProcessTasks or DeleteFlowTask object and current generated metadata; select only the object required for each requested operation | Yes |
| A payload or DAT is prepared for requested object operations | Error | inspect_payroll_flow_setup_metadata | Preparation expands the user's request into an unrequested Flow, FlowParameter, FlowTask, FlowTaskParameter or FlowChecklist mutation, or adds an empty child merely because it appears in the template | Enforce the object-operation and empty-object validation contract in ora_input_validation.md. A flow-only request contains only the Flow business operation; a child-only request uses verified parent references without an unrequested parent mutation. Keep required transport structure and all existing metadata, operation-support and approval gates; this rule does not enable an otherwise unsupported delete route | Yes |
| An existing flow task is maintained | Error | inspect_payroll_flow_setup_metadata | The operation selects the wrong loader object, applies a temporary creation ID to an existing target or mutates an unrequested parent | Apply Operation Routing in ora_input_validation.md: ProcessTasks additions, ProcessFlows FlowTask UPDATE, DeleteFlowTask deletion. Preserve the existing planner; every task addition now follows ProcessTasks and the name-binding contract | Yes |
| A task is added to a flow | Error | inspect_payroll_flow_setup_metadata | The addition bypasses ProcessTasks, substitutes a numeric flow ID or derived base name for the exact prompt flow name, or invents a name attribute absent from the registered contract | Enforce Task Addition Flow Name and Common ZIP Contract in ora_input_validation.md; preserve existing hierarchy/planner checks as applicable and do not mutate an unrequested parent | Yes |
| Multiple tasks are added to an existing flow | Error | inspect_payroll_flow_setup_metadata | The artifact bypasses the local planner, consumes invalid or incomplete planned lines, changes its ordered lines, omits requested tasks or fails the owning taskSequence validation | Require the planner handoff and Backend Task-Order Contract in ora_dependency_readiness.md; use one operation record per returned line in one ProcessTasks artifact. Capability-only legacy readiness warnings do not block under that contract and require no user confirmation. Core Data Loader validation, preview and approval remain mandatory | Yes |
| A delivered pattern is selected | Error | find_payroll_flow_pattern_by_exact_name | The request edits the delivered pattern in place | Copy and rename the delivered pattern, then modify the user-defined copy | Yes |
| A flow composition is prepared | Error | inspect_payroll_flow_setup_metadata | A requested task or composition attribute is unsupported by current selected-object metadata, or an existing-flow addition has neither a valid planner result nor an eligible scoped single-addition line | Correct unsupported composition; use the planner contract for existing-flow additions and use ProcessTasks for requested tasks and preserve other new-flow composition rules | Yes |
| Process after Error is enabled | Error |  | The continuation is not an explicit business decision or bypasses a required manual checkpoint | Disable it or document the intended continuation and recovery behavior | Yes |
| Tasks use results of earlier payroll processing | Error |  | The sequence ignores documented locks or permits corrective action while a downstream task holds a lock | Reorder or roll back the locking process according to the documented payroll flow | Yes |
| A parameter depends on another parameter | Error | inspect_payroll_flow_setup_metadata | A supplied basis or basis value references an absent source | Correct the supplied binding and validate it against current metadata; do not require Parameter Basis or Basis Value when absent | Yes |
| Check-number parameters are configured | Error |  | Start or End Check Number isn't Positive Number format or accepts non-whole-number content | Use Positive Number format and reject decimals, letters, special characters, and comma separators | Yes |
| UCM display format is configured | Error |  | The flow isn't an upload flow or the parameter isn't intended to carry the generated UCM Content ID | Restrict UCM format to data-upload flows and map the generated content ID | Yes |
| Connected flows are configured | Error | find_payroll_flow_pattern_by_exact_name | Connector Status is Parameters Only, a connected pattern is unresolved, same-LDG rules fail, or required security is absent | Use Task Flow and verified accessible connector names | Yes |
| A Flow record is prepared | Error | resolve_connector_status | Connector context is invalid or required maintenance values were defaulted rather than retrieved | CREATE retains its existing connector/flag rules. On UPDATE/DELETE require the schema-required existing ConnectorStatusRaw, FlowName and DefaultFlowFlag; validate an explicit supported change and preserve unmodified values. No creation defaults apply to maintenance | Yes |
| A flow is linked during submission | Error |  | Pattern-level connector behavior is incorrectly modeled as a submission-time linked flow, or two in-progress flows are combined | Keep reusable connector rules on the pattern; link only supported completed or insertable flows during submission | Yes |
| Translated names are required | Error |  | Translation is attempted before migration or a user-defined flow lacks needed installed-language translations | Migrate first, then translate the flow name and optional description in the destination | Yes |
| A new task parameter was delivered after a user-defined pattern was created | Error |  | The parameter is assumed to appear automatically | Remove and re-add the affected task or create a fresh copy of the delivered pattern, then restore sequence and parameter design | Yes |
| An import artifact is prepared | Error | inspect_payroll_flow_setup_metadata | Any column, key, type, requiredness, association, or operation support is inferred from UI wording or public read-side REST attributes | Map only current registered metadata for the selected ProcessFlows, ProcessTasks or DeleteFlowTask business object | Yes |
| ProcessTasks task-addition data is prepared or captured | Error | inspect_payroll_flow_setup_metadata | The post-sequencing taskSequence assignment or Prepared and captured ProcessTasks.taskSequence validation has not passed for the current ordered addition list | Apply the owning assignment in ora_defaulting_rules.md after sequencing and before source population, then enforce the owning validation in ora_input_validation.md before preview or approval. Preserve existing anchors, task topology, ProcessTaskKey values and maintenance routes | Yes; correct the source and revalidate; captured data requires a fresh session |
| A task already added to a flow is selected for deletion | Error | resolve_existing_flow_task_deletion_context | Existing flow or task identity is unresolved, metadata does not support the selected deletion, or the artifact removes an unrequested task or parent flow | Select DeleteFlowTask and satisfy the deletion validation and dependency contracts. Preserve unrelated tasks and the parent flow; use core.data-loader preparation, preview and approval | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |
| inspect_payroll_flow_setup_metadata | Every mapping, preview, create, copy, or update | Current supported columns, key fields, types, lengths, requiredness, operation support, and parent-child associations | ora_reference_lookups.md |
| resolve_existing_flow_task_insertion_context | Plan additions to an existing flow | Exact prompt flow name, verified scope and complete existing hierarchy; flow IDs are read-path context only, not DAT bindings | ora_reference_lookups.md |
| resolve_connector_status | CREATE or an explicitly requested connector display-value change; other maintenance uses the verified existing connector context | Valid connector code and meaning for creation/change; do not request a new value for an unchanged field | ora_reference_lookups.md |
| find_payroll_flow_pattern_by_exact_name | Existing-pattern update, delivered-pattern copy, reuse comparison, or connector selection | Exact current business identity, LDG context, status, base-flow context, and connector context | ora_reference_lookups.md |
| find_payroll_flow_pattern_by_id | Complete current parent and parameter comparison | Current parent and flowParameters children | ora_reference_lookups.md |
| list_payroll_flow_patterns_by_ldg | LDG-scoped selection or connector design | Complete authorized pattern choices for the LDG | ora_reference_lookups.md |
| resolve_existing_flow_task_deletion_context | Delete tasks already added to a flow | Verified deletion identities and required-attribute readiness | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PFP.CHECK_RELEASE | decision | 2 | design_enforcement | supported->PFP.VALIDATE_INPUT;unsupported->PFP.RETURN_ISSUES;blocked->PFP.RETURN_ISSUES | PFP.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later pattern design rules |
| PFP.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->PFP.EXECUTION_GATE;blocked->PFP.HANDLE_ERROR | PFP.APPLY_DEFAULTS | stop | Before a ProcessFlows or ProcessTasks Data Loader artifact is treated as ready; require object-operation and empty-object validation. For task additions require the valid ordered plan under Backend Task-Order Contract in ora_dependency_readiness.md or the scoped single-addition line under Single Addition with Confirmed Existing Anchors, exact returned node names and one operation record per requested task; no ID-based staging; enforce Existing-Record Mutation Contract without applying CREATE-only defaults to UPDATE/DELETE; require ProcessTasks exact flow-name addition binding and one ZIP for the selected DAT set; verify automatic anchor selection and required clarification follow Missing Insertion Anchor Policy; reject blank or mismatched captured task anchors against the ordered plan under Mandatory Anchor Pipeline before approval; require passed Prepared and captured ProcessTasks.taskSequence validation for the current final addition-line order before preview or approval |

## Minimum Release Enforcement Source

- Developer instruction: Payroll Flow Patterns must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the task.

## Existing-Record Mutation Design Gate

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any existing ProcessFlows component is updated or deleted | Error | resolve_existing_process_flow_component | Target/baseline is unresolved, a required value is fabricated or replaced with a creation default, or optional unrelated data is added | Enforce Existing-Record Mutation Contract in ora_input_validation.md. Retrieve existing mandatory values, change only explicitly requested supported fields, preserve required parameter dependencies and reject partial/unrequested records | Yes; resolve the exact existing data and revalidate |
| A supplied application field or operation is absent from the selected loader schema | Error | inspect_payroll_flow_setup_metadata | Application-schema and full UCM template/attribute metadata cannot be reconciled | Report the exact component/field/operation discrepancy. Do not silently rename ConnectorStatusRaw, remove mandatory values, substitute another loader route or execute direct REST setup writes | Yes; obtain a supported mapping or corrected contract |

## Common ZIP Design Gate

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| DATs are prepared for one requested load | Error | inspect_payroll_flow_setup_metadata | A requested DAT is omitted, placed in a separate ZIP/load without an explicit changed request, invalid under its own contract, or merged with unrelated business-object columns | Apply Task Addition Flow Name and Common ZIP Contract in ora_input_validation.md and let core.data-loader validate the full selected source set before one common preview/approval. A common ZIP does not establish ordering or atomicity | Yes; correct the selected member set and obtain a fresh loader preview |

## Missing Insertion Anchor Policy

Source: developer instruction dated 5 November 2026. This section owns the narrow exception to earlier no-implicit-anchor rules for existing flows.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A prompt omits one or both insertion anchors | Error | resolve_existing_flow_task_insertion_context | The complete current hierarchy and unique actual Start/End task roles are not verified | Retrieve all existing tasks and connections, including all pages and nested collections, before deciding. Do not infer an empty flow from a partial response or task array order | Yes; complete the declared lookup |
| The verified existing flow contains exactly two task instances: its unique Start and unique End task, with no other tasks | Error |  | Automatic selection overwrites an explicit valid anchor, uses hardcoded boundary labels, or invents task ordering | Fill an omitted From with the actual Start task name and an omitted To with the actual End task name. Proceed without asking for those anchors. For one requested task, use a baseline path Start -> new task -> End. For multiple additions preserve explicitly requested sequence/parallel relationships; clarify ambiguous topology rather than inventing it | Yes; normalize anchors and run the existing planner |
| Any task besides the Start and End tasks already exists, and the prompt omits an insertion anchor | Error |  | Preparation guesses a missing From or To, or silently selects the flow boundaries | Ask the user for each missing From and/or To task. If both are absent, ask for both. Keep any explicit valid supplied anchor and do not ask again when both are already specified | Yes; obtain missing task names and revalidate |
| Explicit anchors are supplied or a boundary identity is ambiguous | Error |  | The policy is used to replace explicit intent or bypass duplicate, missing-reference, self-link or cycle validation | Validate every supplied anchor normally. Missing, ambiguous or invalid references require clarification; the boundary-only exception does not override explicit relationships or other planner checks | Yes; resolve the exact task instances |

This policy supplies normalized planning inputs only. It does not authorize a new flow, modify unrelated branches, bypass ProcessTasks routing or its POST/name-binding contract, prove backend processing behavior, or bypass Data Loader preview and approval.

## Mandatory Anchor Pipeline

Source: developer instruction dated 6 November 2026. This extends the existing-flow policy to tasks created with a new flow and supersedes optional or blank new-flow anchor handling.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any task addition is prepared | Error |  | Workbook population starts before every task has an ordered line with two nonblank anchors | Resolve explicit user relationships first. For existing flows apply Missing Insertion Anchor Policy after complete hierarchy retrieval. Require complete task/parentNodeName/childNodeName lines before workbook population | Yes; complete the plan first |
| A new flow and tasks are created in the same load | Error |  | Outer anchors are absent or a nonexistent flow is falsely represented as a retrieved hierarchy | Use the documented backend names Start Flow and End Flow as planned outer boundaries. For one task produce Start Flow -> task -> End Flow without another boundary question. These are planned backend-generated anchors, not extra task creations or proof that the flow exists. Preserve same-load dependency/name-resolution checks | Yes; normalize the new-flow boundary plan |
| Multiple tasks accompany a new flow | Error |  | Preparation invents sequence/parallel intent or returns an incomplete task line | Preserve requested sequence and branches; order prerequisites first and return both anchor names on every line using available tasks and documented nearest-downstream-anchor behavior. Clarify ambiguous ordering. Do not assign the outer Start as every sequential task's parent | Yes; obtain an unambiguous complete plan |
| Workbook rows are populated | Error |  | Planned anchors are dropped, renamed, recomputed or left blank because metadata marks them optional | Copy each planned parentNodeName and childNodeName directly into its corresponding column, preserving line order, exact flow-name binding and POST transport | Yes; correct sources before validation |
| Captured loader task records are evaluated before approval | Error |  | Planned and captured task anchors in ora_input_validation.md fails, or a requested addition is missing | Compare every captured addition with its ordered plan. Reject blank or mismatched names even after schema validation passes. Use captured records without rereading workbooks; cancel and revalidate corrected sources rather than repairing captured rows | Yes; obtain a fresh preview and approval |

The existing Python planner's existingHierarchy interface remains scoped to existing flows. Do not misrepresent planned new-flow boundaries as live existing tasks to satisfy it. New-flow planning uses the explicit boundary and relationship contract above and must return the same complete ordered task/anchor lines; an unavailable supported planning path blocks preparation rather than permitting blanks. Normal loader approval remains required.

## Single Addition with Confirmed Existing Anchors

This scoped route supersedes the complete-connection-graph and Python-planner prerequisites only for one new task whose two existing anchors are explicitly supplied or confirmed by the user. Other existing-flow additions retain the full graph/planner requirements. Backend connection changes remain owned by ProcessTasks.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| One new task has two explicitly confirmed existing anchors | Error | resolve_existing_flow_task_insertion_context | Selected flow or LDG is ambiguous; the complete returned task inventory is unavailable; either anchor is missing, duplicated or belongs to another flow; the new task name already exists; anchors are identical; parent is End or child is Start; or the requested line contains a self-link | Verify exact task names and Start/End roles from the declared task-inventory response. Use the confirmed parent -> new task -> child as one ordered addition line. Do not require or invent existing edges, assert existing adjacency or claim full-graph cycle validation. A graph-dependent request, ambiguous task inventory or multiple additions uses the full planner route and remains blocked without a supported connection contract | Yes; resolve identities or use the full graph route |
| A single confirmed-anchor addition is ready for source population | Error | inspect_payroll_flow_setup_metadata | Source differs from the confirmed ordered line, omits either anchor or local key, uses numeric parent-flow binding, adds unrequested records or bypasses approval | Populate only the exact ProcessTasks flow name, base task, scoped LDG, local key, POST transport and verbatim confirmed anchor names supported by current metadata. Validate captured records and obtain normal Data Loader preview approval | Yes; correct and revalidate |
