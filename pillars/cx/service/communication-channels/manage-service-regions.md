---
task_code: "ORA_SVC_MANAGE_SERVICE_ZONES"
task_name: "Manage Service Regions"
parent_skill_id: "cx.service.communication-channels"
pillar: "CX"
offering: "Service"
functional_area: "Communication Channels"
functional_area_code: "ORA_SVC_COMM_CHANNELS"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Service Regions

## Setup Task Metadata

- Task name: `Manage Service Regions`
- Task code: `ORA_SVC_MANAGE_SERVICE_ZONES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- Data Loader import mode: `FSM`






## FSM Data Loader Package Requirements

1. Read the task's fsm_contract first when it is present. Treat its objects and field guidance as the task-specific starting point for classifying each requested change as an existing-root update, new root, existing-child update, new child of an existing parent, new relationship, or mixed package change.
2. Read `ASM_SETUP_CSV_METADATA.xml` in the task export package for business objects, XML paths, node sequence, attributes, scope, and relationships; reconcile it with the task's fsm_contract when one is present.
3. Use the fsm_contract object and field guidance together with metadata-defined node sequence and relationships to determine package order and required object coverage.
4. Verify the selected baseline or template package includes the members, file names, structure, headers, encoding, scope, relationship rows, and fsm_contract objects and fields required for the requested change.
5. Treat a completed export of this same setup task as authoritative evidence for package structure, headers, node order, key and linkage shape, and generated-identity handling. Use it to corroborate the fsm_contract and record provenance for copied template values.
6. For existing-row updates, retain exported identities and all unchanged values, parent rows, child rows, and relationships required by the fsm_contract and package evidence; do not carry unrelated baseline rows into the change package unless they are required for import integrity. Change only approved fields.
7. For a new child or relationship, retain the existing parent identity and use only linkage, keys, and required values specified by the fsm_contract or confirmed by same-task package evidence.
8. For greenfield rows, construct the create contract from the fsm_contract, task-specific documented requirements, `ASM_SETUP_CSV_METADATA.xml`, a completed export of this same task, and supported preview or dry-run results where available.
9. An export whose data CSV members contain only headers is valid structural evidence for a greenfield contract, not an automatic blocker. Use the fsm_contract, exported package structure, and explicit supported inputs to construct the rows; stop only when required fields, keys, relationships, or values remain unresolved or validation rejects the package.
10. Populate every root, child, scoped, localized, and relationship object required by the fsm_contract or confirmed package contract. Populate approved business keys, required values, and reference values; omit generated identities unless explicitly required.
11. Classify every populated fsm_contract field as request-provided, documented requirement, export-derived structural value, export-derived template value, generated or omittable, or unresolved.
12. A fsm_contract field may be omitted only when it is documented as generated or optional, is absent or consistently blank in semantically comparable exports of this same task, or is accepted as omitted by supported preview or dry-run validation. Do not infer a value solely from a field name or description.
13. Do not copy identities, reference keys, parent keys, scope values, localized values, lookup codes, or behavior-changing settings unless the fsm_contract, request, documented guidance, or approved compatible template default explicitly supports the value.
14. Verify every non-generated parent, lookup, code, scope, locale, and related-object reference required by the fsm_contract against approved same-task package evidence or the workflow's documented resolver; include required parents or relationship rows only when the package contract requires them.
15. Build the complete package required by the fsm_contract and package evidence; never use a child-only package or infer fields, defaults, identities, or relationships from another task or object type.
16. Validate package members, fsm_contract objects and fields, metadata, keys, scopes, references, relationships, node order, field-value provenance, and approved changes before import; confirm that no baseline identity, template-only setting, or unrelated row is introduced or modified unintentionally. Use preview or dry-run validation when available.
17. Stop when a required fsm_contract field or object, identity rule, parent-child linkage, scope, dependency, or behavior-changing setting remains unresolved and lacks an explicit approved value or sufficient same-task evidence. Do not block for fields evidenced as generated or validated-omittable.
## Use Cases

### View Service Regions

List service-region zone types or view a selected zone type and its allowed levels.

1. Export current Manage Service Regions setup data with shared.setup-export.task-level-export.
2. Read ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE rows with GeographyUse=ORA_SERVICE. Resolve a selected type by exact GeographyType or one unambiguous display name.
3. Return its display name, postal-range option, boundary tuple, language links and matching ORA_HZ_GEO_RELATIONSHIP_TYPE allowed levels. Do not read individual-zone rows as zone types.

### Create Service Region

Create a service-region zone type matching the supplied Create Zone Type form.

1. Collect Zone Type name, explicit approved type code, boundary mode, postal-range choice and applicable country/allowed-level choices. Confirm the type code is absent from the same-task scope; surface that this does not prove absence in other geography usages.
2. Use a completed same-task data export and an approved compatible type/translation/relationship pattern. Resolve required geography references from same-environment evidence; do not copy the example country reference.
3. Populate the mapped objects, classify every supplied/template/generated value, and preserve the rest of the package. Stop on missing inputs, unsupported encodings or unmapped boundary selections.
4. Validate, preview, approve the exact ZIP and target, import through core.data-loader, then verify the type and its allowed-level rows using a fresh export.

### Update Service Region

Update the supported mapped controls of an existing service-region zone type.

1. Export current Manage Service Regions data and resolve exactly one GeographyType/GeographyUse=ORA_SERVICE row together with its translations and allowed-level rows.
2. Compare the requested state to the export. If unchanged, report unchanged and skip import.
3. Preserve the stable code, name, translations and displayed boundary mode. Apply only approved mapped postal-range/country changes and allowed-level additions with same-task evidence. Reject relationship removals, identity/name changes, boundary-mode switches and individual-zone edits under this contract.
4. Validate, preview, approve, import and freshly verify the complete type-owned change set as specified in the FSM contract.
## Purpose

Create, view and update service-region zone types through task-level FSM packages, using the supplied zone-type forms and same-task export evidence.
## FSM Contract

- `scope`: Manage the service-region zone types shown in the supplied Create Zone Type and Edit Zone Type forms. Individual zones, zone identifiers, geography ranges and zone-instance relationships are outside the user-confirmed scope.
- `package_baseline`: Use a completed same-task data export from the selected environment and scope, with ASM_SETUP_CSV_METADATA.xml and all eight CSV members preserved. A template supplies structure but does not establish current identities. Keep selected evidence and row values inside the active project.
- `field_mapping`: Zone Type uses GeographyType as its stable code and GeographyTypeName as its display name. Its translation rows link through both GeographyType and ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.GeographyType. The postal-range control maps to PostalCodeRangeFlag. Country boundary controls map to LimitedByGeographyId, BoundaryGeographyType, GeographyName and GeographyElement1..10. Allowed geography levels are rows of ORA_HZ_GEO_RELATIONSHIP_TYPE, keyed for selection by SubjectType, ObjectType and RelationshipType, retaining the remaining exported relationship identity fields.
- `create`: Collect the required UI Zone Type name, an explicit approved unique GeographyType code, boundary choice and applicable country/allowed-level choices. Do not infer a code normalization rule from display text. Build the type row, its required language rows and requested allowed-level relationship rows from an approved compatible same-task baseline; classify every non-request value as preserved structural/template data, generated/blank, or unresolved. Stop before preview if any required value or compatible template is missing.
- `update`: Resolve exactly one existing type. Preserve GeographyType, GeographyUse, translation keys and the displayed boundary mode. Apply only approved changes to the mapped postal-range/country/geography controls and additions of evidenced allowed-level rows. Preserve names because the shown edit form does not expose rename. If the requested state already matches, report unchanged and skip import.
- `import`: Validate the complete ZIP with shared.validation.setup-data-validator, preview exact type/translation/relationship changes with their value provenance, and obtain approval bound to that ZIP and environment before core.data-loader handoff. Do not import through REST or UI. A generated rule plan is not a successful import.
- `verification`: After successful import, take a fresh same-task data export. Match exactly one GeographyType/GeographyUse row and compare approved fields, language links and the complete selected allowed-level relationship set. Retain sanitized evidence in the project; do not report completion on import acceptance alone.
- `evidence_limits`: The observed unchecked postal-range encoding is N. Obtain same-task evidence for any different encoding before using it. Removing an existing allowed-level relationship, changing boundary mode, renaming type keys, individual-zone changes and deletions are outside this confirmed contract; do not treat row omission as deletion. More deeply selected country sub-boundaries require a matching same-task boundary tuple before preparation.

### ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE

- `GeographyType`: Use the explicit approved type code for create; preserve the exact exported code for update. This is a stable identifier, not a generated display-name conversion. Validate code length against the documented 30-character geography-type code limit.
- `GeographyUse`: Use ORA_SERVICE for this task; preserve it for existing rows.
- `GeographyTypeName`: Set the approved display name for a new type; preserve it for the shown update flow. The UI requires Zone Type; validate the display name against the documented 80-character translated-name limit.
- `PostalCodeRangeFlag`: N is confirmed for the unchecked UI option. Preserve the exported value unless an approved change has a confirmed same-task encoding. Never guess the checked encoding.
- `LimitedByGeographyId`: For a country-boundary create or approved country change, use the selected environment geography reference from the matching exported boundary tuple. Never copy another environment reference or infer it from a country code. The observed World template leaves this blank.
- `BoundaryGeographyType`: For the confirmed country boundary, use COUNTRY with the matching country reference/name/elements. The observed World template leaves this blank. Preserve the boundary mode on update.
- `GeographyName`: Use the exact geography name from the selected same-task boundary tuple. Leave blank for the evidenced World template; do not hardcode a sample country.
- `GeographyElement1`: For the observed country-boundary pattern, retain the selected country name from the same tuple. The observed World pattern leaves it blank.
- `GeographyElement2..GeographyElement10`: Retain the selected compatible boundary tuple values. These are blank for the evidenced country-only and World patterns. Do not invent a mapping for a lower-level selection.
- `CreatedByModule`: The same-task compatible type rows use HZ_GEO_HIERARCHY. Treat this as an export-derived template value, preserve it on update, and show its provenance for new rows.
- `StartDate, EndDate`: Retain values from the selected compatible same-task row/template. World and country-bounded examples differ; do not impose a universal date default or expose date changes absent from the supplied UI.
- `CreatedBy, LastUpdatedBy, RequestId`: Preserve exported values on update. Do not clone another record user or ESS request identity into a new row; retain blank/template treatment and require package validation.

### ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE_TRANSLATION

- `ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.GeographyType`: Must equal the approved root GeographyType for each included translation row.
- `GeographyType`: Must equal the same root GeographyType; preserve on update.
- `GeographyTypeName`: For creation provide the approved name for each included language; do not copy the example name. Preserve existing translations in the shown update flow.
- `Language, SourceLang`: Preserve the selected same-task template language/source-language contract; do not hardcode a sample language set or manufacture translations. Each GeographyType/Language pair must be unique.
- `CreatedBy, LastUpdatedBy`: Preserve exported values on update; do not clone another record audit identity into a new row.

### ORA_HZ_GEO_RELATIONSHIP_TYPE

- `SubjectType`: Set to the approved zone-type GeographyType. This links an allowed-level row to its owning type.
- `ObjectType`: Use the requested, evidenced allowed level: STATE, COUNTY, CITY or POSTAL_CODE. Checked levels correspond to one matching relationship row each; a blank geography selector does not imply the level is unchecked.
- `RelationshipType`: Use ORA_SERVICE for the selected type allowed-level relationship.
- `ForwardRelCode, BackwardRelCode, DirectionCode`: Compatible rows use PARENT_OF, CHILD_OF and P respectively. Preserve these structural relationship values and include them in exact row matching.
- `HierarchicalFlag, AllowRelateToSelfFlag, AllowCircularRelationships, MultipleParentAllowed, Status, CreatedByModule`: Compatible rows use N, N, N, Y, A and HZ_GEO_HIERARCHY respectively. Reuse only an approved same-task compatible pattern, retain provenance and preserve unrelated rows.
- `CreatedBy, LastUpdatedBy`: Preserve exported values on update; do not copy another record audit identity into a new row.

### Zone Type Creation Ui

- `source`: Developer-supplied Create Zone Type screenshots and a completed same-task data export; no live import was performed during authoring.
- `required_ui_input`: Zone Type is visibly required. The FSM workflow additionally requires an approved stable type code to populate GeographyType; collect it explicitly if not supplied rather than deriving case or punctuation rules.
- `boundary_inputs`: Choose World or Bounded by country. For the country branch, collect the country/geography selections and allowed levels. Use the matching exported tuple for stored references; the shown empty lower selectors are compatible with checked allowed-level controls.
- `supported_value_evidence`: N is the evidenced unchecked postal-range value. Additional encodings or lower-level boundary tuples need explicit same-task evidence before preparation; this is a per-request evidence check, not permission to invent values.

### Zone Type Update Ui

- `source`: Developer-supplied Edit Zone Type screenshot, corroborated by the completed data export.
- `preserved_context`: The type name and boundary mode are displayed as text. Preserve the type code/name, existing language links and boundary mode for this edit flow.
- `mapped_edit_controls`: Postal-range edits use a confirmed PostalCodeRangeFlag encoding. Country/geography edits use a matching LimitedByGeographyId/BoundaryGeographyType/GeographyName/GeographyElement tuple. Allowed-level additions use SubjectType/ObjectType/RelationshipType rows; preserve every existing row outside the approved addition.
- `unsupported_removal`: No row-removal encoding is evidenced. Do not disable an existing allowed level by dropping its row, inventing a deletion flag or setting an inferred status; reject such a change until separately authored evidence supports it.

### Exported Package

- `authority`: Completed same-task template and populated exports establish the archive structure and observed zone-type mappings. Only the type, type-translation and relationship-type objects are change owners for this scope; retain all other members and records without edits.
- `region_selection`: Select the zone type by GeographyType and GeographyUse=ORA_SERVICE in ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.csv. Use exact codes, preserving case. A display-name selector must resolve exactly one code. Do not select HZ_GEOGRAPHIES_ZONE rows for a zone-type request.

#### ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE

- `CSVMember`: ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.csv
- `XmlNodePath`: /GeographyTypeVO/GeographyTypeVORow
- `BatchName`: GeographyType
- `ImportSequence`: 0
- `NodeSequence`: 1
- `CSVHeaders`: GeographyType, GeographyUse, PostalCodeRangeFlag, LimitedByGeographyId, CreatedByModule, LastUpdatedBy, CreatedBy, RequestId, GeographyTypeName, GeographyName, BoundaryGeographyType, StartDate, EndDate, GeographyElement1, GeographyElement2, GeographyElement3, GeographyElement4, GeographyElement5, GeographyElement6, GeographyElement7, GeographyElement8, GeographyElement9, GeographyElement10
- `AttributeTypes`: GeographyType=string; GeographyUse=string; PostalCodeRangeFlag=string; LimitedByGeographyId=long; CreatedByModule=string; LastUpdatedBy=string; CreatedBy=string; RequestId=long; GeographyTypeName=string; GeographyName=string; BoundaryGeographyType=string; StartDate=dateTime; EndDate=dateTime; GeographyElement1=string; GeographyElement2=string; GeographyElement3=string; GeographyElement4=string; GeographyElement5=string; GeographyElement6=string; GeographyElement7=string; GeographyElement8=string; GeographyElement9=string; GeographyElement10=string

#### ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE_TRANSLATION

- `CSVMember`: ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE_TRANSLATION.csv
- `XmlNodePath`: /GeographyTypeVO/GeographyTypeVORow/GeographyTypeTranslation/GeographyTypeTranslationVORow
- `BatchName`: GeographyType
- `ImportSequence`: 0
- `NodeSequence`: 1
- `CSVHeaders`: ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.GeographyType, CreatedBy, GeographyType, GeographyTypeName, Language, LastUpdatedBy, SourceLang
- `AttributeTypes`: CreatedBy=string; GeographyType=string; GeographyTypeName=string; Language=string; LastUpdatedBy=string; SourceLang=string

#### ORA_HZ_GEO_RELATIONSHIP_TYPE

- `CSVMember`: ORA_HZ_GEO_RELATIONSHIP_TYPE.csv
- `XmlNodePath`: /GeoRelationshipTypeVO/GeoRelationshipTypeVORow
- `BatchName`: GeoRelationshipType
- `ImportSequence`: 1
- `NodeSequence`: 3
- `CSVHeaders`: ForwardRelCode, BackwardRelCode, SubjectType, ObjectType, RelationshipType, DirectionCode, HierarchicalFlag, AllowRelateToSelfFlag, Status, CreatedBy, LastUpdatedBy, AllowCircularRelationships, CreatedByModule, MultipleParentAllowed
- `AttributeTypes`: RelationshipType=string; ForwardRelCode=string; BackwardRelCode=string; DirectionCode=string; HierarchicalFlag=string; AllowRelateToSelfFlag=string; SubjectType=string; ObjectType=string; Status=string; CreatedBy=string; LastUpdatedBy=string; AllowCircularRelationships=string; CreatedByModule=string; MultipleParentAllowed=string

#### HZ_GEOGRAPHIES_ZONE

- `CSVMember`: HZ_GEOGRAPHIES_ZONE.csv
- `XmlNodePath`: /ZoneGeographyMigVO/ZoneGeographyMigVORow
- `BatchName`: ZoneGeographyMig
- `ImportSequence`: 2
- `NodeSequence`: 4
- `CSVHeaders`: CountryCode, GeographyCode, GeographyName, GeographyType, CreatedBy, CreatedByModule, EndDate, GeographyElement1, GeographyElement10, GeographyElement1Code, GeographyElement2, GeographyElement2Code, GeographyElement3, GeographyElement3Code, GeographyElement4, GeographyElement4Code, GeographyElement5, GeographyElement5Code, GeographyElement6, GeographyElement7, GeographyElement8, GeographyElement9, GeographyUse, JobDefinitionName, JobDefinitionPackage, LastUpdatedBy, MultipleParentFlag, RequestId, StartDate, TimezoneCode
- `AttributeTypes`: CountryCode=string; CreatedBy=string; CreatedByModule=string; EndDate=dateTime; GeographyCode=string; GeographyElement1=string; GeographyElement10=string; GeographyElement1Code=string; GeographyElement2=string; GeographyElement2Code=string; GeographyElement3=string; GeographyElement3Code=string; GeographyElement4=string; GeographyElement4Code=string; GeographyElement5=string; GeographyElement5Code=string; GeographyElement6=string; GeographyElement7=string; GeographyElement8=string; GeographyElement9=string; GeographyName=string; GeographyType=string; GeographyUse=string; JobDefinitionName=string; JobDefinitionPackage=string; LastUpdatedBy=string; MultipleParentFlag=string; RequestId=long; StartDate=dateTime; TimezoneCode=string

#### ORA_HZ_GEO_ZONE_IDENTIFIER

- `CSVMember`: ORA_HZ_GEO_ZONE_IDENTIFIER.csv
- `XmlNodePath`: /ZoneGeographyMigVO/ZoneGeographyMigVORow/GeographyIdentifier/GeographyIdentifierMigVORow
- `BatchName`: ZoneGeographyMig
- `ImportSequence`: 2
- `NodeSequence`: 5
- `CSVHeaders`: HZ_GEOGRAPHIES_ZONE.CountryCode, HZ_GEOGRAPHIES_ZONE.GeographyCode, HZ_GEOGRAPHIES_ZONE.GeographyName, HZ_GEOGRAPHIES_ZONE.GeographyType, GeographyType, IdentifierType, IdentifierValue, CreatedBy, CreatedByModule, GeoDataProvider, GeographyUse, IdentifierSubtype, JobDefinitionName, JobDefinitionPackage, LanguageCode, LastUpdatedBy, PrimaryFlag, RequestId
- `AttributeTypes`: CreatedBy=string; CreatedByModule=string; GeoDataProvider=string; GeographyType=string; GeographyUse=string; IdentifierSubtype=string; IdentifierType=string; IdentifierValue=string; JobDefinitionName=string; JobDefinitionPackage=string; LanguageCode=string; LastUpdatedBy=string; PrimaryFlag=string; RequestId=long

#### ORA_HZ_GEO_RELATIONSHIP

- `CSVMember`: ORA_HZ_GEO_RELATIONSHIP.csv
- `XmlNodePath`: /GeoRelationshipMigVO/GeoRelationshipMigVORow
- `BatchName`: GeoRelationshipMig
- `ImportSequence`: 3
- `NodeSequence`: 6
- `CSVHeaders`: SubjectType, ObjectType, RelationshipCode, SubjGeographyName, ObjGeographyName, SubjectTableName, ObjectTableName, DirectionalFlag, Comments, StartDate, EndDate, Status, CreatedBy, LastUpdatedBy, RequestId, JobDefinitionName, JobDefinitionPackage, RelationshipType, CreatedByModule, DirectionCode, PercentageOwnership, ActualContentSource, DependentFlag, HeadOfHouseholdFlag, SubjectUsageCode, ObjectUsageCode, ConflictId, UserLastUpdateDate, CpdrfVerSor, CpdrfVerPillar, CpdrfLastUpd, SubjGeographyType, SubjGeographyUse, SubjStartDate, SubjEndDate, SubjGeographyElement1, SubjGeographyElement2, SubjGeographyElement3, SubjGeographyElement4, SubjGeographyElement5, SubjGeographyElement6, SubjGeographyElement7, SubjGeographyElement8, SubjGeographyElement9, SubjGeographyElement10, ObjGeographyType, ObjGeographyUse, ObjStartDate, ObjEndDate, ObjGeographyElement1, ObjGeographyElement2, ObjGeographyElement3, ObjGeographyElement4, ObjGeographyElement5, ObjGeographyElement6, ObjGeographyElement7, ObjGeographyElement8, ObjGeographyElement9, ObjGeographyElement10
- `AttributeTypes`: SubjectType=string; SubjectTableName=string; ObjectType=string; ObjectTableName=string; RelationshipCode=string; DirectionalFlag=string; Comments=string; StartDate=dateTime; EndDate=dateTime; Status=string; CreatedBy=string; LastUpdatedBy=string; RequestId=long; JobDefinitionName=string; JobDefinitionPackage=string; RelationshipType=string; CreatedByModule=string; DirectionCode=string; PercentageOwnership=decimal; ActualContentSource=string; DependentFlag=string; HeadOfHouseholdFlag=string; SubjectUsageCode=string; ObjectUsageCode=string; ConflictId=long; UserLastUpdateDate=dateTime; CpdrfVerSor=int; CpdrfVerPillar=int; CpdrfLastUpd=string; SubjGeographyName=string; SubjGeographyType=string; SubjGeographyUse=string; SubjStartDate=dateTime; SubjEndDate=dateTime; SubjGeographyElement1=string; SubjGeographyElement2=string; SubjGeographyElement3=string; SubjGeographyElement4=string; SubjGeographyElement5=string; SubjGeographyElement6=string; SubjGeographyElement7=string; SubjGeographyElement8=string; SubjGeographyElement9=string; SubjGeographyElement10=string; ObjGeographyName=string; ObjGeographyType=string; ObjGeographyUse=string; ObjStartDate=dateTime; ObjEndDate=dateTime; ObjGeographyElement1=string; ObjGeographyElement2=string; ObjGeographyElement3=string; ObjGeographyElement4=string; ObjGeographyElement5=string; ObjGeographyElement6=string; ObjGeographyElement7=string; ObjGeographyElement8=string; ObjGeographyElement9=string; ObjGeographyElement10=string

#### ORA_HZ_GEOGRAPHY_RANGE

- `CSVMember`: ORA_HZ_GEOGRAPHY_RANGE.csv
- `XmlNodePath`: /GeographyRangeMigVO/GeographyRangeMigVORow
- `BatchName`: GeographyRangeMig
- `ImportSequence`: 4
- `NodeSequence`: 7
- `CSVHeaders`: GeographyFrom, GeographyTo, StartDate, EndDate, MasGeographyName, MasGeographyType, MasStartDate, MasEndDate, ZoneGeographyName, ZoneGeographyType, IdentifierType, GeographyType, GeographyUse, CreatedByModule, LastUpdatedBy, CreatedBy, RequestId, JobDefinitionName, JobDefinitionPackage, ZoneGeographyUse, ZoneStartDate, ZoneEndDate, MasGeographyUse, MasGeographyElement1, MasGeographyElement2, MasGeographyElement3, MasGeographyElement4, MasGeographyElement5, MasGeographyElement6, MasGeographyElement7, MasGeographyElement8, MasGeographyElement9, MasGeographyElement10
- `AttributeTypes`: GeographyFrom=string; StartDate=dateTime; GeographyTo=string; IdentifierType=string; EndDate=dateTime; GeographyType=string; GeographyUse=string; CreatedByModule=string; LastUpdatedBy=string; CreatedBy=string; RequestId=long; JobDefinitionName=string; JobDefinitionPackage=string; ZoneGeographyName=string; ZoneGeographyType=string; ZoneGeographyUse=string; ZoneStartDate=dateTime; ZoneEndDate=dateTime; MasGeographyName=string; MasGeographyType=string; MasGeographyUse=string; MasStartDate=dateTime; MasEndDate=dateTime; MasGeographyElement1=string; MasGeographyElement2=string; MasGeographyElement3=string; MasGeographyElement4=string; MasGeographyElement5=string; MasGeographyElement6=string; MasGeographyElement7=string; MasGeographyElement8=string; MasGeographyElement9=string; MasGeographyElement10=string

#### ORA_HZ_GEO_HIERARCHY_NODE

- `CSVMember`: ORA_HZ_GEO_HIERARCHY_NODE.csv
- `XmlNodePath`: /HierarchyNodeMVO/HierarchyNodeMVORow
- `BatchName`: HierarchyNodeM
- `ImportSequence`: 5
- `NodeSequence`: 8
- `CSVHeaders`: ParentGeographyName, ParentGeographyType, ChildGeographyName, ChildGeographyType, EffectiveStartDate, EffectiveEndDate, HierarchyType, ParentTableName, ParentObjectType, ChildTableName, ChildObjectType, LevelNumber, TopParentFlag, LeafChildFlag, Status, CreatedBy, LastUpdatedBy, ActualContentSource, ConflictId, UserLastUpdateDate, ParentGeographyUse, ParentStartDate, ParentEndDate, ParentGeographyElement1, ParentGeographyElement2, ParentGeographyElement3, ParentGeographyElement4, ParentGeographyElement5, ParentGeographyElement6, ParentGeographyElement7, ParentGeographyElement8, ParentGeographyElement9, ParentGeographyElement10, ChildGeographyUse, ChildStartDate, ChildEndDate, ChildGeographyElement1, ChildGeographyElement2, ChildGeographyElement3, ChildGeographyElement4, ChildGeographyElement5, ChildGeographyElement6, ChildGeographyElement7, ChildGeographyElement8, ChildGeographyElement9, ChildGeographyElement10, RelStartDate, RelEndDate, RelStatus
- `AttributeTypes`: HierarchyType=string; ParentTableName=string; ParentObjectType=string; ChildTableName=string; ChildObjectType=string; LevelNumber=decimal; TopParentFlag=string; LeafChildFlag=string; EffectiveStartDate=dateTime; EffectiveEndDate=dateTime; Status=string; CreatedBy=string; LastUpdatedBy=string; ActualContentSource=string; ConflictId=long; UserLastUpdateDate=dateTime; ParentGeographyName=string; ParentGeographyType=string; ParentGeographyUse=string; ParentStartDate=dateTime; ParentEndDate=dateTime; ParentGeographyElement1=string; ParentGeographyElement2=string; ParentGeographyElement3=string; ParentGeographyElement4=string; ParentGeographyElement5=string; ParentGeographyElement6=string; ParentGeographyElement7=string; ParentGeographyElement8=string; ParentGeographyElement9=string; ParentGeographyElement10=string; ChildGeographyName=string; ChildGeographyType=string; ChildGeographyUse=string; ChildStartDate=dateTime; ChildEndDate=dateTime; ChildGeographyElement1=string; ChildGeographyElement2=string; ChildGeographyElement3=string; ChildGeographyElement4=string; ChildGeographyElement5=string; ChildGeographyElement6=string; ChildGeographyElement7=string; ChildGeographyElement8=string; ChildGeographyElement9=string; ChildGeographyElement10=string; RelStartDate=dateTime; RelEndDate=dateTime; RelStatus=string
## Guard Rails

1. Require an authenticated Fusion user context before any Fusion operation; use `core.auth.fusion-oauth-authentication`.
2. Do not use `core.fusion-api.rest-api-client` to create, update, or delete records.
3. Do not use `shared.setup-import.task-level-import` to create, update, or delete records.
## Resource Readiness

The user-confirmed scope is service-region zone types, matching the supplied
Create Zone Type and Edit Zone Type forms. Completed same-task data-export
analysis confirms type identity/name, language linkage, the unchecked postal-range
value, World/country boundary patterns, and the relationship rows used for allowed
geography levels. The compiled authoring graph covers this mapped scope; it does
not establish successful live imports.

For every request, require current target-environment evidence, an approved
compatible template and complete field-value provenance. Missing flag encodings,
reference tuples or template values stop that request before preview/import.
Preserve names, stable keys and the existing boundary mode on update. Relationship
removals, type renames, boundary-mode switches and individual-zone changes are
outside this confirmed contract. Row omission is not a deletion mechanism.
