# Payroll Flow Patterns Defaulting Rules

## Source Basis

- Developer instruction received 11 November 2026 (ProcessTasks task sequence): after the requested task additions have been sequenced, populate taskSequence with integer values in the same final order starting at 1: first line 1, second line 2, and so on. Preserve unrelated instructions and the separate ProcessTaskKey contract.

- Developer instruction received 6 November 2026 (ProcessTasks source key): always populate ProcessTaskKey with a nonblank value unique within the load. This is a local source-record key for ProcessTasks, not a Fusion task identifier; optional metadata requiredness does not permit leaving it blank. Preserve unrelated object contracts and loader approval.

- Developer instruction received 6 November 2026 (mandatory anchor pipeline): resolve parentNodeName and childNodeName before workbook population; copy them exactly and reject blank captured anchors before approval. New flows use planned Start Flow and End Flow boundaries. Preserve explicit topology, verified existing-flow rules, and Data Loader approval.

- Developer instruction received 5 November 2026 (missing insertion anchors): when the complete selected existing flow contains only its Start and End tasks, automatically use those verified boundaries for omitted insertion anchors without asking the user. If other tasks exist, request the missing From and/or To tasks. This narrow exception supersedes conflicting no-implicit-anchor requirements only; preserve explicit relationships, hierarchy/planner checks and core approval.

- Developer instruction received 5 November 2026 (DAT transport action): every Payroll Flow Patterns object uses RestAction POST when preparing DAT, including CREATE, UPDATE and DELETE business operations. This task-specific instruction supersedes generic PATCH/DELETE transport inference only; preserve operation routing, OPERATION values, HDL record directives and core approval controls.

- Developer instruction received 5 November 2026 (name-based task additions and common ZIP): all requested task additions use ProcessTasks; populate its metadata-defined flow-name attribute with the exact prompt flow name, without deriving or populating baseFlowId/FlowId for the addition DAT. Package every DAT prepared for the same requested load in one ZIP through core.data-loader. This supersedes conflicting task-creation routing and numeric parent-ID DAT rules only; other component IDs, maintenance/deletion routes and core approval remain unchanged.

- Developer instruction received 5 November 2026 (revised UPDATE/DELETE schema): preserve existing CREATE behavior and temporary IDs; retrieve existing identities/mandatory values; route existing FlowTask UPDATE through ProcessFlows, additions through ProcessTasks and deletions through DeleteFlowTask; enforce the supplied component schema and conditional LDG context. The supplied schema required lists govern UPDATE/DELETE even where illustrative examples omit fields. This instruction supersedes conflicting earlier update routing, broad creation defaults and operation rules only.

- Developer instruction received 30 October 2026 supersedes conflicting existing-flow task-addition rules only: retrieve the complete current hierarchy, require From and To for each addition, interpret before/after in sentence context, and use the deterministic task-local flow-task planner for ordered name-based lines. Baseline-first and branch order are preferences subordinate to dependencies. Keep ProcessTasks, exact names, flow/LDG/base-task ID resolution, unrelated task instructions and core Data Loader approval controls. Earlier prepared records are not proof of creation.



- Developer instruction received 29 October 2026: register ProcessTasks alongside ProcessFlows and use ProcessTasks to add or update a flow task on an existing flow; preserve all other operation routes.

