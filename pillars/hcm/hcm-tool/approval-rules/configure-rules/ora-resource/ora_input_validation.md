# Approval Rules Input Validation

## Task Topology Scope and Structure

This contract applies generically to a resolved process whose current task file
uses either recognized single-stage or multi-stage format described below.
The corrected writeTaskFile action contract applies to all approval processes
handled by this skill that use the same deployed action contract and a recognized
task-file format. It is not restricted to the process used for live evidence.
Adding stages to either format is supported by this guidance, including explicit
single-stage to multi-stage conversion. Process names, stage names, participant names,
ruleset names, IDs, counts and business values are parameters, not defaults from
the Change Personal Information example. A live read establishes a structural
example; it does not establish acceptance of a new task-file write or runtime
approval behavior. Stage/participant topology is distinct from the rule-file
IF/THEN approver-builder graph. Rule-condition and approver-builder fields below
apply only when a rule file is also changed.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Task-file write inputs are process-specific parameters | For every approval process, bind processId to its exact resolved identity and build Json from that process's fresh complete task-file baseline. Stage names, participant names, ruleset associations, IDs and property values come from the current request and target response. Do not reuse an example process ID, task document, topology or participant. A prior successful write for the same process is not an input requirement when its action contract and task-file format are compatible | Every task-file create, arrangement or supported property edit across approval processes | |
| Task-file action arguments use the confirmed contract | For writeTaskFile send processId as a String bound to the exactly resolved process, Json (capital J) as the serialized complete task object String, and commitNeededFlag as a JSON Boolean defaulting to true. These exact names/types come from the deployed resource describe. Reject obsolete taskJson/isCommitRequired keys and numeric processId for this action. Do not reuse rule-file rulesJson/isCommitRequired arguments or substitute writeTaskConfiguration | A separately approved writeTaskFile operation is prepared | |
| Requested task scope is complete | Require exact process identity, operation, existing target selectors, new definitions where applicable, requested stage/participant arrangement and requested property changes. Do not require an IF condition or approver-builder fields for a topology-only edit | Stage, participant type, arrangement or property change | read_task_topology_for_process |
| Existing selectors and new definitions are distinct | Existing targets must resolve exactly; new stages and participants must have explicit new names and no collision in the intended graph. When a request includes both roles, validate each according to its role | Add, update or arrange task nodes | read_task_topology_for_process |
| Full task-file envelope is retained | Retain the complete task object. A flat single-stage input has nodeArray/linkArray and false isMultipleStages, observed as a String; a nested multi-stage input has nodesArray/linksArray and true isMultipleStages, observed as a Boolean, with stage-local nodesArray/linksArray. Normalize a recognized flat input only when adding stages requires conversion, using Single-Stage Conversion and Multi-Stage Extension below; preserve unknown content and do not send both old and new graph-key pairs. The result action envelope is not the inner task object. Validate any contract-specified serialized task argument as a JSON string containing this complete object, not a partial patch or doubly encoded object | Task-file candidate preparation | read_task_topology_for_process |
| Graph identity and references are consistent | Require unique node IDs within each graph and unique link IDs across the entire nested task, including outer-stage and every stage-local linksArray. Allocate link IDs from one task-wide sequence rather than restarting per stage; the successful combined correction used distinct numeric String IDs. A retained flat graph requires unique link IDs within its sole linkArray. Require present startNode/endNode endpoints, correct stageName on nested nodes, consistent parent values, reachability from the graph root and no cycle. Each stage may have its own DummyRoot; do not treat those separate roots as one global node. Comma-separated voting parents must identify their incoming graph nodes | Every task topology candidate | read_task_topology_for_process |
| Node fields retain source-backed shape | Retain id, nodeTitle, nodeText, size, shortDesc and applicable parent/stageName fields. New nodes use a compatible observed node shape with every identity and reference rewritten coherently; preserve root, stage and voting wrappers. Do not invent a field from a UI caption or copy sample IDs and names into another process | Adding stages or participants | read_task_topology_for_process |
| New voting nodes use the compatible Voting naming convention | Allocate a new id as Voting followed by an unused positive integer, such as Voting1 or Voting2; these are examples, not fixed IDs. Check the current target task's outer graph and every stage-local graph for collisions and choose an unused name. Set nodeTitle and nodeText to that id and shortDesc to Voting_ followed by that id. A join has no participantType or ruleSetName. Set stageName to its owning stage identity for a stage-local join, or retain the supported outer-graph shape for a stage join. Bind all startNode/endNode references and any successor parent references to the exact chosen id; retain the join's comma-separated incoming parent identities | A new stage or participant voting join is constructed for any compatible approval process | read_task_topology_for_process |
| Participant type and placement are separate inputs | Accept participantType SERIAL, PARALLEL, SINGLE or FYI using the corresponding observed shape. SERIAL/PARALLEL specify a participant's approval behavior; linksArray and parent specify ordering or fan-out between participants. Changing participantType alone does not serialize parallel placement | Participant creation or type/arrangement change | read_task_topology_for_process |
| Ruleset association is explicit | Every participant carries its actual ruleSetName. Do not generate a ruleset name from the participant name or claim that writeTaskFile creates or populates a rule file. Existing rulesets must be validated through the declared scope lookup; an explicitly new ruleset needs a separately supported creation contract | New or reassigned participant | validate_requested_ruleset_and_participant |

