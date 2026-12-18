# Manage Classrooms Dependency Readiness

For `operation=update`, the [maintenance contract](../../references/classroom-maintenance.md)
requires current same-request foundation evidence and uniquely accessible existing
identity. Recheck changed references only. Shared-address/new-Location work is a
separate provider handoff; it cannot waive the classroom booking-impact blocker.
No creation duplicate gate applies to the selected existing resource.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Data Loader contract | Discover registered `learningClassrooms` columns, keys, requiredness, DFF definitions, accepted values, and the current template |
| 2 | Data Loader source | Parse friendly Excel or validate technical Excel/DAT, then map friendly business rows to the live registered schema internally |
| 3 | Location | Delegate discovery to Manage Locations, present Select/Refine/Create options, and verify one selected or created active/effective accessible location with usable address through locationsLov |
| 4 | Optional and conditional references | Resolve retained Owner, Contact, Training Supplier, and applicable Set; absent optional values need no explicit Skip |
| 5 | Existing classroom identity | When an explicit integration or migration classroom number is retained, require a zero-match findByClassroomNumber collision check; for every ordinary create, collect same-title candidates through findByKeyword and treat them as informational |
| 6 | Artifact readiness | Map only attributes supported by current Data Loader metadata; validate a Data Loader identity strategy only when the user explicitly supplied one |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CL.CONTRACT | Live Data Loader schema | Yes | Every request | Lookup or Blocked | Fusion Data Loader metadata and UCM template | validate_classroom_resource_contract | Prevents use of a stale or unregistered discriminator | Correct fields and keys to the live learningClassrooms contract | Validated field catalog and loader source schema |
| CL.SOURCE | Data Loader source | Yes | Every request | Verify or Blocked | Friendly Excel intake or supplied technical Excel/DAT source | validate_classroom_resource_contract | Establishes a UI-aligned intake and immutable internal source without exposing raw schema | Correct the friendly business fields or supply a valid technical source | Validated friendly mapping and `.xlsx`, `.dat`, or ZIP technical artifact |
| CL.LOCATION | Classroom location | Yes | Every row | Provider Search, Selection, Verification, or Blocked | Manage Locations search plus selection or exact key and fresh classroom readback | resolve_classroom_location | Requires verified active/effective accessible location with usable address | Select, refine or create even when matches exist; retain classroom details | Verified LocationId or LocationCode |
| CL.OWNER | Optional classroom owner | No | Owner is supplied | Lookup or Blocked | User-provided owner identity | resolve_classroom_owner | Prevents an incorrect retained owner reference | Select one accessible worker, correct the value, or remove the owner | OwnedByPersonId or OwnedByPersonNumber |
| CL.CONTACT | Optional contact | No | Contact is supplied | Lookup or Blocked | User-provided contact identity | resolve_classroom_contact | Prevents an incorrect person reference | Select, correct, or remove the contact | ContactId or ContactNumber |
| CL.SUPPLIER | Optional training supplier | No | Supplier is supplied | Lookup or Blocked | User-provided verified supplier identifier | resolve_training_supplier | Prevents an unverified supplier reference | Supply a verified ID or number, or remove the supplier | TrainingSupplierResourceId or TrainingSupplierResourceNumber |
| CL.SET | Accessible reference-data set | Conditional | Set is applicable or supplied | Lookup or Blocked | User-provided set code, ID, or name | resolve_classroom_set | SetCode must identify one accessible set and must not be guessed | Select one set or remove it only when the tenant does not require it | SetCode and proposal display values |
| CL.KEY | Optional Data Loader identity | No | Any loader identity field is supplied | Verify or Blocked | Explicit integration or migration mapping | validate_classroom_resource_contract | A retained optional identity must use one complete supported strategy | Supply an exact resource number, supply both SourceSystemOwner and SourceSystemId, or remove all identity fields | Validated key columns and values, or confirmed omission |
| CL.EXISTING_NUMBER | Existing classroom with the supplied stable number | Conditional | ClassroomResourceNumber is retained | Lookup or Blocked | Explicit integration or migration classroom number | resolve_existing_classroom_by_number | Prevents creating another classroom with the same stable business number | Use the existing classroom, provide a different supported number, or omit the optional number for an ordinary create | Existing classroom identity or verified zero-match evidence |
| CL.EXISTING_TITLE | Accessible classrooms with the supplied Title | No | Every ordinary create after Title validation | Lookup or Warning | User-provided Title | resolve_existing_classroom_by_keyword | Surfaces likely duplicates without treating Title as a unique key | Review same-title candidates and choose use existing or create another; an unavailable informational lookup is a warning, not a readiness override | Same-title candidate evidence or a disclosed lookup warning |
| CL.DFF | Classroom descriptive flexfields | Conditional | A DFF context is configured, required, or supplied | Verify or Blocked | Live metadata plus user values | validate_classroom_resource_contract | Tenant-specific mandatory segments must be present and type-correct | Select a context and supply required segments; omit optional unused segments | Context and validated segment columns |
| CL.OPTIONAL_DECISIONS | Optional-field preservation | No | Optional values are supplied | Verify or Blocked | User-supplied values |  | Prevents silently discarding supplied data | Correct invalid values or explicitly remove/defer unsupported optional input; absent optional fields need no question | Preserved values and disclosed omissions |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every mandatory or conditional dependency is resolved; an unavailable optional title-collision inspection is disclosed as a warning | Yes |
| Source correction required | The supplied or generated Data Loader source is missing or invalid | No |
| Selection required | Multiple location, person, supplier, or Set choices remain | Lookup yes; create no |
| Optional value omitted | An optional field was not supplied and is not configured as required | Does not block creation |
| Blocked | A mandatory dependency, key, configured DFF, retained optional value, or contract is missing or invalid | Lookup yes; create no |

## Locations Setup Provider Handoff

Manage Locations owns discovery for every classroom location request and owns separately approved reusable-location creation. Preserve the classroom while the user selects a candidate, refines the search, or chooses creation, including when matches exist. Provider return must retain the same environment/project and stable identity with active/effective address evidence. Only independent classroom locationsLov readback can change CL.LOCATION to Satisfied.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.CHECK_DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->CL.APPLY_DEFAULTS;selection_required->CL.BLOCKED;blocked->CL.BLOCKED;failure->CL.FAILED | CL.RESOLVE_REFERENCES | stop | After the Data Loader contract, source, location, duplicate, and optional-reference checks complete |
