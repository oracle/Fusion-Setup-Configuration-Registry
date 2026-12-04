# Reference Lookups

## Lookup Operations

Run mapping-specific resolvers only for explicit mapping requests, as defined
in `ora_input_validation.md`. For new locations, resolve required KFF input,
then required DFF input and values, before segment-value lookup or prerequisites.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_location_system_control | A new location requires its configured structure | Target environment; application 140; LOC#; System Controls LocStructureInstanceCode | Obtain current System Controls evidence through the declared shared export route. Delegate LOC# discovery to `erp.financials.fixed-assets.manage-fixed-assets-key-flexfields`. | Enterprise identity, exported instance code and numeric instance number only when required by the import contract | Require one enterprise/export match and its System Controls-selected enabled LOC# instance. | LocStructureInstanceCode and contract-required identity | Missing BOSS structure fields do not block export discovery; stop on incomplete, conflicting or ambiguous identity/export evidence. |
| discover_location_kff_structure | Current LOC# instance/segment metadata is needed | Target environment; selected System Controls instance; application 140; LOC# | Delegate to `erp.financials.fixed-assets.manage-fixed-assets-key-flexfields` with task `FA_MANAGE_FIXED_ASSETS_KEY_FLEXFIELDS`, application `140`, and flexfield `LOC#`. That skill obtains the current KFF task export through `shared.setup-export.task-level-export`. | Instance/structure identifiers, enabled state, delimiter, ColumnName, displayed order, prompts, requiredness, ValueSetCode and defaults | Reuse complete evidence from this procedure; require unique instance-to-structure and segment joins. | Current validated mapping and evidence | Match `LocStructureInstanceCode` to exactly one enabled LOC# instance in the returned current KFF export. Auth failures, incomplete baseline, or ambiguous mapping block. A blank string StructureInstanceIdentifier alone does not block. |
| resolve_location_kff_combination | A location code or labelled segments need mapping, including an undelimited value | Current System Controls-selected LOC# instance and supplied values | Map the current exported KFF structure using discover_location_kff_structure evidence | Delimiter, displayed sequence, ColumnName, requiredness, instance value sets and defaults | Map to the selected instance and physical Segment1 through Segment7; never select an alternative caller-supplied instance for creation. | Structure identity, mapped segments and validation findings | Stop on incomplete mapping or unresolved required inputs after discovery. Do not infer a delimiter or call FND_FLEX_KEYVAL directly; the supported import validates persistence. |
| resolve_location_segment_values | Once per batch after the batch-current DFF required-input check passes | Distinct values grouped by exact set and dependent parent | Delegate only to `erp.financials.fixed-assets.manage-fixed-assets-flexfield-value-sets` for its grouped REST workflow. This task must not call `core.fusion-api.apps-common.value-sets` directly or accept its direct result as evidence. The delegated workflow uses `REST-Framework-Version: 2` and follows only the `values` and `validationTable` links returned by its matched root response; it must not construct a child path from a value-set code, identifier, or other ID. | REST definitions, values, eligibility, parents and query coverage | Compare every requested key locally against complete covered data | Grouped findings with affected records | Classify absent only after effective exact filters, complete pagination and verified visibility. Missing coverage or required fields remains unverified. |
| resolve_location_dff_segments | New-location batch after KFF input passes | Fixed batch, target, supplied context and values | One current FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data export through core.fusion-api.apps-common.descriptive-flexfields; apply Required DFF Input and Value Validation below. | Applicable global/context definitions, requiredness, columns, types and value-set contracts | Filter to FA_LOCATIONS / application 140; require mandatory input, then validate every supplied value. | Per-location field map, validated values, conversions, batch/export references | Stop on missing/invalid input, ambiguous mapping, stale definitions or unverified values. |
| resolve_location_dff_context | A DFF context is supplied | Current-request DFF export plus ATTRIBUTE_CATEGORY_CODE or DFF context name | Read `ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.csv` from the same fresh `FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS` export used by resolve_location_dff_segments; match DescriptiveFlexfieldCode=`FA_LOCATIONS`, ApplicationId=`140` | ContextCode, Name, EnabledFlag | Trim outer whitespace. First require one exact ContextCode match to ATTRIBUTE_CATEGORY_CODE; if none exists, require one exact Name match. Only EnabledFlag Y contexts are valid. | ATTRIBUTE_CATEGORY_CODE as the resolved ContextCode | Stop on no match, disabled context, many matches, or DFF export evidence that is not current for this request. Do not guess or choose the first context. |
| resolve_existing_asset_location | Location creation, search, or mapping import is requested | Resolved LOC# structure and Segment1 through Segment7 values | Use complete paged BOSS `assetLocations` evidence through `core.fusion-api.rest-api-client` as the primary existing-location lookup. A complete exact BOSS no-match permits create readiness. Use a current same-target populated Asset Locations export through `shared.setup-export.task-level-export --data` only when BOSS is unavailable, incomplete, ambiguous, or lacks required fields. | BOSS rows, or exported Asset Location CSV rows with StructureInstanceCode, Location, Segment1 through Segment7, EnabledFlag, StartDateActive, and EndDateActive | Use one complete evidence source only. Page BOSS completely when it succeeds; otherwise require a completed current FSM export and inspect every Asset Location row. Match one row on StructureInstanceCode and every supplied Segment1 through Segment7 value, treating unused segments as blank. | Existing location identity, enabled state, create/update readiness, and source type | A complete BOSS or FSM no-data result permits create readiness. More than one exact match, conflicting rows, incomplete export, or missing serialized fields blocks the work. |
| resolve_enabled_asset_location | Explicit HR mapping | Parent operation/identity, complete target evidence, and proposed or captured parent rows | Select locally from current target evidence and the parent proposal; recheck captured rows at final validation. No additional endpoint. | Parent source, structure/location keys, segments, EnabledFlag | Mapping-only: one exact existing enabled parent. Combined create: verified target absence and one validated new enabled parent with matching child keys in the same FSM ZIP. | existing_target or new_in_same_package, business identity, enabled state | Block disabled, missing, ambiguous, or differently keyed parents and existing Create collisions. Do not fabricate numeric IDs. |
| resolve_hr_location_reference | HR mapping import is requested | HR Location Code and HR Set Code | GET /hcmRestApi/resources/11.13.18.05/locationsV2 with fields=LocationId,LocationCode,SetCode,EffectiveStartDate,EffectiveEndDate, onlyData=true, and an exact LocationCode plus SetCode query | LocationId, LocationCode, SetCode, EffectiveStartDate, EffectiveEndDate | Require exactly one row whose LocationCode and SetCode exactly equal the supplied values and whose effective range includes TRUNC(SYSDATE). | Verified HRLocationCode, HRSetCode and effective state; SOURCE_LOCATION_ID only for an adapter contract that requires it | Reject the row with FA_INVALID_HRCOMBINATION on zero, multiple, or ineffective matches. |
| resolve_tca_mapping_feature | Customer Site Number is supplied | Target environment; lookup type ORA_ERP_CONTROLLED_CONFIG; exact code FA_38101956 | This skill's read-only controlled-configuration procedure through core.fusion-api.apps-common.lookups and the shared Fusion REST client | Per-code eligibility and redacted evidence returned by this procedure | Read the exact feature result for diagnostics only. The result cannot enable a TCA mapping while no approved customer-site resolver contract exists. | Diagnostic feature status | Do not create a TCA mapping regardless of feature status. |
| resolve_tca_customer_site | Customer Site Number is supplied | Customer Site Number | No approved callable customer-site lookup contract exists. Do not infer an endpoint or resolve an identity. | None | Blocked | None | Stop and report the missing approved resolver contract. |
| resolve_existing_location_mapping | Mapping import is requested | Exact Asset Location structure/location, HR Location Code and Set Code, mapping type, and Customer Site Number when supplied | Current same-environment FA_MANAGE_FIXED_ASSET_LOCATION export through shared.setup-export.task-level-export | Exported Asset Location structure code and location value, HRLocationCode, HRSetCode, EnabledFlag, LocationMappingTypeCode, PartySiteNumber, and PartySiteId from ORA_FA_ASSET_LOCATION_TO_HR_LOCATION_MAPPING.csv | Match the complete serialized mapping business key. Zero rows is create readiness; one row is existing-mapping state; more than one row or conflicting export rows blocks the work. | Existing-mapping state and exported mapping business key | Do not fabricate LOCATION_MAPPING_ID: that field is not present in ORA_FA_ASSET_LOCATION_TO_HR_LOCATION_MAPPING.csv. Existing-mapping maintenance is unsupported in this skill; stop and report the mapping as already existing. |

