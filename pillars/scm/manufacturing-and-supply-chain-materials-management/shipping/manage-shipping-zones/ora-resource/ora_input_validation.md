# Manage Shipping Zones Input Validation

The Field Validation and Task Nodes tables define task-specific input behavior. The remaining tables explain FSM fields and supported input representations. Data Loader/Fusion retain required-field, uniqueness, domain and cross-record enforcement. Preserve the package structure and physical values applicable to the selected Fusion release; illustrative representations are not exhaustive value domains.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Preserve explicit physical input | Keep supplied physical FSM values distinct: zone label, code and type are not interchangeable. Preserve blanks and do not manufacture codes, identifier rows, inverse relationships, audit fields or default dates. This check governs transformations; it does not replace target-record validation. | Preparing a task input or a requested change from supplied physical FSM data | |
| Friendly-value conversion boundary | If the request needs a label-to-ID lookup outside the defined input contract, yes/no or true/false conversion, status conversion, date conversion, code derivation or implicit field clearing, return unresolved with the affected concept. This skill defines no friendly-value aliases, additional defaults or lookup resolver contracts. | A requested transformation cannot be carried out by preserving an explicitly supplied physical value | |
| Preserve boundary and allowed-level representations | Interpret boundary and allowed-level data using FSM Field Contracts. Boundary choice is represented by the zone type boundary geography, and allowed levels by relationship-type rows. Preserve existing physical input; do not add non-exported attributes to CSV files or synthesize metadata, IDs or relationship rows from a friendly label. | Preparing boundary or allowed-geography-level input | |

## Scope and Public Reference

This resource covers physical FSM input for Manage Shipping Zones. Shipping geography zones are distinct from inventory warehouse zones.

Public reference: [Manage Zone Types and Zones for Shipping and Tax, Oracle SCM 26D](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faims/manage-zone-types-and-zones-for-shipping-and-tax.html). Confirm release applicability for the selected Fusion environment.

## Information for Task Preparation

Select an existing zone type or plan a new one. Decide whether its boundary is country-specific or spans countries, and which geography levels it permits. Collect each zone's name, distinct code, effectivity dates and intended geography members. A zone belongs to a zone type and groups associated geographies identified by their type and context. The public example uses one country and selected geography levels; those choices are examples, not universal defaults.

The business inputs describe the intended zone type, boundary, zones and geography members. An export does not establish that these objects exist in the target environment. This skill does not define a dependency lookup; use the selected workflow to establish target context.

## FSM CSV Structure

Use the CSV members and metadata present in the applicable FSM package. The descriptions below explain their roles; they are not instructions to construct a package or to require every member for every scope.

| CSV member | Role and interpretation |
|---|---|
| ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.csv | Zone-type definitions; includes GeographyType, GeographyTypeName, GeographyUse, PostalCodeRangeFlag and boundary descriptors. |
| ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE_TRANSLATION.csv | Language rows linked through ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.GeographyType. Preserve translation linkage. |
| ORA_HZ_GEO_RELATIONSHIP_TYPE.csv | Relationship-type definitions, forward/backward codes, direction and flags; these are not the individual geography membership rows. |
| HZ_GEOGRAPHIES_ZONE.csv | Zone records with GeographyName, GeographyCode, GeographyType, GeographyUse, country and effectivity attributes. |
| ORA_HZ_GEO_ZONE_IDENTIFIER.csv | Child identifiers; parent-qualified CountryCode, GeographyCode, GeographyName and GeographyType link to the zone file. |
| ORA_HZ_GEO_RELATIONSHIP.csv | Geography associations with subject/object context, dates, direction and relationship codes. |
| ORA_HZ_GEOGRAPHY_RANGE.csv | Range records with GeographyFrom, GeographyTo and separate zone/master geography context. |
| ORA_HZ_GEO_HIERARCHY_NODE.csv | Hierarchy node records. A header-only member does not establish that hierarchy handling is unsupported or that the member can be discarded. |

ASM_SETUP_CSV_METADATA.xml carries task identity, scope, member definitions and batch ordering. For this task, retain WSH_MANAGE_SHIPPING_ZONES and the applicable SHIPPING scope. Preserve the package metadata rather than reconstructing it from CSV filenames.

Batch and child-node sequencing belong to the FSM package. They are not cross-task Run Book dependencies or instructions to split a package into separate imports. Preserve the sequence declared by the package being processed.

## Physical Input Representations

