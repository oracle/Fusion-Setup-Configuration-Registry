# Dependency Readiness

## Mapping Scope Gate

Apply only the dependencies for the requested mode in
`ora_input_validation.md`. Resolve parent eligibility through
`resolve_enabled_asset_location`; import policy belongs to
`ora_design_enforcement.md`.

## Batch Import Preparation

Group locations by environment and resolved structure. Reject duplicate
seven-segment combinations locally. Resolve System Controls and KFF once per
group; use one current DFF definition export for each fixed batch.

At `MAL.PREPARE_ARCHIVE`, after design checks pass, verify the ordered rule
results and required DFF evidence, then request the same-task template/spec
through `shared.setup-export.task-level-export`. Inspect members, header bytes,
row widths, and metadata before building the immutable ZIP. Template mode takes
no export criteria and proves package shape, not target state. Stop if the
package or required evidence is unavailable or ambiguous.

## Batch Evidence Lifecycle

For new locations, obtain the DFF export after required KFF input passes and
before value-set lookup or prerequisite preparation. Missing required DFF input
stops the parent request. Reuse the export only within the unchanged batch;
refresh it for a new batch, changed membership, or changed target.

Keep each location's resolved context, required columns, input mappings, and
value-validation results linked to the batch export. Recheck these values in
the final serialized rows. Target-state source selection and lookup mechanics
are defined in `ora_reference_lookups.md`.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---:|---|---|
| 1 | System Controls | resolve_location_system_control selects the enterprise and LocStructureInstanceCode. |
| 2 | LOC# structure | discover_location_kff_structure obtains the current enabled instance, delimiter, segments, requiredness, and value sets. |
| 3 | KFF input | resolve_location_kff_combination maps supplied values to physical columns; missing required input stops here. |
| 4 | DFF input and values | For new locations, resolve_location_dff_segments checks current required global/context input and validates supplied values before prerequisite work. |
| 5 | KFF values | resolve_location_segment_values verifies membership, enabled/effective state, and dependent parents. |
| 6 | Mapping parent | If mapping is requested, resolve_enabled_asset_location selects an existing target parent or validated new same-package parent. |
| 7 | HR reference | Resolve the exact HR code/set. Customer-site requests remain blocked by the missing resolver contract. |
| 8 | Existing mappings | resolve_existing_location_mapping must establish a complete zero-match result for creation. |
| 9 | Archive | After design checks pass, inspect the template/spec and validate the complete immutable artifact. |
| 10 | Import | Delegate to core.data-loader under the selected format's contract and approval workflow. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| asset_system_control | System Controls | Yes | Create Asset Location | Verify | Current BOSS identity and same-target FA_MANAGE_SYSTEM_CONTROL export | resolve_location_system_control | Selects the location structure. | Configure controls first if absent. | LocStructureInstanceCode; numeric identity only when required by the selected contract |
| location_kff_structure | LOC# structure | Yes | Create or validate Asset Location | Verify | Current FA_MANAGE_FIXED_ASSETS_KEY_FLEXFIELDS export | discover_location_kff_structure | Supplies deployed structure metadata. | Resolve one enabled selected instance. | Delimiter, physical columns, requiredness, value sets |
| location_kff_combination | Physical segment mapping | Yes | Create or validate Asset Location | Verify | Selected LOC# structure and supplied values | resolve_location_kff_combination | Prevents incorrect physical assignments. | Supply all required segments. | Normalized Segment1 through Segment7 and value-set keys |
| location_dff_segments | FA_LOCATIONS DFF | Yes | Create Asset Location batch | Verify | New same-batch FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS export | resolve_location_dff_segments | Required fields vary by configuration. | Supply each required Prompt, SegmentCode, or ColumnName. | Batch/export identity, required-field map, validated values |
| location_segment_values | KFF values | Yes | Create or validate Asset Location | Verify | Complete grouped REST evidence from the owning Value Sets workflow | resolve_location_segment_values | Every component must be eligible. | Resolve confirmed missing values through their owning task. | Exact set/value keys, eligibility, dependent parents |
| location_dff_context | DFF context | Conditional | A context is supplied | Verify | Current application 140 FA_LOCATIONS context definitions | resolve_location_dff_context | Context must be enabled. | Select an enabled context or remove its values. | ATTRIBUTE_CATEGORY_CODE |
| enabled_asset_location | Mapping parent | Yes | Import mapping | Verify | Existing target row or validated new parent in the same FSM scope | resolve_enabled_asset_location | Every mapping needs an eligible enabled parent. | Use the resolver's existing-target or combined-create branch. | Parent source, structure/location business key, enabled state |
| hr_location | HR code and set | Yes | HR mapping import | Lookup | Current HR reference data | resolve_hr_location_reference | Identifies an effective source location. | Supply the exact code and set. | Verified HRLocationCode, HRSetCode and effective state; adapter ID only when required |
| tca_mapping_feature | Customer-site feature | Conditional | Customer Site Number is supplied | Verify | ORA_ERP_CONTROLLED_CONFIG / FA_38101956 | resolve_tca_mapping_feature | Diagnostic only; does not enable the unsupported branch. | Provide an approved resolver contract or use the HR branch. | Diagnostic status |
| tca_customer_site | Customer site | Conditional | Customer Site Number is supplied | Blocked | No approved callable contract | resolve_tca_customer_site | Customer-site identity cannot be resolved. | Provide an approved contract or remove the site input. | None |
| existing_mapping | Existing mapping state | Yes | Import mapping | Lookup | Current populated task export | resolve_existing_location_mapping | Existing mapping maintenance is unsupported. | Create only after a verified zero-match result. | Complete serialized business key and match result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | All applicable dependencies are verified. | Continue to defaults and design checks. |
| Blocked | A required dependency is invalid or unresolved. | Stop; resolve it through its owning task. |
| Ambiguous | More than one eligible match exists. | Stop for an exact selection. |

## Value-Set Handoff Rule

Delegate only to Manage Fixed Assets Flexfield Value Sets after the required
DFF input gate passes. Use that skill's scoped existing-definition export for
the exact resolved ValueSetCode; never request an all-set export for this
handoff. For a confirmed missing value needed by a new location, pass its
supplied/defaulted description and EnabledFlag=Y. This does not change the
location's separate Enabled choice.

The owning Value Sets workflow performs grouped REST verification. Its header,
returned-link, pagination, and coverage requirements are defined in
`ora_reference_lookups.md`; direct generic value-set results are not accepted.

## Ownership Boundary

This file owns dependency order and prerequisite handoff. Lookup mechanics,
input checks, defaults, design policy, and recovery stay in their respective
resource files.

## Prerequisite Continuation

Retain one parent request with its normalized segments, target, requested
values, and fingerprint. Report missing, disabled, ineffective, ambiguous, or
parent-unmapped values by exact set/value/parent key. Unverified evidence does
not prove absence and cannot authorize creation.

Honor existing prerequisite authorization; otherwise request it once. Route
only confirmed missing values to their owning task. After verified success,
automatically resume the retained request with fresh structure, value-set,
location, and DFF evidence. Do not ask the user to resupply segments. Failed,
partial, or uncertain work stays at its recorded recovery stage; never replay
an import or reuse stale approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---:|---:|---|---|---|---|---|
| MAL.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->MAL.RESOLVE_OPERATION;blocked_or_ambiguous->MAL.HANDLE_DEPENDENCY | MAL.RESOLVE_SEGMENT_VALUES | stop | Input and value checks passed; evaluate dependencies for the requested mode and apply the prerequisite handoff rules. |
