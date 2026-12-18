# Encumbrance Carry Forward Rules Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Native task evidence | Bind the selected project and target to a compatible template and current same-task baseline |
| 2 | Chart context and rule identity | Resolve the chart before confirming the parent identity and intended operation |
| 3 | Segment assignments | Resolve deployed segments for each applicable filter from the selected chart |
| 4 | Filter operands | Confirm exact values for equality and range filters. Resolve assigned tree, active version and node for hierarchy filters |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ECF.BASELINE | Current native rule and filter inventory | Yes | Create and update preparation | Verify | Current complete same-task export | resolve_encumbrance_baseline | FSM matches by Name and needs reliable existing state | Obtain a compatible current export of the selected target and applicable scope | Existing identity and complete filter inventory |
| ECF.CHART | Chart of Accounts | Yes | Each parent | Lookup | Selected chart | resolve_encumbrance_chart | The native rule requires exact chart context | Supply the intended chart code or exact display name | Chart ID and structure instance identity |
| ECF.SEGMENTS | Deployed segment and assignment | Conditional | Each newly prepared or changed filter | Lookup | Resolved Chart of Accounts and physical segment positions | resolve_encumbrance_segments | Each populated position must belong to the intended chart | Use an active deployed segment in the intended chart | Segment, assigned value set, and assigned tree context |
| ECF.OPERANDS | Active values | Conditional | Each qualified equality or range filter | Lookup | Assigned value set and exact textual operands | resolve_encumbrance_segment_value | An account value is meaningful only for the selected segment | Supply exact existing values for the selected segment | Effective operand evidence |
| ECF.TREE | Assigned tree and version | Conditional | Each qualified last-descendant filter | Lookup | Selected segment assignment and intended effective date | resolve_encumbrance_tree_version | Hierarchy operators depend on the chart segment's assigned tree | Confirm the assigned tree and effective version | Exact tree and version identity |
| ECF.NODE | Hierarchy node membership | Conditional | After the assigned tree and version resolve | Verify | Current supported native lookup evidence | confirm_encumbrance_tree_node | An active tree is insufficient to establish operand membership | Supply or obtain evidence of the exact applicable node through the authorized lookup | Verified node operand |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ECF.DEPENDENCIES | step | 20 | resolve_dependency | ready->ECF.RESOLVE_REFERENCES;blocked->ECF.DIAGNOSE | ECF.VALIDATE_INPUT | stop | Identify applicable dependencies and required evidence for each requested rule and filter |
