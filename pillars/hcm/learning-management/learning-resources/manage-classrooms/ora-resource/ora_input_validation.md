# Manage Classrooms Input Validation

For `operation=update`, use the approved [maintenance contract](../../references/classroom-maintenance.md)
and `classroom_maintenance.normalize_changes`: require a stable existing ID/number,
validate changed fields only, preserve omissions, reject Set/identity/address
edits and unsupported explicit clears/DFF mappings. The create required-field
rules below do not require re-entry of unchanged values.

## Source Basis

- Apply this task's packaged input, reference, readiness and execution contracts.
- Oracle HCM Data Loading Business Objects, Guidelines for Loading a Learning Classroom Resource.
- Oracle HCM Data Loading Business Objects, Guidelines for Loading Training Suppliers to Oracle Learning.
- Oracle Help, Create a Classroom for Your Oracle Learning Catalog Resources.
- Live tenant Data Loader metadata and UCM template for the `learningClassrooms` discriminator and component.

## Data Loader Source Intake

All classroom creation uses `core.data-loader`, including one classroom. Do not ask for a classroom count, a single-or-bulk choice, or a REST-versus-Data-Loader route choice.

| Source state | Required action | If Missing or Invalid |
|---|---|---|
| Readable `.xlsx` supplied | Validate each populated root row against live `learningClassrooms` metadata | Block only invalid rows and report their corrections |
| Readable `.dat` or validated ZIP supplied | Validate the DAT structure and attributes against live `learningClassrooms` metadata | Block artifact preparation until the DAT is valid |
| Natural-language values with no source file | Normalize supplied rows directly; generate the business-friendly XLSX only when a template is actually needed | Request DAT only when the customer explicitly asks for DAT |

The normalized populated root rows define the creation scope. Never implement classroom creation as direct or repeated REST POST requests.

## Field Collection Contract

