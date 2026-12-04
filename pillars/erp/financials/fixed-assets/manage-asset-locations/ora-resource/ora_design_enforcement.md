# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---:|---|---|
| 1 | Asset Location lifecycle | Create only after the system-control and KFF checks pass; do not physically delete an existing location. After an explicit Update decision, a persisted location may change only EnabledFlag, StartDateActive, and EndDateActive. |
| 2 | Asset Location change boundary | Keep segments 1 through 7 unchanged after insert; use Enabled to retire a location. |
| 3 | Mapping creation and maintenance boundary | Combined creation may use a validated new enabled parent; mapping-only requires an existing enabled parent. The popup is display-only. Existing mapping updates/deletes are unsupported. |
| 4 | Bulk import route | core.data-loader owns import. Requested combined creation uses one reviewed FSM ZIP and one submission, without a parent-preexistence override. Adapter requirements remain separate. |
| 5 | Archive preparation | Verify the completed task-rule outcomes and batch-current DFF-definition evidence, then obtain and inspect the FSM template/spec package. |
| 6 | Import approval | Preview the exact import artifact and obtain approval immediately before the selected import executor submits it. |

## Design Rules

Task Hook checks the captured artifact against the reviewed target, scope and
current evidence. Missing or changed inputs invalidate readiness and approval.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or validate an Asset Location | Error | resolve_location_system_control | System Controls identity or selected structure is unresolved. | Resolve current controls before preview. | Yes, before preview. |
| Create or validate an Asset Location | Error | discover_location_kff_structure | The selected LOC# instance is disabled or its structure/segment metadata is incomplete. | Resolve current deployed metadata, including hidden required segments. | Yes, before preview. |
| Create or validate an Asset Location | Error | resolve_location_kff_combination | Physical mapping or required input is unresolved, or a physical segment exceeds 30 characters. | Correct input against the selected structure. | Yes, before preview. |
| Create or validate an Asset Location | Error | resolve_location_segment_values | A component is missing, disabled, ineffective, ambiguous or lacks its dependent parent. | Use the owning Value Sets prerequisite workflow; reverify before preview. | Yes, before preview. |
| Create Asset Location | Error | resolve_location_dff_segments | Required input is missing; a supplied DFF value is invalid, ambiguous or unverified; or evidence is from another batch/target. | Apply resolve_location_dff_segments to every create row before preview. | Yes, before preview. |
| Create Asset Location | Error | resolve_existing_asset_location | A structure-plus-seven-physical-segment combination already exists. | Report the existing identity and enabled/date state; do not prepare a duplicate create. | Yes, before preview. |
| Create request matches an existing exact Asset Location | Error | resolve_existing_asset_location | The requested operation is Create and an exact record exists in the selected structure. | Stop and request an explicit update-versus-new decision. Do not prepare an artifact or reinterpret the request as maintenance. | No. |
| A DFF context is supplied | Error | resolve_location_dff_context | The context is absent, disabled, ambiguous or not for FA_LOCATIONS application 140 in the current batch export. | Correct the exact context and affected values using current evidence. | Yes, before preview. |
| Customer Site Number is supplied for a mapping import | Error | resolve_tca_customer_site | No approved callable customer-site resolver contract exists. | Remove Customer Site Number to use the HR branch, or provide an approved resolver contract. | No. |
| Repeated source location for one parent mapping type occurs in a mapping import | Error | resolve_existing_location_mapping | Duplicate source mappings remain in the prepared artifact. | Apply the supported duplicate-discard behavior and report retained and excluded row counts before artifact review. | Yes, before preview. |
| Validate a location artifact through Data Loader Task Hook | Error | resolve_location_system_control | Current target/System Controls evidence is missing or inconsistent. | Revalidate the captured target and controls. | Yes, before approval feedback. |
| Validate a location artifact through Data Loader Task Hook | Error | discover_location_kff_structure | Current selected KFF evidence is missing or inconsistent. | Revalidate the captured structure and fields. | Yes, before approval feedback. |
| Validate a location artifact through Data Loader Task Hook | Error | resolve_location_kff_combination | Serialized parent keys or segments differ from the validated combination. | Correct the artifact and revalidate. | Yes, before approval feedback. |
| Validate a location artifact through Data Loader Task Hook | Error | resolve_location_segment_values | Captured segment values lack current eligibility evidence. | Reverify through the owning Value Sets workflow. | Yes, before approval feedback. |
| Delete existing Asset Location | Error | resolve_existing_asset_location | Existing persisted row is targeted for deletion. | Disable the location instead. | No physical deletion. |
| Update location segments | Error | resolve_existing_asset_location | Existing row has a change to any of Segment1 through Segment7. | Create a new valid location or retain the original segments. | No in-place segment change. |
| Update persisted lifecycle fields | Error | resolve_existing_asset_location | The requested update changes any field other than EnabledFlag, StartDateActive, or EndDateActive. | Stop; preserve identity, segment, summary, audit, DFF, and combination fields. | No. |
| Explicitly requested FSM HR mapping, including combined creation | Error | resolve_enabled_asset_location | No unique enabled parent is eligible, child keys differ, or the ordered parent/child contract is missing or inconsistent. | Follow resolve_enabled_asset_location and the FSM serialization contract. Never silently enable a parent. | Yes, before preview. |
| Mapping through a separately selected ADFdi/Rapid Start adapter | Error | resolve_enabled_asset_location | The adapter's required parent identity is unresolved or its execution mode is not ADVANCED. | Preserve the adapter contract through core.data-loader. Do not substitute it for the combined FSM route. | Yes, before preview. |
| Mapping import through page popup | Error | | Request attempts page-based maintenance. | Use the declared FSM ZIP route or a separately selected supported adapter through core.data-loader. | No. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_location_system_control | Create or validate an Asset Location | Current enterprise identity and LocStructureInstanceCode | ora_reference_lookups.md |
| discover_location_kff_structure | Create or validate an Asset Location | One enabled LOC# structure and its current metadata | ora_reference_lookups.md |
| resolve_location_kff_combination | Asset Location create or validation | Valid combination and segment state | ora_reference_lookups.md |
| resolve_location_segment_values | Asset Location create or validation | Exact value-set/value pairs and dependent parent mapping when applicable | ora_reference_lookups.md |
| resolve_location_dff_segments | Asset Location create | Required global/context DFF field map and values | ora_reference_lookups.md |
| resolve_existing_asset_location | Create, update, delete or post-import reconciliation | Existing identity, all seven physical segments and enabled/date state | ora_reference_lookups.md |
| resolve_location_dff_context | A DFF context is supplied | Exact enabled context in the current batch export | ora_reference_lookups.md |
| resolve_existing_location_mapping | Mapping duplicate validation or reconciliation | Serialized mapping identity and duplicate findings | ora_reference_lookups.md |
| resolve_enabled_asset_location | Explicit mapping import | Eligible parent source, exact business identity and enabled state; same-package parent/child key match for combined creation | ora_reference_lookups.md |
| resolve_tca_customer_site | Customer Site Number is supplied | An approved callable customer-site contract; its documented absence blocks this branch | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---:|---:|---|---|---|---|---|
| MAL.ENFORCE_DESIGN | decision | 50 | design_enforcement | pass->MAL.PREPARE_ARCHIVE;blocked->MAL.HANDLE_DESIGN | MAL.APPLY_DEFAULTS | stop | References, dependencies and defaults passed; apply Design Rules. |