## Single-Stage Conversion and Multi-Stage Extension

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Source representation is classified before construction | Accept the observed flat nodeArray/linkArray pair with false isMultipleStages and one stage record marked isStage String true, or the nested nodesArray/linksArray pair with true isMultipleStages and stage-local graphs. Interpret String true/false only for classifying these flags; do not coerce other fields. Do not require the flat flag to already be Boolean or the flat stage to already have stageName. Reject mixed conflicting graph pairs, missing arrays or ambiguous stage ownership | Any stage/participant operation | read_task_topology_for_process |
| Existing flat-stage scope is identifiable | Retain the sole stage record id as its identity when stageName is absent. Separate that record from the flat participant root, participant and voting nodes. Require the flat links to resolve within the participant graph; do not move a stage record into its own participant array or guess ownership when multiple stage records exist | A recognized flat source is converted | read_task_topology_for_process |
| Flat participant graph is preserved inside its original stage | Move the original participant-root, participant and voting records into that original stage's nodesArray and the original flat linkArray into its linksArray. Preserve node IDs, ruleSetName, participantType, parent/link endpoints, ignore flags, other properties and exact types, except the explicit representation normalizations in this section. Add stageName equal to the retained stage identity. For the stage-local DummyRoot keep its id but set nodeTitle, nodeText and shortDesc to DummyRoot_ followed by the owning stage identity. Reallocate only link id values as needed for task-wide uniqueness; do not change graph endpoints or participant names | Single-stage to multi-stage conversion | read_task_topology_for_process |
| Original stage receives the verified nested wrapper | Keep the original stage id, repetition and feature flags and unknown metadata. Set stageName to that retained id, nodeTitle and nodeText to Stage_ followed by that id, attach its preserved local graph, use String true stage-level isMultipleStages and set its outer parent to the task-stage root. Remove the flat-only isStage field. Retain an explicit isIgnoreStage value; when absent on the converted flat stage, add String no as in the successful conversion. Retain other metadata, including shortDesc, unless an explicit requested change applies. Show wrapper, display-label and ignore-field normalization in the preview; never replace the original stage identity or participant identities with source-process examples | Single-stage to multi-stage conversion | read_task_topology_for_process |
| Converted task receives the outer stage graph | Use a collision-free task-stage root in top-level nodesArray, the original stage as its initial stage, and top-level linksArray connecting the root to it. Remove the obsolete top-level nodeArray/linkArray keys after their content has been moved. Set top-level isMultipleStages to Boolean true, preserve every other top-level key, then insert the requested new stages and outer links using their declared serial/parallel placement | Single-stage to multi-stage conversion | read_task_topology_for_process |
| Existing multi-stage structure is extended in place | Start from its complete nodesArray/linksArray and every stage-local graph. Preserve roots, existing stage records, scoped participant roots and voting nodes. Add new stages or participants and rewire only the insertion boundary requested by the user; do not rebuild the task from the example process or flatten/re-wrap it unnecessarily | A nested multi-stage task is extended | read_task_topology_for_process |
| Insertion boundaries are explicit | Identify predecessor, successor and serial/parallel placement at the outer stage graph or inside the selected stage. Serial insertion splits only the selected boundary edge and updates matching parent references; appending after a terminal stage adds its successor edge. Parallel insertion uses the selected common predecessor and source-shaped join. Preserve unrelated successors and branches; ask when multiple possible insertion points remain | Adding stages or participants to either format | read_task_topology_for_process |
| Old and new properties use the same validation contract | Existing targets resolve exactly; new targets are validated against their explicit definitions and collision checks. Apply only requested supported properties to the owning old or new stage/participant node. Preserve other properties, including absence versus null, String versus Boolean and empty values. A property-only edit need not convert an otherwise retained flat layout | Editing old or new stages/participants | read_task_topology_for_process |
| Preservation is verified before approval and after writing | Compare the converted original stage's participant graph to the flat baseline, allowing only the documented container move, added stageName, nested-wrapper and root-label normalization, task-wide link-id reassignment and requested deltas. For a multi-stage baseline compare every unaffected stage/participant subtree and graph endpoint. Retain exact ruleset associations and all unmodified properties and types. Refresh the target baseline before an approved write; if materially changed, stop and prepare a new preview and approval. Compare the full result to the approved candidate after writing; allow array reordering and regenerated link IDs only, while comparing all other content and edge endpoints | Any converted or extended task candidate | read_task_topology_for_process |

This authoring explicitly permits conversion and extension using the two
observed response formats and the confirmed writeTaskFile contract. Conversion
is an intended topology change, not an exploratory execution fallback. The
source examples establish the starting and resulting structure. The combined
wrapper, stage/root-label and globally unique link-ID corrections were then
successfully written and read back for Administer Salary. No runtime transaction
was tested. Fields beyond the declared
property scope still require source-backed definitions. Rule-file creation and
rule contents retain their separate existing contract.

Source: user-requested generalization on 2026-10-19, together with the inspected
Change Photo flat task file and Change Personal Information multi-stage task
file. Those process and stage names are evidence only; conversion uses the
current target's original stage and participant records.

Voting-name evidence, 2026-10-20: a controlled Administer Salary test changed
only the join identity/labels from SerialStage1VotingJoin to Voting1, its
shortDesc to Voting_Voting1 and matching graph references. The action changed
from false to true and the requested parallel topology was verified. This
supports using the complete observed naming convention; it does not isolate
which identity or label field triggered the behavior. The inspected InitStages
implementation recognizes voting nodes through Voting-prefixed markers in
several paths, including a Voting-prefixed shortDesc in nested participant
parsing. Use this construction convention for all processes with the compatible
task writer, resolving names from the current target. Do not reuse Voting1
unconditionally, require an Administer Salary process name, or rename existing
saved nodes during unrelated edits. Percentage acceptance and readback remain
separate verification concerns.

Subsequent execution evidence: on 2026-10-20 UTC, the approved normalized
Administer Salary task returned HTTP 200 with result true. Full task readback
matched the candidate after normalizing array order and generated link IDs.
The existing stage and participant identity, participant properties and ruleset
association were preserved; a serial stage with FYI followed by SINGLE was added.
Earlier candidates without the combined normalizations returned false. The
successful combination does not identify which individual correction was
necessary, prove acceptance of every parallel topology, or establish runtime
approval behavior. Apply the procedure to compatible processes using their own
current identities and metadata, not the evidence process's names or counts.

