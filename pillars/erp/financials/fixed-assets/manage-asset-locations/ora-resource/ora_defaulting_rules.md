# Defaulting Rules

## Standard Defaults

| Field | Internal | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|---|
| SegmentNDescription | No | Human-readable sentence-case form of the corresponding SegmentN value | The labelled segment value is confirmed absent from its resolved value set and its description is blank | No | resolve_location_segment_values |
| StructureInstanceCode / underlying STRUCTURE_INSTANCE_NUMBER | Yes | Use System Controls LocStructureInstanceCode for FSM StructureInstanceCode. Fusion resolves the number; never derive it from StructureInstanceIdentifier. Verify a numeric source only if the selected contract requires one. | New Asset Location | No | resolve_location_system_control |
| SUMMARY_FLAG | No | N | New Asset Location | No | |
| EnabledFlag for Asset Location | No | Preserve normalized input. Ask if omitted for create; preserve target state for an explicit update. | Create or update Asset Location | No | |
| StartDateActive / EndDateActive | No | Blank on create when omitted; preserve existing dates for an explicitly selected update unless a change or clearing is requested | Create or update Asset Location | No | |
| OBJECT_VERSION_NUMBER | Yes | 1 | Insert | No | |
| Audit columns | Yes | Fusion audit framework values | Insert or update | No | |
| ENABLED_FLAG for mapping | No | Y when omitted; normalize supplied flags under ora_input_validation.md. | Explicitly requested HR mapping, including a combined FSM ZIP | No | |
| LOCATION_MAPPING_TYPE_CODE | Yes | ORA_FA_HR_LOCATION | Mapping import with a blank Customer Site Number | No | |
| FA_LOCATION_ID | Yes | Resolved from Asset Location segments | Rapid Start mapping import | No | resolve_existing_asset_location |
| SOURCE_LOCATION_ID | Yes | Resolved from HR Location Code plus HR Set Code | Selected adapter contract requires the technical ID and Customer Site Number is blank; never add it to the FSM mapping CSV | No | resolve_hr_location_reference |

## Default Safety Rules

| Situation | What Happens |
|---|---|
| Structure metadata or a segment default is needed | Resolve it from the target environment's active LOC# structure. Do not use a checked-in structure code, delimiter, or segment value as a default. |
| Enabled was omitted for a new Asset Location | Obtain the desired enabled state before artifact creation; do not infer an undefined runtime default. |
| A Create request matches an existing exact Asset Location | Do not default, preserve, or alter EnabledFlag, StartDateActive, or EndDateActive. Stop for an explicit update-versus-new decision. |
| User supplies an Enabled value in the mapping worksheet | Apply the documented import conversion; do not silently substitute another business value. |
| Customer Site Number is supplied | Block the row. Do not default `LOCATION_MAPPING_TYPE_CODE` or `SOURCE_LOCATION_ID` until an approved customer-site resolver contract exists. |
| An existing mapping is found | Stop. Mapping maintenance is unsupported; do not apply create-oriented mapping defaults or synthesize an update identity. |
| A new location and mapping are requested together | Keep location and mapping Enabled choices separate. Parent eligibility and permitted CSV fields remain governed by the design and lookup rules. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---:|---:|---|---|---|---|---|
| MAL.APPLY_DEFAULTS | step | 40 | apply_default | applied->MAL.ENFORCE_DESIGN | MAL.RESOLVE_OPERATION | stop | Resolved records contain defaultable technical or import fields. |