## Lookup Execution Rules

### Structure and Value-Set Scope

Manage Asset Locations owns LOC# combinations; the KFF and Value Sets tasks
own their definitions. Use BOSS for enterprise identity and the matching current
FA_SYSTEM_CONTROL.csv LocStructureInstanceCode for structure selection. Delegate
to Manage Fixed Assets Key Flexfields for the current enabled LOC#/140 instance.

Use its code, delimiter, physical columns, requiredness, and value-set mappings.
A blank StructureInstanceIdentifier is valid. Resolve a numeric instance only
when the selected import contract requires it; never derive it from that string.

### Batch Lookup Scope

Resolve each environment/structure once per fixed batch. Index complete target
evidence by structure and all seven physical segments. Follow
resolve_existing_asset_location for BOSS coverage and FSM fallback selection;
never combine partial sources. Retain source, process, environment, fingerprint,
and coverage evidence. Mapping duplicate checks use the populated task export.

### DFF Metadata Export

For each new-location batch, delegate one current data export to
`core.fusion-api.apps-common.descriptive-flexfields` for task
`FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS`, Financials / Fixed Assets.
Resolve its sequence and eligibility from the catalog. The shared exporter owns
polling, download, and project persistence; retain its process and ZIP references.

Use ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv and
ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv for global and context segments;
resolve contexts with resolve_location_dff_context.