## Task Stage and Participant Property Types

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Multiple-stage flags retain their distinct types | A retained flat layout preserves its returned false isMultipleStages type. Converting it to the observed nested multi-stage output intentionally uses Boolean true at top level and String true in stage-level isMultipleStages. An existing nested layout keeps those types. Stage isPS7Enabled is a separate String flag; preserve its existing value unless a confirmed target contract or an explicit request requires changing it. Show all representation-required flag changes in the preview | Multi-stage task-file edit | read_task_topology_for_process |
| Ignore-stage value is explicit | isIgnoreStage uses the String yes or no. Preserve IsRepeatingStage, including its capitalization and String value; changing repetition requires its own confirmed semantics | Stage property change | read_task_topology_for_process |
| Ignore-participant value is explicit | ignoreParticipant uses the String yes or no; do not remove the node or its ruleset merely to ignore it | Participant property change | read_task_topology_for_process |
| Parallel participant properties retain their exact shape | The observed PARALLEL participant has String isSharedAttachments, isFirstResponderWins, defaultOutcome, approvalPercentage and rejectPercentage. Empty percentage strings in a read are preserved existing state, not valid defaults for a new percentage-voting policy | PARALLEL participant creation or property change | read_task_topology_for_process |
| Voting join properties retain their own shape | Voting nodes use String isAllConsensusRequired, isSharedAttachments, defaultOutcome, defaultOutcomeType, voteOutcomeAnyPerc, voteOutcomeApprvPerc and voteOutcomeRejectPerc where supported by the source contract. ANY uses voteOutcomeAnyPerc as a JSON String, for example 50; it is distinct from separate APPROVE and REJECT thresholds. Do not substitute participant-level approvalPercentage/rejectPercentage fields, split ANY into two outcome thresholds, or put the relationship default on a participant node | Stage or participant fan-out/join | read_task_topology_for_process |
| Defaulted parallel relationship percentage is serialized explicitly | After applying the eligible default in ora_defaulting_rules.md, include voteOutcomeAnyPerc as String 50 on the new join. In ANY-only mode do not populate APPROVE and REJECT thresholds with 50; keep those unused values empty or absent as required by the supported target contract. Use percentage-mode join flags rather than consensus/all-responder behavior, and retain or resolve the default outcome and its type separately. Preserve explicit alternative policies and existing settings | A new parallel relationship qualifies for the ANY default | |
| Auto-assignment edit is outside current supported scope | Return UNSUPPORTED for this property edit. The inspected task file contains no auto-assignment field and the user explicitly excluded support at this time; do not substitute task-level isAutoClaimEnabled or rule-builder assignment fields | Enable auto assignment requested | read_task_topology_for_process |
| Maximum assignee completion time edit is outside current supported scope | Return UNSUPPORTED for this property edit. The inspected task file contains no assignee-completion-time field and the user explicitly excluded support at this time; do not substitute task-level expirationDurationAtAssignee | Maximum time for assignee to complete requested | read_task_topology_for_process |