| Concept | Physical representation | Preparation guidance |
|---|---|---|
| Zone identity | HZ_GEOGRAPHIES_ZONE.GeographyName, GeographyCode, GeographyType and CountryCode | Treat display name, code and type as distinct fields; preserve parent-qualified child columns when editing an approved working package. Use the keys declared by the applicable FSM contract; do not infer a formal key from these columns alone. |
| Shipping usage | GeographyUse=SHIPPING on zone, zone type and identifier rows | Preserve the task's shipping scope. MASTER_REF on associated geography context is not a tax-zone row and must not be globally replaced with SHIPPING. |
| Primary identifiers | IdentifierType=CODE with IdentifierValue matching GeographyCode; NAME matching GeographyName | Where these identifier rows are present, keep them coherent with their parent zone. Do not assume exactly two identifiers are mandatory for every zone. |
| Relationship direction | Forward representation: DirectionalFlag=F, SHIPPING subject and MASTER_REF object; reverse representation: DirectionalFlag=B with reversed usage context | Preserve the exported direction-specific subject/object attributes and relationship codes. Do not manufacture inverse rows or drop one direction. |
| Range context | GeographyFrom, GeographyTo; ZoneGeographyUse=SHIPPING and MasGeographyUse=MASTER_REF | Preserve both contexts and range endpoints; range inclusivity, endpoint ordering and accepted values remain governed by Fusion. |
| Dates | Populated StartDate and EndDate values use yyyy/MM/dd HH:mm:ss.S | Preserve the existing export representation and blanks. Do not inject a far-future end date, current date or timezone conversion as a task default. |
| Boolean-like attributes | Y/N values occur in PostalCodeRangeFlag and several relationship/zone/identifier flags | Preserve physical values without translating friendly yes/no or true/false input. These representations do not establish defaults or complete accepted domains. |
| Status and direction codes | Status=A, DirectionalFlag=F/B and DirectionCode=P/C occur in their respective files | These fields have separate meanings. Do not normalize them all as Boolean or assume A and Y are interchangeable. |
| Audit and process columns | CreatedBy, LastUpdatedBy, RequestId, job and module fields | Do not fabricate identities, request IDs or job values. Leave their treatment to the governed FSM/Data Loader contract. |

## FSM Field Contracts

Use the physical fields and relationship records defined by the FSM package. This skill does not generate identifiers, relationship-type rows or target geography IDs from display labels. REST data-load representations are outside its FSM execution route.

| Business concept | FSM fields or records | Input guidance |
|---|---|---|
| Zone type | ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.GeographyType, GeographyTypeName and GeographyUse | Keep the type code, translated name and usage distinct. Preserve translation rows and their parent reference. |
| Geographic boundary | ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.LimitedByGeographyId and the boundary geography descriptors GeographyName, BoundaryGeographyType, StartDate, EndDate and GeographyElement1 through GeographyElement10 | A null boundary identifies an unbounded type. A populated boundary identifies the limiting geography, which can be a country or a more specific geography. Preserve the exported boundary ID field together with its descriptors. FSM resolves the boundary in the target as described in FSM Boundary Resolution; a target-specific ID alone does not replace those descriptors. |
| Permitted geography levels | ORA_HZ_GEO_RELATIONSHIP_TYPE.SubjectType, ObjectType, RelationshipType and Status | SubjectType identifies the zone type, ObjectType the geography type and RelationshipType the shipping usage. Active definitions use Status=A; inactive definitions use Status=I. These are relationship records, not Boolean fields. |
| Relationship direction | ORA_HZ_GEO_RELATIONSHIP_TYPE.ForwardRelCode, BackwardRelCode and DirectionCode | Preserve the package's relationship definition. PARENT_OF, CHILD_OF and P describe the forward/backward relationship codes and parent direction; do not substitute Boolean values. |
| Postal-range support | ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.PostalCodeRangeFlag | Preserve the physical Y or N value. This attribute is separate from the geographic boundary and permitted geography levels. |
| Zone name and code | HZ_GEOGRAPHIES_ZONE.GeographyName and GeographyCode; corresponding ORA_HZ_GEO_ZONE_IDENTIFIER records | Keep name and code distinct and preserve related NAME and CODE identifier values. Let Fusion enforce uniqueness and identifier integrity. |
| Time zone | HZ_GEOGRAPHIES_ZONE.TimezoneCode | Supply the time-zone code, not its display name. Preserve an explicit blank; no display-name resolver or additional default is defined. |
| Effectivity | StartDate and EndDate on zone, relationship and range records | Preserve the package's date serialization and the intended effective period. Do not infer date defaults or automatically change dates to satisfy a rejected record. |
| Geography membership | ORA_HZ_GEO_RELATIONSHIP subject/object types, geography descriptors, usage, direction and dates | Keep the SHIPPING zone context and MASTER_REF geography context distinct. Preserve relationship direction and the identity of each associated geography. |
| Postal-code range | ORA_HZ_GEOGRAPHY_RANGE.GeographyFrom, GeographyTo and zone/master geography context | Supply explicit endpoints and effectivity. Leave range-domain and membership validation to Fusion; do not infer additional geography records. |
| Other physical attributes | MultipleParentFlag, PrimaryFlag, relationship flags, Status, DirectionalFlag and DirectionCode | Preserve each attribute's own representation. Status and direction codes are not interchangeable with Boolean flags. |