| Business Field | Data Loader Attribute | Classification | How the User Can Populate It | Lookup or System Population | If Omitted or Invalid |
|---|---|---|---|---|---|
| Classroom title | Title | Required | Enter exact classroom title | None; preserve user text and trim outer whitespace only | Block; never derive or recommend a title |
| Description | Description | Required at submission | Enter description, or explicitly accept exact Title as the one-time default | Local documented default after explicit acceptance | Block until entered or default acceptance is recorded |
| Existing location | LocationId or LocationCode | Required | Enter or select location ID, code, or name | resolve_classroom_location fills one stable key and verified display or address | Block on no match, ambiguity, inactivity, or missing address details |
| Classroom owner | OwnedByPersonId or OwnedByPersonNumber | Advanced optional; do not prompt | Retain only when explicitly supplied | resolve_classroom_owner fills one stable person key when retained; never infer the logged-in user | Omit when absent; correct or remove an unresolved supplied value |
| Data Loader identity | ClassroomResourceNumber, or SourceSystemOwner plus SourceSystemId | Advanced optional; not required for an ordinary create | Supply only for an explicit integration or migration mapping | validate_classroom_resource_contract confirms any supplied key columns; never manufacture an identifier | Omit all identity columns when unused; if any are supplied, block the retained mapping until one supported strategy is complete |
| Seating capacity | Capacity | Recommended, optional | Supply a whole number when useful | No lookup; capacity is not record count | Omit when absent; reject decimals or unreadable supplied values |
| Contact person | ContactId or ContactNumber | Recommended, optional | Supply a supported person identifier when useful | resolve_classroom_contact fills one stable person key and display value | Omit when absent; correct, select, or remove an unresolved supplied value |
| Training supplier | TrainingSupplierResourceId or TrainingSupplierResourceNumber | Recommended, optional | Supply a verified resource ID or number; name resolution requires a supported contract | resolve_training_supplier verifies the retained reference | Omit when absent; block an unverified retained value until corrected or removed |
| Set | SetCode | Conditional; offer when Set assignment applies | Enter or select set code, ID, or name | resolve_classroom_set fills SetCode | Block on no match or ambiguity; never default the Set |
| Descriptive flexfield context | FLEX:WLF_RESOURCE_DFF and context discriminator columns | Conditional | Select a configured context or choose no context when permitted | validate_classroom_resource_contract discovers available DFF contexts and columns | Block when a configured mandatory context is missing or invalid |
| Descriptive flexfield segments | fawqaWlfResourceDff, learnDffResChrac, learnDffResDate, learnDffResNum, and tenant-exposed segment columns | Conditional | Enter values for the selected context | validate_classroom_resource_contract supplies live segment names, types, and requiredness | Block only missing or invalid mandatory segments; omit unused optional segments |
| Initial status | Status | Optional only when live metadata defines accepted create values | Select an accepted value or choose Fusion default | validate_classroom_resource_contract must provide the accepted create values | Omit the column when accepted values are not documented; never guess Active or Inactive |
| Advanced source references | SourceType, SourceId, SourceRefTableName, SourceRef001 through SourceRef010 | Advanced conditional | Supply only from an explicit integration or migration mapping | validate_classroom_resource_contract confirms columns; no business-value lookup | Do not prompt in normal interactive creation; reject an incomplete or undocumented mapping |
| System-generated values | ClassroomResourceId, GUID, audit fields, availability, derived display values | System generated or read-only | Not user populated | Fusion generates or returns them | Never request or send them unless live metadata explicitly makes a field writable for this operation |
| Related materials | Not part of the validated learningClassrooms component | Separate workflow | Collect only when a supported post-create material workflow is selected | No classroom-load mapping | Do not include in the learningClassrooms artifact |
| Manually entered location address | Not part of the validated learningClassrooms loader contract | Unsupported in this workflow | Select or create a reusable HCM Location | The Locations dependency owns address creation | Block and require an existing validated HCM Location |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Data Loader source | Valid friendly Excel intake, technical Excel/DAT source, or internally mapped source | Block artifact preparation | Parse friendly headers or validate the technical source; generate only the business-friendly XLSX for customer entry | Every request | validate_classroom_resource_contract |
| Classroom identity | User-provided Title | Block the row before proposal | Ask for the title; never derive or recommend it | Every row |  |
| Description | User description, or exact Title after explicit one-time default acceptance | Block creation | Ask for a description or explicit acceptance of the documented default | Every row |  |
| Existing location | One accessible active HCM Location with address details | Block the row | Search by location name, code, or ID and delegate to Manage Locations and require selection for name searches, including one result | Every row | resolve_classroom_location |
| Optional owner | One uniquely resolved worker when explicitly supplied | Omit without prompting | Resolve a supplied owner or allow correction/removal; never infer the logged-in person | Owner is supplied | resolve_classroom_owner |
| Tenant-required configuration | Required Set and descriptive flexfield values | Block creation | Discover live fields and request only configured mandatory values | Tenant metadata makes the value mandatory | validate_classroom_resource_contract |
| Optional-field preservation | Supplied optional fields | Omit absent optional values without prompting | Preserve supplied data; validate retained values or obtain explicit removal/deferral for unsupported values | Before Data Loader artifact preparation |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Every classroom create request | Select the Data Loader route | Validate the exact `learningClassrooms` metadata and Excel or DAT source | validate_classroom_resource_contract |
| Location text, code, or ID is supplied | Require one active accessible location with address details | Fill LocationId or LocationCode, or request correction or selection | resolve_classroom_location |
| Owner is supplied | Resolve exactly one accessible worker for the owner role | Fill OwnedByPersonId or OwnedByPersonNumber | resolve_classroom_owner |
| Contact is supplied | Resolve exactly one accessible worker for the optional contact role | Fill ContactId or ContactNumber; never copy the owner without user intent | resolve_classroom_contact |
| Set is applicable or supplied | Require one accessible set | Fill SetCode or request correction or selection | resolve_classroom_set |
| Supplier is supplied | Require one accessible verified supplier and Active status when the lookup can return status | Fill supplier ID or number, remove the optional value, or remain blocked | resolve_training_supplier |
| DFF, Status, key, or advanced reference fields are supplied | Validate each column, type, requiredness, and accepted value against live metadata | Keep validated fields; request correction or omit optional unsupported fields | validate_classroom_resource_contract |
| Ad hoc address is supplied | Current Data Loader contract has no mapped address columns | Preserve unsupported input; offer reusable-location creation only as a separately chosen and approved alternative |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Data Loader source | Accept friendly `.xlsx`, existing technical `.xlsx`, `.dat`, or a validated ZIP containing DAT; generate the pillar-local business-friendly XLSX when no source exists | Every request | validate_classroom_resource_contract |
| Row scope | Use the normalized populated root rows as the creation scope; do not require a separate count declaration | After source parsing | validate_classroom_resource_contract |
| Title | Require a nonblank user-provided value; trim outer whitespace only | Every row |  |
| Description | Require nonblank text after any approved default is applied | Every row before artifact preparation |  |
| Location | Require exactly one LocationId or LocationCode whose location is active and has address details | Every row | resolve_classroom_location |
| Owner | Keep only one uniquely resolved OwnedByPersonId or OwnedByPersonNumber | Owner is retained | resolve_classroom_owner |
| Loader key | When any identity field is supplied, require exactly one complete supported strategy; source-system owner and ID are a pair. Otherwise omit all identity columns. | Any loader identity field is supplied | validate_classroom_resource_contract |
| Capacity | Accept a whole number only; never round or truncate a decimal | Capacity is supplied |  |
| Contact | Keep only a uniquely resolved ContactId or ContactNumber | Contact is retained | resolve_classroom_contact |
| Supplier | Keep only a verified TrainingSupplierResourceId or TrainingSupplierResourceNumber | Supplier is retained | resolve_training_supplier |
| Set | Keep one resolved SetCode | Set is applicable or supplied | resolve_classroom_set |
| Flexfields | Validate context, column, type, and configured requiredness from current metadata | Any DFF value is supplied or required | validate_classroom_resource_contract |
| Status | Include only when current metadata documents an accepted create value | Status is supplied | validate_classroom_resource_contract |
| Advanced references | Require an explicit integration mapping and complete related values | Any SourceType, SourceId, or SourceRef field is supplied | validate_classroom_resource_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.VALIDATE_INPUT | step | 1 | validate_input | valid->CL.RESOLVE_REFERENCES;invalid->CL.BLOCKED;failure->CL.FAILED | none | stop | After a valid supplied or generated Data Loader source is available; validate required and retained optional fields without requiring explicit Skip for omissions |