Source: user-requested live Change Personal Information readTaskFile inspection
on 2026-10-19. Its three stages demonstrate a stage fan-out/join followed by a
downstream stage, serial participant edges, a participant fan-out/join, and all
four participantType values. Stage and participant IDs and names in that source
are examples only. Auto-assignment and assignee-completion-time fields were absent.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Approval policy scope | HCM transaction or BPM workflow task, intended rule priority, and maintenance surface | Return APPROVAL_SCOPE_REQUIRED and stop before rule design | Identify the exact task and maintenance UI | Every Configure Rules request | |
| Rule condition | One or more IF conditions using task-exposed attributes, with AND or OR operators where multiple conditions are used | Return APPROVAL_CONDITION_REQUIRED and stop before configuration | Supply attributes, operators, values, and grouping | Rule requires conditional routing | |
| Payload-attribute condition serialization | Payload attribute path, comparison operator, and literal String or number value | Return APPROVAL_CONDITION_SERIALIZATION_REQUIRED and stop before preview | Serialize lhsOperand as the requested path, lhsOperandId as the verified fully qualified Task.payload identifier mapped to that path, lhsOperandType as Attribute, both always-valid flags as true, and the requested comparison operator. For a String literal, serialize rhsOperandId and rhsOperand as an escaped quoted JSON-string literal; use the fully qualified path in testInCode and the supplied path in testInText | A rule condition compares a payload attribute to a literal value | |
| Right-hand attribute condition serialization | Full left and right attribute paths and identifiers, compatible attribute data types, and comparison operator | Return APPROVAL_CONDITION_SERIALIZATION_REQUIRED and stop before preview | Apply Right-Hand Attribute Serialization below: use Attribute operand types on both sides, false constant flags, an unquoted right display path, its Task.payload identifier, and fully qualified paths in testInCode. Confirm both paths belong to the resolved task; do not treat arbitrary nonliteral expressions as attributes | A rule compares a payload attribute with another attribute | |
| Complex Boolean condition | Explicit requested grouping, supported comparisons, verified operand identifiers and categories, and a complete condition tree | Return APPROVAL_CONDITION_SERIALIZATION_REQUIRED before preview when the tree or operands are incomplete | Apply Generic Complex Condition Serialization below; use group nodes, parent references, and links, not a flat leaf list with only connective strings | A new or existing rule combines multiple comparisons with AND/OR | |
| Date-attribute/date-constant comparison | Resolved task date attribute, valid YYYY-MM-DD calendar date, supported relational operator, and function operand representation | Return APPROVAL_DATE_CONDITION_REQUIRED before preview when the attribute, calendar date, or function contract is unresolved | Apply the successful direct-date write contract below: readable date attribute compared with an unquoted ISO date in ruleString, verified Attribute/Calendar operand metadata, and no nested function replay | A date comparison is added or changed | |
| Rule metadata | Rule name, active or inactive status, priority, and an always-valid or primitive or payload-attribute condition | Return APPROVAL_RULE_METADATA_REQUIRED and stop before configuration | Supply the status, priority, and complete condition choice | Every rule | |
| Participant and action | At least one approver or FYI participant type and one action | Return APPROVAL_PARTICIPANT_REQUIRED and stop before configuration | Select the participant type and action | Every rule | |
| Advanced rule definition | BPM Worklist task, collection pattern, and matching requirement | Return ADVANCED_RULE_DEFINITION_REQUIRED and stop before Advanced Mode configuration | Supply collection object, simple tests, grouping, and match choice | Advanced Mode is selected | |
| Parallel vote definition | First Responder Wins, or approval percentage, rejection percentage, and default outcome | Return PARALLEL_VOTE_DEFINITION_REQUIRED and stop before parallel configuration | Select one voting method and required vote-outcome values | Participant type is Parallel | |
| Rule-file graph | A complete finalJsonResponse object for the exact ruleset, one shared IF node, one or more unique RULE nodes, and for every RULE its linked condition, THEN, and participant nodes | Return APPROVAL_RULE_GRAPH_REQUIRED and stop before preview | Supply the complete candidate rule-file JSON; compare all graph-node and condition-node IDs with the fresh baseline and all new branches, preserve source-generated routing wrappers exactly, and retain a distinct subgraph for every rule | A live Approval Rules write is requested | |
| Position Hierarchy serialization | PosListBuilder participant with documented action, hierarchy, starting position, minimum job level, top position, include, compatibility, dimension, and graph-path fields | Return APPROVAL_POSITION_SERIALIZATION_REQUIRED and stop before preview | Use the exported PosListBuilder contract and populate hierarchy and positions only from declared lookups | A Position Hierarchy participant is included in a live Approval Rules write | find_position_hierarchies |
| Management Hierarchy serialization | SupListBuilder participant with documented action, tree, manager type, approval chain, user, up-to approver, start, level, top approver, response, assignment, compatibility, and graph-path fields | Return APPROVAL_MANAGEMENT_HIERARCHY_SERIALIZATION_REQUIRED and stop before preview | Use the exported SupListBuilder contract. Unless overridden, use Task.payload.transactionApprovalRequest.Requestor for approval chain, user approver, up-to approver, and user tree; serialize Employee start as User, Manager start as Requestor's Manager, and Second level Manager start as Second level Manager | A Management Hierarchy participant is included in a live Approval Rules write | find_supervisor_types |
| Job-Level-Based Line Manager Hierarchy serialization | JobListBuilder participant with documented action, approval-chain, up-to-approver, start, minimum-job-level, top-approver, include-approvers, user-tree, compatibility, dimension, and graph-path fields | Return APPROVAL_JOB_HIERARCHY_SERIALIZATION_REQUIRED and stop before preview | Use the exported JobListBuilder contract and declared lookups; unless overridden use Requestor for approval-chain, up-to-approver, and user tree, and Manager for top approver | A Job-Level-Based Line Manager Hierarchy participant is included in a live Approval Rules write | find_supervisor_types |
| Representative serialization | ResListBuilder participant with documented Representative fields and approverType PER_RESPONSIBILITY_TYPES | Return APPROVAL_REPRESENTATIVE_SERIALIZATION_REQUIRED and stop before preview | Use the exported Representative contract and populate the selected type from the lookup | A Representative participant is included in a live Approval Rules write | find_representative_types |
| Application Role serialization | ResListBuilder PARTICIPANT with nodeText Application Role, approverType APPROLE, resListBuilderAutoAction as the String null, resListBuilderActionType, resListBuilderApplicationRoles, resListBuilderApprovalCompatible, and graph paths | Return APPROVAL_APPLICATION_ROLE_SERIALIZATION_REQUIRED and stop before preview | Use an environment-generated Application Role node as the field template; populate resListBuilderApplicationRoles with one exact code returned by find_application_roles. Retain the source node's dimensionId presence or omission and link a nonterminal role to the next participant with a unique end-edge path | An Application Role participant is included in a live Approval Rules write | find_application_roles |
| Approval Group serialization | PARTICIPANT node with nodeText Approval Groups, listBuilderType ApprovalGroupListBuilder, no dimensionId field, approverType ApprovalGroup, ApprovalGroupListBuilderallowEmpty as the String true, ApprovalGroupListBuilderActionType Approval Required, ApprovalGroupListBuilderGroup set to one exact selected approval-group name, and graph paths | Return APPROVAL_APPROVAL_GROUP_SERIALIZATION_REQUIRED and stop before preview | Serialize every Approval Group participant with the UI-authored ApprovalGroupListBuilder shape. Omit dimensionId; serialize ApprovalGroupListBuilderallowEmpty as the JSON String true, not a Boolean. Obtain ApprovalGroupListBuilderGroup from find_approval_groups for the target process; do not copy the sample group name. When another participant follows, add one unique end-edge path to that in-ruleset participant; otherwise retain the empty terminal paths shape from the fresh baseline | An Approval Group participant is included in a live Approval Rules write | find_approval_groups |
| Multi-participant serialization | Complete finalJsonResponse graph with source-backed participant nodes linked in the selected sequence through explicit paths with unique IDs and in-ruleset targets | Return APPROVAL_MULTI_PARTICIPANT_SERIALIZATION_REQUIRED and stop before preview | Combine only documented builder shapes and retain all source-backed fields and paths | More than one participant is included in a live Approval Rules write | |
| Live write request | Exact process name, environment label, complete candidate rules JSON file, and requested commit | Return APPROVAL_WRITE_INPUT_REQUIRED and stop before preview | Supply one complete candidate JSON document and target environment label | A live Approval Rules write is requested | |
| Serialized rule-file action input | Exact processId, rulesJson as one serialized complete rule-file string, and isCommitRequired true | Return APPROVAL_RULES_JSON_SERIALIZATION_REQUIRED and stop before preview | Serialize the complete approved finalJsonResponse document; do not submit an object, partial patch, unescaped nested JSON, or stale candidate | A writeRulesFile custom-action request is prepared | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Approval process identity is exact | Continue only after one exact process, ruleset, and current rule file are resolved | Every request | find_approval_process_by_exact_name |
| Rule priorities are intentionally ordered | Continue only after priorities are reviewed; equal priorities have undefined sequential evaluation order | Multiple rules apply to the same task | |
| Rule status and condition type are explicit | Continue only after the rule is active or inactive and either always valid or based on complete primitive or payload conditions | Every rule | |
| IF conditions use complete AND or OR logic | Continue to participant design | Multiple IF conditions are supplied | |
| Null handling is included where payload attributes can be null | Continue to participant design | The supported Change Personal Information task has a nullable condition | |
| Advanced rule defines patterns and tests before Then | Continue to participant design | Advanced Mode is selected | |
| Live write candidate contains exactly the resolved ruleset | Continue only after candidate JSON has one finalJsonResponse entry matching the fresh resolved ruleset | A live Approval Rules write is requested | |
| Rule-file graph is complete | Continue only after shared IF links to every RULE, every rule has unique ID, position, ruleName, conditionName, linked condition, THEN, and participant nodes, all path targets exist, and source-generated routing wrappers are unchanged | A live Approval Rules write is requested | |
| Payload-attribute condition uses the supplied serialization contract | Continue only after the payload path, Task.payload identifier, Attribute type, flags, quoted String or numeric literal, expression text, and requested operator are complete | A rule condition compares a payload attribute to a literal value | |
| Right-hand attribute uses the attribute-operand contract | Continue only when rhsOperand is an unquoted attribute path, rhsOperandId is its qualified Task.payload identifier, rhsOperandType is Attribute, rhsConstant is false, both operand data types support the selected comparison, and all expression fields agree | A rule compares an attribute with another attribute | |
| Constant-first date input is normalized consistently | Continue only when the serialized direct-date leaf places the attribute on the left and Calendar constant on the right, uses the policy-mapped operator, preserves the same date boundary and Boolean location, and agrees across ruleString, conditionString where applicable, operand metadata, testInText, and testInCode | A date constant appears left of a task date attribute in the input | |
| Date comparison uses the direct-date write contract | Continue only after the date attribute mapping and calendar date are confirmed, direct-date ruleString agrees with the typed operands, rhs is XMLGregorianCalendar with rhsConstant false and a Calendar date ID, and expression/tree grouping is consistent; distinguish submitted dateType from read normalization | A date-attribute/date-constant comparison is prepared | |
| Complex condition graph is complete | Continue only after one root, unique IDs, parent/link agreement, acyclic connected structure, supported typed leaves, and semantic agreement between requested grouping, ruleString, root token, and tree are verified | A grouped condition is added or changed | |
| Multiple rules use the exported serialized graph | Continue only after shared IF paths target each distinct RULE and every rule retains independent condition data and a local THEN and participant branch | More than one rule is included in the resolved ruleset | |
| Single and multiple participant shapes are preserved | A single participant may terminate its path. Multiple participants must retain linked paths and UI-selected sequence, serial, parallel, or FYI behavior | A live Approval Rules write is requested | |
| Position Hierarchy participant uses the exported serialization contract | Continue only after every documented PosListBuilder field is present, hierarchy and bounds match current lookups, and its path is complete | A Position Hierarchy participant is included in a live Approval Rules write | find_position_hierarchies |
| Management, job-level, and Representative participants use exported serialization contracts | Continue only after every documented participant field and required lookup value is retained | One of these participant types is included in a live Approval Rules write | |
| Application Role participant uses a source-backed serialization contract | Continue only after the selected role code is returned by find_application_roles and the PARTICIPANT node retains the environment-generated ResListBuilder shape: nodeText Application Role, approverType APPROLE, resListBuilderAutoAction as the String null, resListBuilderActionType, resListBuilderApplicationRoles, resListBuilderApprovalCompatible, and explicit paths. Preserve the source node's dimensionId presence or omission | An Application Role participant is included in a live Approval Rules write | find_application_roles |
| Approval Group participant uses the supplied serialization contract | Continue only after nodeText is Approval Groups; type is PARTICIPANT; listBuilderType is ApprovalGroupListBuilder; dimensionId is omitted; approverType is ApprovalGroup; ApprovalGroupListBuilderallowEmpty is the String true rather than Boolean true; the action field retains Approval Required; ApprovalGroupListBuilderGroup is one exact current lookup result; and every nonterminal node has one unique end-edge path to an in-ruleset target | An Approval Group participant is included in a live Approval Rules write | find_approval_groups |
| Multi-participant graph uses source-backed builder nodes | Continue only after every selected participant is a documented builder shape, every path targets a unique in-ruleset node, and sequence matches requested routing | More than one participant is included in a live Approval Rules write | |