- Oracle Help Center, Flow Pattern Components: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-components.html
- Oracle Help Center, Flow Pattern Parameters: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/flow-pattern-parameters.html
- Oracle Help Center, Considerations to Configure Flow Connectors: https://docs.oracle.com/en/cloud/saas/human-resources/faupf/considerations-to-configure-flow-connectors.html
- Oracle REST API for Oracle Fusion Cloud HCM, Get all flow patterns: https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-flowpatterns-get.html
- Developer-provided FSCR DAT generation workflow received 22 September 2026 defines create-operation constants, temporary identifiers, and object-level defaults for processFlows DAT generation.
- Developer-provided FSCR Payroll Flow Patterns instruction received 25 September 2026 defines Flow Status to DefaultFlowFlag derivation and object-operation values.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ProcessTasks.ProcessTaskKey | Allocate unused positive decimal strings 1, 2, 3 and onward in the final planned record order; one row normally uses 1 | Before workbook population for every ProcessTasks load. Collect all supplied keys first, preserve valid unique supplied values, and skip values already used anywhere in that load when allocating omitted keys. Use one allocation context across all flows and ProcessTasks sources in the same load/ZIP; assign each row once and copy it unchanged into its source/DAT record. A separate load may reuse the sequence; this is not a global identifier or server-side idempotency key | No; preserve valid unique supplied keys, reject supplied duplicates under the owning input rule, and do not ask the user to provide omitted local keys |  |
| ProcessTasks.taskSequence | Integer values 1, 2, 3 and onward in the final sequenced addition-line order | After the requested tasks have been sequenced and before ProcessTasks workbook or source population, assign the first prepared addition line 1, the second 2, and continue through all lines in that ordered task list. A single addition uses 1. Use the final planner order or the existing scoped single-addition route; do not reorder tasks or change sequence/parallel anchors to assign numbers. Confirm the exact taskSequence attribute against current ProcessTasks metadata and retain its supported representation through source capture and DAT conversion | Yes; derive the value from final line position rather than retaining a conflicting supplied sequence. Preserve original input evidence. Do not substitute ProcessTaskKey, a Fusion task ID or a planner helper field; its independent key-allocation rules remain unchanged | inspect_payroll_flow_setup_metadata |
| RestAction | POST | Every Payroll Flow Patterns DAT object and supported business operation, including converted XLSX/CSV sources; fill an unset transport value and validate supplied values through the DAT RestAction transport contract in ora_input_validation.md | No; reject a conflicting supplied value under the owning validation contract rather than silently overriding it |  |
| LDG Required | Yes | A new pattern is prepared and the developer has not explicitly selected global availability; confirm the current ProcessFlows representation before writing | No | inspect_payroll_flow_setup_metadata |
| Connector Name | Flow Pattern name | CREATE only: A connector name is omitted and the pattern participates in connector rules; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | inspect_payroll_flow_setup_metadata |
| Flow Status | Active | CREATE only: Flow Status isn't supplied as business input; do not include it in the Flow payload; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | derive_default_flow_flag |
| Schedule | As soon as possible | CREATE only: No explicit schedule is supplied; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | inspect_payroll_flow_setup_metadata |
| OPERATION | CREATE | A new ProcessFlows Flow or FlowParameter record is created; task additions follow their current ProcessTasks operation and transport metadata instead | No |  |
| OPERATION | UPDATE | Supported existing ProcessFlows Flow, FlowParameter, FlowTask, FlowTaskParameter or FlowChecklist updates under Existing-Record Mutation Contract | No |  |
| OPERATION | DELETE | Supported existing ProcessFlows Flow, FlowParameter or FlowTaskParameter deletion; existing task deletion retains the separate DeleteFlowTask transport contract | No |  |
| ProcessTasks flow-name binding and task/LDG references | Exact prompt flow name in the metadata-defined name field; no numeric parent-flow-ID default or derivation | Every task addition; resolve only task and applicable LDG reference attributes required by ProcessTasks | No; never replace the prompt name with FlowId/baseFlowId or a derived base name | inspect_payroll_flow_setup_metadata |
| ProcessTasks parentNodeName, childNodeName and task order | Resolve under Mandatory Anchor Pipeline and Missing Insertion Anchor Policy in ora_design_enforcement.md; new-flow outer boundaries are Start Flow and End Flow | Every task addition before workbook population; require complete planned lines and preserve explicit sequence/parallel relationships | No; preserve explicit intent and clarify ambiguous ordering or missing anchors in populated existing flows |  |
| Flow.FlowId | 101 | CREATE only: The single Flow record is generated; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |
| FlowTask addition parent binding | Use ProcessTasks prompt flow-name binding, not a ProcessFlows BaseFlowId constant | Every task addition; replaces the old new-flow FlowTask BaseFlowId 101 default only | No | inspect_payroll_flow_setup_metadata |
| FlowParameter.BaseFlowId | 101 | CREATE only: Every FlowParameter record is generated; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |
| FlowTask addition identity | Follow current ProcessTasks metadata; do not allocate ProcessFlows 201-series IDs for additions | Every task addition; replaces the old new-flow task ID allocation only | No | inspect_payroll_flow_setup_metadata |
| FlowParameter.FlowParameterId | Start at 301 and increment by one | CREATE only: FlowParameter records are generated in request order; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |
| Flow.LdgRqdFlag | Y | The user does not supply LdgRqdFlag in a DAT create request | No |  |
| Flow.DefaultFlowFlag | Y | CREATE only: Flow Status is Active and mandatory Connector Status is Parameters Only; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | derive_default_flow_flag |
| Flow.DefaultFlowFlag | N | CREATE only: Flow Status is Active and mandatory Connector Status is Task Flow; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | derive_default_flow_flag |
| Flow.DefaultFlowFlag | H | CREATE only: Flow Status is Hidden; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | derive_default_flow_flag |
| Flow.DefaultFlowFlag | I | CREATE only: Flow Status is Inactive; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No | derive_default_flow_flag |
| Added-task IgnorePreReq | Use only an explicit requested value or a default documented by current ProcessTasks metadata | Task additions now always use ProcessTasks; no ProcessFlows-create default is copied into additions | No | inspect_payroll_flow_setup_metadata |
| Added-task VerifyFlag | Use only an explicit requested value or a default documented by current ProcessTasks metadata | Task additions now always use ProcessTasks; no ProcessFlows-create default is copied into additions | No | inspect_payroll_flow_setup_metadata |
| FlowParameter.ContextParamFlag | N | CREATE only: The user does not supply ContextParamFlag; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |
| FlowParameter.DisplayFlag | Y | CREATE only: The user does not supply DisplayFlag; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |
| FlowParameter.ParamUsageType | INPUT | CREATE only: The user does not supply ParamUsageType; existing-record maintenance preserves verified values under Existing-Record Mutation Contract | No |  |

