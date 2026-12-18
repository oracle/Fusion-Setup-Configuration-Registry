# Account Hierarchy Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Preserve hierarchy-only scope | Exclude GlSegmentValuesInterface.csv from package creation and processing. |
| 2 | Confirm hierarchy values | Require exact child-value lookup evidence before generated label defaults or package creation. |
| 3 | Enforce delivery route | Select core.data-loader FBDI support for imports; only Data Loader may upload or submit after obtaining its immutable-preview approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every hierarchy package | Error |  | Package contains or generates GlSegmentValuesInterface.csv. | Keep this skill hierarchy-only. | Yes, remove the values member. |
| Any import | Error |  | FSM import routing, a direct UI/API/ESS call, a core.data-loaders/fbdi-loader script, or submission without Data Loader approval is requested. | Allow preparation and preview before approval; route submission only through core.data-loader FBDI support and its approval gate. | No |
| Generated-source hierarchy | Error |  | A CSV preview is requested before the hierarchy tree and ordered normalized review table are confirmed together. | Show both views from the same normalized rows and confirm them together first. | No |
| Direct FBDI artifact | Error |  | A direct CSV or ZIP is relabelled, reordered, or has levels recalculated. | Preserve it as supplied and validate only its direct-input contract. | No |
| Generated-source hierarchy | Error | resolve_hierarchy_value_by_exact_value | A label is suggested for SummaryFlag N, or for SummaryFlag Y without a Level from 1 through 30. | Suggest Parent{31 - Level}, or its approved prefix equivalent, only for SummaryFlag Y at a supported Parent position. | Yes, correct the Level or leave the label unsuggested. |
| Generated-source hierarchy | Error | resolve_hierarchy_value_by_exact_value | A SummaryFlag Y value is rejected merely because it has no descendants. | Permit summary values with no children; SummaryFlag governs label suggestion, not descendant-count validity. | Yes, remove the descendant-count rejection. |
| Generated-source summary value with no current children and no supplied Level or Template Position | Error | resolve_hierarchy_value_by_exact_value | The workflow blocks or asks for a Level solely because the summary value has no children, assigns a fixed level instead of calculating it, changes its SummaryFlag, or adds placeholder children. | Apply the shared Root Starting Level and Generation From Root calculation in ora_defaulting_rules.md and show the calculated level and label in the complete review. Preserve the value as a summary without children. Direct FBDI artifacts remain unchanged. | Yes, calculate the level and refresh the review. |
| Generated-source summary levels across branches | Error | resolve_hierarchy_value_by_exact_value | Summary siblings receive different calculated levels because their branch heights differ, or supplied summary positions imply conflicting root starting levels. | Use one root starting level for the tree and calculate summary levels from Generation From Root. Preserve supplied positions; report conflicting anchors for correction rather than silently changing them. | Yes, recompute calculated levels or correct conflicting source positions and refresh the review. |
| Generated-source level calculation | Error | resolve_hierarchy_value_by_exact_value | A calculated Level falls outside 1 through 31, a calculated summary level falls outside 1 through 30, or a supplied Level or Template Position is silently overwritten. | Stop before CSV generation and report the affected node and conflicting positions for hierarchy correction; do not clamp levels or alter supplied positions. | Yes, correct the conflicting source positions or hierarchy and refresh the review. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_hierarchy_value_by_exact_value | Every generated-source label suggestion | Exact Value; SummaryFlag; EnabledFlag; FBDI Level; any supplied label | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HIER.ENFORCE_DESIGN | step | 7 | design_enforcement | compliant->HIER.EXECUTION_GATE;blocked->HIER.FAILED | HIER.APPLY_DEFAULTS | stop | Direct input is unchanged, or generated defaults and the complete tree/table review are available; obtain generated review confirmation before CSV creation |