## Right-Hand Attribute Serialization

| Field | Attribute-reference value |
|---|---|
| lhsOperand | Supplied left-hand attribute display path |
| lhsOperandId | Fully qualified left-hand Task.payload identifier |
| lhsOperandType | Attribute |
| lhsConstant | false (JSON Boolean) |
| rhsOperand | Supplied right-hand attribute display path, without embedded literal quotes |
| rhsOperandId | Fully qualified right-hand Task.payload identifier |
| rhsOperandType | Attribute |
| rhsConstant | false (JSON Boolean) |
| operator | Requested supported comparison operator |
| testInCode | Comparison using fully qualified identifiers for both attributes |
| testInText | Comparison using the readable paths for both attributes |
| conditionString / ruleString | For a single leaf, expression text; for grouped conditions, conditionString is the root AND/OR token and ruleString is the full parenthesized display expression |

The verified single-comparison example uses `Current Person ContactRelationship.result.firstName != Proposed Person ContactRelationship.result.firstName`, with `Task.payload.` prefixed to both operand identifiers and both operand types set to `Attribute`. This is attribute-to-attribute encoding even when the referenced values are strings. It differs from comparison with a String literal, where the right operand contains escaped literal quotes and is a constant, or with a numeric literal, where the numeric operand contract applies. Missing or incompatible attribute evidence remains blocking. Function calls need their own supported contract. For compound conditions, apply Generic Complex Condition Serialization below.