Do not default mandatory Connector Status, task composition, Process after Error, flow or task parameter values, parameter bindings, owners, notifications, translations, connected flows, or Smart LOV selections. Those values express business behavior and require explicit source-backed input. Parameter Basis and Basis Value remain optional and are not defaulted.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PFP.APPLY_DEFAULTS | step | 40 | apply_default | applied->PFP.ENFORCE_DESIGN;not_applicable->PFP.ENFORCE_DESIGN;blocked->PFP.HANDLE_ERROR | PFP.CHECK_DEPENDENCIES | stop | Apply only documented defaults after required inputs and dependencies are resolved; for task additions assign ProcessTasks.taskSequence after final sequencing and before source population under Standard Defaults |

## Existing-Record Value Preservation

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Required maintenance attributes | No creation default; reuse verified existing values unless explicitly and supportably modified | UPDATE and DELETE under Existing-Record Mutation Contract | No | resolve_existing_process_flow_component |
| Flow.ConnectorStatusRaw | Verified existing connector code; resolve an explicitly requested new display value through resolve_connector_status | Flow UPDATE/DELETE requires ConnectorStatusRaw under the supplied schema | No; do not silently emit ConnectorStatus as an alias or apply CREATE-only encoding | resolve_existing_process_flow_component |
| Existing parameter identities, base names, binding and dependency values | Preserve current required values; do not apply 101/201/301 constants or generate replacement base names | Existing FlowParameter or FlowTaskParameter maintenance | No | resolve_existing_process_flow_component |