## FSM Boundary Resolution

For a bounded zone type, FSM resolves the boundary geography in the target before importing the zone type. A populated LimitedByGeographyId triggers this resolution; the importer replaces the incoming numeric ID with the target geography ID. It does not simply reuse the source ID.

| Resolution input | Meaning |
|---|---|
| GeographyName | Boundary geography name |
| BoundaryGeographyType | Boundary geography type |
| MASTER_REF usage | The importer resolves against master-reference geography data, independently of the zone type's SHIPPING usage |
| StartDate and EndDate in ORA_TRADING_COMMUNITY_GEOGRAPHY_TYPE.csv | Boundary geography effectivity, not the zone's effective period |
| GeographyElement1 through GeographyElement10 | Boundary geography hierarchy context, including its country and applicable lower levels |

Preserve the populated exported boundary ID and the corresponding descriptors as one coherent set. Supplying a target ID alone does not bypass descriptor-based resolution. An empty boundary ID skips this resolution branch; do not clear a bounded type's ID to avoid matching.

The required master-reference geography must already be available in the target. If no matching geography is found, the importer assigns an invalid boundary reference for Fusion's foreign-key validation to reject. Diagnose the target geography and its descriptors through the governed Data Loader recovery workflow; do not invent an ID or add a direct lookup fallback.

The importer selects the first returned geography and does not explicitly reject multiple matches in this resolution helper. Preserve complete geography context and do not describe import completion as proof of a unique match. This skill adds no lookup, ID conversion or duplicate-resolution rule of its own.

## Defaults and Reference Resolution

This skill applies no additional defaults. Preserve explicit physical values and blanks; let the governed Data Loader/Fusion workflow apply its supported defaults.

Boundary and associated-geography inputs require an unambiguous geography context. This skill defines no display-value-to-ID resolver. Use the supported FSM workflow or provide the required physical input; do not guess an identity or call an undocumented endpoint.

## Input Review Scenarios

| Scenario | Expected review result |
|---|---|
| A supplied zone label differs from its code | Keep the two fields distinct and inspect linked identifiers; no automatic name-to-code derivation. |
| Same geography name appears in multiple contexts | Request the intended geography context; do not pick the first match. |
| A change would make all GeographyUse values SHIPPING | Preserve MASTER_REF relationship/range contexts and request a scoped correction. |
| A working package changes a zone name but leaves its child parent reference unchanged | Identify the linkage inconsistency for governed validation; do not silently rewrite or guess the target identity. |
| A bounded zone type is moved between environments | Retain its populated exported boundary ID and matching descriptors; FSM replaces that ID after target geography resolution. |
| A target-specific boundary ID is provided without its descriptors | Explain that the populated ID still triggers descriptor-based resolution; preserve the complete FSM boundary record. |
| The target lacks the referenced master geography | Use the Data Loader failure diagnostic to correct the target geography or descriptors; do not substitute an ID or clear the boundary. |
| A zone type is bounded by a selected state within a country | Preserve the state boundary identity and its country hierarchy descriptors; do not reduce the boundary to the country automatically. |
| An existing permitted geography-level definition must be deactivated | Use the relationship definition’s inactive representation, Status=I, rather than Boolean N; process the change through the governed workflow. |
| Postal-code ranges are disabled | Preserve PostalCodeRangeFlag=N; do not confuse this field with allowed geography levels. |
| A hierarchy CSV has only its header | Preserve the supplied package structure; do not generate rows or drop the member based only on its lack of rows. |
| Input uses yes/no for a physical flag or requests an unspecified end-date default | Return the unsupported transformation and request the supported physical value. |
| FSM returns a relationship/range error after partial success | Preserve successes and the redacted diagnostics; reconcile through the executor before any approved retry. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SHIPZONE.CHECK_INPUT_REPRESENTATION | decision | 10 | validate_input | valid->SHIPZONE.RETURN_INPUT_READY;unresolved->SHIPZONE.CLASSIFY_ISSUE | none | stop | Apply Field Validation to requested physical-input transformations; do not run backend or target-data validation. Apply only the defined physical-input contract; delegate target-data validation to Data Loader/Fusion. |