## Generic Complex Condition Serialization

This contract generalizes the live PeopleProcessRule structure read on 2026-10-15. It covers supported comparison leaves combined recursively with AND/OR; it does not add arbitrary expression languages, functions, or collection-pattern support. Date Comparison Serialization below supplies the verified direct-date write contract and the nested-function parser restriction.

| Element | Required representation |
|---|---|
| Single comparison | rule-level conditionType is EXPRESSION; conditionString is the readable comparison; ruleString retains its expression syntax; one EXPRESSION leaf with no Boolean group is permitted |
| Grouped rule metadata | conditionType and conditionString equal the root group token, AND or OR; ruleString contains the full parenthesized readable expression using AND/OR |
| Condition container | conditionNodeDetails contains the nodesArray and linksArray for the condition tree; keep this separate from outer IF/RULE/THEN/PARTICIPANT paths |
| Group node | Unique id such as AND1 or OR1; nodeText and conditionType equal AND or OR; size is compact; parent is its containing group's ID, or the JSON String undefined for the root |
| Expression leaf | Unique id such as Exp1; conditionType is EXPRESSION; parent is the containing group ID; retain operand, operator, constant, compatibility-helper, and test text/code fields from the source-backed leaf schema |
| Group-to-child link | Unique id; startNode is the parent group ID and endNode is the child group or expression ID. The observed id convention is parent-child |
| Leaf connective | Retain source-backed connective metadata, but do not use it as a substitute for group nodes or links. The live OR group has leaves carrying different connective strings; determine logical membership from the explicit tree, not those strings alone |
| Attribute operand | Operand display field contains its unquoted readable path; operand ID contains its verified internal Task.payload path; operand type is Attribute; corresponding constant flag is false |
| String literal | Operand and operand ID contain the quoted literal value as JSON string data, with quotes escaped in the enclosing JSON; operand type is String and constant flag is true |
| Numeric literal | Use the target-supported numeric operand type and numeric literal representation, not String or Attribute. The verified transactionId > 0 example uses rhsOperand/rhsOperandId as JSON strings 0, rhsOperandType Integer, and rhsConstant true |
| Leaf code/text | testInCode uses internal attribute identifiers and correctly typed literal syntax; testInText uses readable attribute labels and literal syntax. Display aliases and internal paths may differ |
| Action request | rulesJson is the complete serialized rule-file document, not a condition fragment. Retain the declared processId, commit, headers, preview, and verification contract |

### Construction and Validation

1. Parse the user's expression into comparisons and explicit AND/OR groups; preserve parentheses and precedence. For `A AND (B OR C)`, the root is AND with children A and an OR group containing B and C. For `A OR B`, the root is OR with the two comparisons as children. Recurse for deeper supported groups; do not treat parentheses in a literal as operators.
2. Resolve each attribute's task-specific internal identifier and readable label independently. Classify constants explicitly, verify operand data-type/operator compatibility, and retain verified null-handling behavior without silently adding or removing guards.
3. Allocate unique group, expression, and link IDs within the condition. Give each nonroot node exactly one parent and one matching incoming group link. Emit the source-backed group and leaf shapes, preserve known helper fields, and render the full readable ruleString from the same logical tree.
4. Require exactly one root, existing link endpoints, no duplicate IDs or links, no cycles, no unreachable condition nodes, and parent/link agreement. Do not infer topology from nodesArray order or flatten mixed operators into a leaf list. Group tokens at rule level must match the root; the full expression belongs in ruleString.
5. Compare requested logic with the rendered tree structurally, and check Boolean truth-table equivalence across the symbolic comparisons where practical. This checks grouping only; it does not execute Fusion expressions or prove null/type/runtime behavior. Do not silently change A AND (B OR C) into (A AND B) OR C.
6. Preserve the complete outer rule graph and every unrelated rule field. Preview the condition diff and complete immutable write payload. After approval and one write, inspect the action result and read back the saved graph. Compare logical structure and operands rather than requiring identical array order or regenerated node IDs; verify unchanged participants, priority, status, and validity settings.

### Generic Structural Example

For `A AND (B OR C)`, where A, B, and C are typed comparison leaves:

```json
{
  "conditionType": "AND",
  "conditionString": "AND",
  "ruleString": "((A) AND ((B) OR (C)))",
  "conditionNodeDetails": [{
    "nodesArray": [
      {"id":"AND1","nodeText":"AND","size":"compact","parent":"undefined","conditionType":"AND"},
      {"id":"OR1","nodeText":"OR","size":"compact","parent":"AND1","conditionType":"OR"}
    ],
    "linksArray": [
      {"id":"AND1-OR1","startNode":"AND1","endNode":"OR1"},
      {"id":"AND1-Exp1","startNode":"AND1","endNode":"Exp1"},
      {"id":"OR1-Exp2","startNode":"OR1","endNode":"Exp2"},
      {"id":"OR1-Exp3","startNode":"OR1","endNode":"Exp3"}
    ]
  }]
}
```

This is an explanatory skeleton, not a runnable payload: add the complete typed Exp1, Exp2, and Exp3 leaves to nodesArray, with parents AND1, OR1, and OR1 respectively; replace A/B/C with actual comparisons and include the complete outer rule graph. Never submit unresolved placeholders or dangling links.

### Source Evidence and Limits

The live PeopleProcessRule includes one attribute-to-String comparison and two attribute-to-attribute comparisons under an AND root with an OR child. The read also shows lastName display labels without result while internal identifiers retain result; preserve this mapping. Numeric-leaf encoding comes from the separately read and successfully saved transactionId > 0 rule. These observations establish persisted schema examples; generic recursion is the construction method derived from that structure, not a claim that every operator, function, datatype, or runtime outcome has been tested. Do not copy process IDs, attribute labels, or literal business values into another task.

## Date Comparison Serialization

### Generic Applicability and Parameters