Reuse this definition only for the unchanged batch. Refresh it for changed
membership or target. Use unique ColumnName, SegmentCode, or Prompt mappings.

### Required DFF Input and Value Validation

Apply [Shared Fixed Assets DFF Rules](../../SKILL.md#shared-fixed-assets-dff-rules)
before the definition checks below; `NO_CONFIGURED_DFF` is a resolved outcome.

For each new parent, using the batch's single definition export:

1. Filter definitions to application `140`, DFF `FA_LOCATIONS`. Resolve any
   supplied enabled context before selecting its exact context-segment rows.
2. Include enabled global segments and selected-context segments. Require every
   RequiredFlag=Y value, including hidden segments. Blank context never waives
   global requirements. Missing input stops before prerequisite work.
3. Map each supplied value uniquely by ColumnName, SegmentCode, or Prompt.
   Reject conflicting assignments and unknown, disabled, or out-of-context
   fields. Report missing fields with column, prompt, segment, context, and
   affected location. Validate optional supplied values too.
4. Validate column type and value-set rules read-only through the owning
   Fixed Assets Value Sets workflow; do not create or enable values here.
   - No ValueSetCode: validate the column contract.
   - Format Only: check type, format, length, precision, scale, and range;
     enumerated membership is not required.
   - Independent: require exact eligible membership with complete coverage.
   - Dependent: also verify the exact eligible parent/value pair; never infer
     it from another row.
   - Table membership is unsupported: report unverified and stop.
   Unsupported types, security/visibility gaps, and incomplete evidence block.
5. Retain original and canonical values with their field/context and evidence.
   Use the inspected template's actual headers; stop on ambiguous mappings.
   Recheck serialized create rows against the same required-field map and show
   any conversion in the preview. KFF membership does not validate DFF values.

### Controlled Configuration Lookup

For requested FA_... codes, read the complete active-enabled
ORA_ERP_CONTROLLED_CONFIG result once through the shared lookup client, then
match exact codes locally. Return active_enabled, no_active_match, ambiguous,
or unverified with redacted evidence. This diagnostic read changes no setup.

### Batch KFF Value Mapping

Retain environment, structure/segment mappings, business date, request
fingerprint, and current grouped value-set evidence. Resolve each segment's
ValueSetCode and RequiredFlag from the export; use dependent parents only when
declared there. Pad unused physical columns only after structure validation.

Delegate one grouped, indexed batch comparison to Manage Fixed Assets Flexfield
Value Sets. Reuse its complete evidence across rows. After prerequisite imports,
refresh affected values and location state; never reuse pre-import evidence as
post-import verification.

### Other Lookup Execution Rules

| Situation | What Happens |
|---|---|
| BOSS lookup fails | After the core client's permitted authentication refresh, do not retry BOSS. Use one current populated task export under resolve_existing_asset_location; stop on failed or incomplete fallback evidence. |
| A conditional lookup has no callable contract | Block that branch; do not infer an endpoint or substitute a browser. Declared KFF/value-set export routes remain available. |
| Complete combination validation is needed | Do not call FND_FLEX_KEYVAL directly. This task returns validated_for_import; core.data-loader owns submission and persistence outcomes. |
| HR selection | Require an associated set and effectivity covering TRUNC(SYSDATE), as in resolve_hr_location_reference. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---:|---:|---|---|---|---|---|
| MAL.RESOLVE_REFERENCES | decision | 20 | reference_lookup | resolved->MAL.RESOLVE_SEGMENT_VALUES;required_input_missing->MAL.HANDLE_INPUT;invalid_dff_value->MAL.HANDLE_INPUT;unresolved_or_ambiguous->MAL.HANDLE_LOOKUP | MAL.VALIDATE_INPUT | stop | Required identity is present; apply Lookup Operations and DFF checks for the requested mode. |
| MAL.RESOLVE_SEGMENT_VALUES | decision | 25 | reference_lookup | resolved->MAL.CHECK_DEPENDENCIES;missing_confirmed->MAL.CHECK_DEPENDENCIES;unresolved_or_ambiguous->MAL.HANDLE_LOOKUP | MAL.RESOLVE_REFERENCES | stop | Applicable KFF/DFF input gates passed; verify the batch segment values. |
| MAL.RESOLVE_OPERATION | decision | 35 | evaluate_result | create_new->MAL.APPLY_DEFAULTS;update_existing->MAL.APPLY_DEFAULTS;decision_required->MAL.HANDLE_OPERATION_DECISION | MAL.CHECK_DEPENDENCIES | stop | Compare requested operation with exact existing-location evidence. |

## FSM HR Mapping CSV Contract

Use the current same-task package: FA_LOCATION.csv,
ORA_FA_ASSET_LOCATION_TO_HR_LOCATION_MAPPING.csv, and ASM_SETUP_CSV_METADATA.xml.
The combined FSM path is import-tested with fresh read-back of both rows.
Templates prove shape; populated exports prove target state. Reconfirm the
current contract and never treat prior project values as defaults.

The mapping member has these eight columns in this exact order:

```csv
FA_LOCATION.StructureInstanceCode,FA_LOCATION.Location,HRLocationCode,HRSetCode,EnabledFlag,LocationMappingTypeCode,PartySiteNumber,PartySiteId
```

| CSV Column | Value to Fill | Existing Rule Owner |
|---|---|---|
| FA_LOCATION.StructureInstanceCode | Exact existing or validated same-package parent structure code; identical to the FA_LOCATION row. | discover_location_kff_structure and resolve_enabled_asset_location |
| FA_LOCATION.Location | Exact existing or validated same-package parent Location value; do not guess its delimiter or concatenate an unverified code. | resolve_location_kff_combination and resolve_enabled_asset_location |
| HRLocationCode | Exact matched HR business code. | resolve_hr_location_reference |
| HRSetCode | Exact matched HR reference-data set code. | resolve_hr_location_reference |
| EnabledFlag | Mapping enabled value, distinct from the parent's flag. | ora_defaulting_rules.md |
| LocationMappingTypeCode | HR mapping type ORA_FA_HR_LOCATION. | ora_defaulting_rules.md |
| PartySiteNumber | Blank for the HR branch. | Mapping branch in ora_input_validation.md |
| PartySiteId | Blank for the HR branch. | resolve_tca_customer_site; customer-site requests remain blocked. |

Metadata places the parent at `/LocationVO/LocationVORow` (NodeSequence 1)
and the child at `/LocationVO/LocationVORow/HRLocationMappings/HRLocationMappingsVORow`
(NodeSequence 2). The two FA_LOCATION.* columns are parent keys, not child
attributes. PartySiteId is long; other child attributes are strings. Preserve
CSV order rather than copying metadata attribute order.

FA_LOCATION_ID, SOURCE_LOCATION_ID, and LocationMappingId are not FSM columns.
Do not add them or substitute the Rapid Start LocationMappings.csv layout.

### Filled Mapping Row Example

Synthetic serialization example only, activated only by an explicit customer
location-mapping request. DEMO_LOC_STRUCTURE and the dot-delimited Location
illustrate resolved values; neither is a default for a target environment.

```csv
FA_LOCATION.StructureInstanceCode,FA_LOCATION.Location,HRLocationCode,HRSetCode,EnabledFlag,LocationMappingTypeCode,PartySiteNumber,PartySiteId
DEMO_LOC_STRUCTURE,DEMO_COUNTRY.DEMO_REGION.DEMO_CITY.DEMO_BUILDING,DEMO_HR_OFFICE,DEMO_HR_SET,Y,ORA_FA_HR_LOCATION,,
```

Resolve parent eligibility, HR effectivity, and duplicate mapping state before
populating real rows. Existing-mapping maintenance remains unsupported.

### Combined FSM Parent Selection and Serialization

For combined creation, resolve_enabled_asset_location selects a validated new
enabled parent after complete target evidence proves it absent. Return
new_in_same_package, not a persisted identity. Mapping-only work uses the
existing_target branch.

Include the parent and requested child rows in one ZIP under the metadata
contract above. At captured-artifact validation, each child must match exactly
one parent on StructureInstanceCode and Location; verify the physical segments
and concatenated value against the selected structure. Missing, duplicate,
disabled, or differently keyed parents block the combined scope.

Use the column table for HR fields, normalized flags, mapping type, and blank
customer-site fields. Combined creation needs no parent-preexistence override.
The separate Rapid Start adapter contract is unchanged.