Use this contract for any approval process exposed through the selected Approval Rules workflow with compatible date attributes and the supported rule-file action. The successful worked example supplies the shared serialization pattern; its process, rule, attribute, date, and unrelated settings are not runtime defaults. Do not require a successful test for every exact target process before constructing a candidate when the target-specific mapping/type/operator checks pass.

| Parameter | Resolve from | Required use |
|---|---|---|
| process_id / process_name | Current exact-process lookup and any required user selection | Scope all reads, preview, and write to that process |
| ruleset_name / rule_name | Current target ruleset lookup, fresh rule file, and requested new/existing rule selection | Retain the complete selected ruleset; never substitute a worked-example rule |
| date_attribute_label | Confirmed task-exposed date attribute display mapping | Use the source-backed readable path in condition text and ruleString |
| date_attribute_id | Confirmed internal identifier and compatible date type for that same attribute | Build internal operand/test code with the target-supported Calendar conversion; do not derive an unseen ID from its label |
| comparison_operator | User-requested relation validated against the target-supported date operators | Preserve the requested semantics; no universal >= default |
| date_constant_iso | User-requested date, validated and rendered YYYY-MM-DD | Use an unquoted date literal in readable ruleString and a typed Calendar date in internal metadata |
| group / leaf / link IDs | Complete target condition tree plus newly allocated unique IDs | Connect each date comparison at its requested Boolean position |
| other rule settings | Fresh target rule for edits; existing task defaults and user requirements for new rules | Preserve or default only under the existing rule/participant contracts |

Generic standalone expression:

```text
(<date_attribute_label> <comparison_operator> <date_constant_iso>)
```

Angle-bracket terms are authoring parameters, not literal payload values. Substitute every parameter before validation or preview; unresolved placeholders are blocking. For multiple date bounds or mixed conditions, render one complete direct-date leaf per comparison and combine them with the existing explicit AND/OR tree. This procedure does not assume an employee assignment date or any particular business object.

### Operator and Input Normalization

Select the requested equality, inequality, lower-bound, or upper-bound relation only when exposed/supported for the target date type. Candidate comparison symbols such as ==, !=, >, >=, <, and <= are not a declaration that every process supports each symbol. Verify target operator compatibility and retain strict versus inclusive boundaries. The standalone >= example is the live-tested case; other validated operators may use the same generic construction procedure without being represented as already tested.

For supported date-constant/date-attribute inputs, normalize to attribute-first form under Constant-First Date Normalization in ora_design_enforcement.md. Do not retain the original operand order. The serializer must receive a resolved date attribute on the left and the validated ISO constant on the right; if normalization equivalence or target support cannot be established, stop before preview. Preserve strict/inclusive bounds and Boolean grouping. This does not authorize rewriting arbitrary functions, collections, ranges, date-to-date expressions, or unsupported/null-sensitive operators.

### Verified Write Representation

The successful one-write/read-back test on 2026-10-15 establishes a direct date comparison as the write workaround. The previously observed nested-function representation was repeatedly rejected; do not treat its presence in readRulesFile as a writable contract.

The source test used a specific assignment-date example; use the generic parameters above for a new target.

For a standalone comparison, conditionType is EXPRESSION, conditionString is the fully substituted direct comparison, and ruleString encloses it in parentheses. In a combined condition, use that comparison as a leaf of the requested AND/OR tree and include the full expression in ruleString. The linked writer reconstructs executable conditions by parsing ruleString, so a correct nodesArray alone cannot compensate for an unsupported ruleString.

| Field | Accepted submitted value / rule |
|---|---|
| lhsOperand | Verified readable date-attribute label, including any source-backed result path |
| lhsOperandId | Verified Task.payload date attribute identifier with .toGregorianCalendar() conversion for this contract |
| lhsOperandType / lhsConstant | Attribute / false |
| rhsOperand | Unquoted ISO YYYY-MM-DD date as JSON string data, not embedded quoted String-literal syntax |
| rhsOperandId | Calendar literal text `(Calendar)"YYYY-MM-DD"`, with quotes escaped by JSON serialization |
| rhsOperandType / rhsConstant | XMLGregorianCalendar / false |
| operator | Resolved attribute-first comparison_operator after required normalization, validated for the target date type; no universal >= default |
| testInCode | Verified converted internal attribute identifier compared with the Calendar literal |
| testInText | Readable direct comparison with the requested date |
| parent | JSON String undefined for a standalone leaf; containing group ID for a grouped leaf |
| dateType | Accepted request used true; normalized read-back returned false. Neither value alone controls date recognition; do not infer a failed save from this normalization |
| Other metadata | Preserve source-backed helper fields, rule metadata, participants, and complete outer graph |

### Worked Evidence Example ? Not a Runtime Template

The following is the exact accepted submitted leaf for the historical test. It proves this representation was accepted for that test; do not copy its process-specific path, date, ID, or helper defaults into another target. Use the generic parameter table and fresh target evidence for construction, and include the complete ruleset before execution:

```json
{
  "id": "Exp1",
  "lhsOperandId": "Task.payload.Worker's Current Assignment.result.Effective Start Date.toGregorianCalendar()",
  "lhsOperand": "Worker's Current Assignment.result.Effective Start Date",
  "rhsOperandId": "(Calendar)\"2026-01-01\"",
  "rhsOperand": "2026-01-01",
  "operator": ">=",
  "parent": "undefined",
  "lhsOperandType": "Attribute",
  "rhsOperandType": "XMLGregorianCalendar",
  "conditionType": "EXPRESSION",
  "rhsConstant": false,
  "lhsConstant": false,
  "dateType": true,
  "lovType": false,
  "rhsBetweenInput": null,
  "size": "compact",
  "connective": "&&",
  "nullCheckHelper": "false",
  "testInCode": "Task.payload.Worker's Current Assignment.result.Effective Start Date.toGregorianCalendar() >= (Calendar)\"2026-01-01\"",
  "testInText": "Worker's Current Assignment.result.Effective Start Date >= 2026-01-01"
}
```

### Read-Back Normalization

| Item | Submitted | Verified read-back |
|---|---|---|
| Display attribute | Worker's Current Assignment.result.Effective Start Date | Worker's Current Assignment.Effective Start Date |
| Display date | 2026-01-01 | 1/1/26 |
| Internal attribute ID | Task.payload.Worker's Current Assignment.result.Effective Start Date.toGregorianCalendar() | Same |
| Internal date ID | Calendar literal for 2026-01-01 | Same |
| RHS type / constant flag | XMLGregorianCalendar / false | Same |
| dateType | true | false |

Verify the internal date ID, converted attribute ID, operator, group membership, and logical meaning. Do not require display-text equality, infer the century from an ambiguous localized label, or overwrite the returned label with a guessed path. Preserve the explicit ISO internal value as the date evidence.

### Construction and Validation

1. Resolve one process and ruleset and read a fresh complete rule graph. Confirm the target date-attribute mapping and compatible date type from authoritative evidence; never reuse any worked-example process or attribute mapping without target verification.
2. Validate the requested ISO YYYY-MM-DD value as a real calendar date, including leap-year and month-length checks. Render a direct comparison in ruleString using the verified readable attribute and an unquoted ISO date. The writer recognizes a date literal and generates the Calendar operand; this is not String comparison or arithmetic subtraction.
3. Keep operand metadata consistent with the accepted direct-date template. Use the mapped internal converted attribute ID and Calendar date ID in testInCode. Serialize the leaf/document and outer rulesJson using a JSON encoder; parse both layers back to verify quote handling.
4. For combined conditions, retain all requested comparisons and validate explicit group/parent/link structure and rendered ruleString semantics. Do not carry Duration.compare/XMLDate nesting into ruleString or assume that adding correct node metadata bypasses text parsing.
5. Normalize supported constant-first direct comparisons before serialization under the design policy. If input instead expresses a bound as a nested comparator, translate it to a direct comparison only when argument order, operator direction, date precision, and null semantics are understood and equivalent. Disclose normalization in the preview. Otherwise report the exact unresolved semantics or parser limitation rather than guessing.
6. Present the immutable complete payload, obtain immediate approval, submit once, and inspect the action result even on HTTP 200. Verify saved internal dates, operators, grouping and unchanged rule/participant fields. Allow known read normalization; do not auto-retry a rejected write.

### Nested-Function Parser Limitation

In the linked HrcTxnApprovalRulesVOImpl, writeRulesFile calls buildTreeFromText(ruleString). getTextForNode uses a Boolean function flag rather than balanced nesting depth. With `Duration.compare(dateAttribute,XMLDate.from string("2026-01-01")) >= 0`, the inner close clears the flag and the outer close ends the token before >= 0. _setExprNodeVals then indexes a missing RHS element. Local Java reproduction produced ArrayIndexOutOfBoundsException; the wrapper logs the stack and returns writeRulesFile execution failed. The same POD rejected the nested form and accepted the direct-date alternative. The precise deployed stack trace was unavailable, so distinguish the reproduced source defect from server-log confirmation.

The workaround preserves the requested supported date boundary without changing server code. Do not propose speculative spelling changes, quoting changes, or dateType toggles as fixes for this defect. Unsupported functions, timestamps, timezones, relative dates, date-to-date comparisons, or new operator/type combinations require their own evidence. Runtime transaction behavior and combined direct-date/Boolean-condition execution were not tested by the successful standalone write.

### Source Evidence

- The 2026-10-15 approved direct-date write and read-back verified this standalone representation; prior nested-function writes failed.
- HrcTxnApprovalRulesVOImpl.java source: ruleString parsing at line 1135; direct-date RHS conversion at lines 1913-1964; date-attribute conversion at lines 1979-1995; tokenizer at lines 2410-2444; generic failure handler at lines 1368-1373.
- This corrects the earlier live-read-only guidance. A UI/read-exported function form must not be described as a verified REST-write format.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_RULES.VALIDATE_INPUT | decision | 1 | validate_input | valid->APPROVAL_RULES.RESOLVE_PROCESS;invalid->APPROVAL_RULES.INPUT_ISSUE | none | stop | A Configure Rules design is requested |

## Source Notes

The legacy Configure Rules validation guidance and the supplied serialized Approval Rules JSON examples define the condition, graph, and participant validation rules in this resource. The Application Role shape is also supported by a same-environment `readRulesFile` node and an earlier successful Application Role write/readback in project artifacts. For String payload conditions, retain an escaped quoted JSON-string literal; for numbers, retain the supplied numeric literal. Never hand-build a partial rule graph or infer a missing routing wrapper, node ID, participant field, or path.

Source: user-requested RHS attribute guidance and successful writeRulesFile/readRulesFile verification for PeopleProcessRule, 2026-10-14. Acceptance and persistence were verified; runtime evaluation was not tested.

Source: 2026-10-15 live-read date-function observation was superseded for write guidance by the successful direct-date write/read-back and linked parser analysis documented above. Runtime behavior was not tested.

Source: user-requested cross-process generalization of the successful direct-date contract. Target applicability remains bounded by the declared Approval Rules workflow and confirmed task date mappings/operators.

Source: user-requested mandatory constant-first date normalization, supported by the rejected constant-first and successful equivalent attribute-first effective-window writes on 2026-10-15.

Source clarification, 2026-10-19: the user excludes auto-assignment and maximum-assignee-completion-time changes while those fields are absent from readTaskFile. These are unsupported operations, not unresolved authoring contracts for the supported topology scope.

Source correction, 2026-10-19: live businessProcessApprovalRulesTasks/describe advertises collection action writeTaskFile with processId String, Json String and commitNeededFlag Boolean, all marked mandatory false; its declared resultType is Boolean and its commit default is true. The workflow deliberately supplies all three values for explicit target/commit binding. This supersedes the earlier unverified taskJson/isCommitRequired assumption, not the separate rule-file contract.
