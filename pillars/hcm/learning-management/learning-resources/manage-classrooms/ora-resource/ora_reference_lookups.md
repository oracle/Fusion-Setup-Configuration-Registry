# Manage Classrooms Reference Lookups

For `operation=update`, follow [Classroom maintenance](../../references/classroom-maintenance.md).
The existing keyword/number finders select one stable identity; a miss blocks.
GET the exact server-returned classroom item and advertised DFF/material child
collections; GET describe must advertise item PATCH. Resolve changed contacts
and suppliers using the providers below and validate status with commonLookupsLOV
LookupTypeFinder for ORA_WLF_LI_STATUS. Root writes remain Data Loader-only.
Inactivation uses [the shared capability and warning gate](../../references/resource-inactivation.md).
Unknown dependency impact requires an explicit warning and exact approval for Fusion validation.
Verified unsupported dependencies, relocation and capacity reductions remain blocked;
never treat an absent booking field as no future bookings.

Creation uses Data Loader only. The live `learningClassrooms` REST resource is read-only in this workflow and is used only through its documented finders for duplicate inspection or verification. Never convert the resource root into a blind collection scan and never issue a create POST.

## Live Lookups

Before business-detail intake, run `scripts/classroom_dff.py --output-dir <run-evidence-dir>`
from the parent Learning Resources skill. This uses the shared REST client for
`GET /hcmRestApi/resources/11.13.18.05/learningClassrooms/describe` and inspects
the exact classroom `resourcesDFF` metadata. No collection scan or write occurs.
`optional_inputs` applies only without supplied DFF values or a selected context;
omit optional inputs, not the validation step. Required, unknown, defaulted,
incomplete or context-specific metadata blocks this narrow route. Retained DFF
values still require value-set checks and live loader mappings. A passing result
does not authorize creation or replace Security, Set, page and loader checks.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_classroom_location | Every row: provider discovery, then selected-location verification | Name, name fragment, code or ID; preserved classroom and target/project | Discovery delegated to hcm.global-human-resources.locations.manage-locations via its locationsV2 contract; final verification /hcmRestApi/resources/11.13.18.05/locationsLov using findBySet;SetId={verified_location_SetId}, q=LocationId={selected_id}, and effectiveDate={requested_date} through scripts/learning_location_lookup.py | Stable identity, name, code, address, Set, active status and effective dates | Follow references/classroom-location-handoff.md in the parent skill. Select name-search candidates even when only one; exact ID/code needs no repeated selection. Verify one selected identity independently in locationsLov | Verified LocationId or LocationCode and business display evidence | Show numbered candidates and Select, Refine, Create options even when matches exist. Zero offers refinement or creation; denied/incomplete search is not zero |
| resolve_classroom_owner | Owner is retained | Owner person number, ID, full name, or work email | /hcmRestApi/resources/latest/workersLov?finder=findByWord;SearchTerms={url_encoded_search_terms}&onlyData=true&limit=100&fields=PersonId,PersonNumber,DisplayName,WorkEmailAddress | PersonId, PersonNumber, DisplayName, WorkEmailAddress | Prefer exact PersonId or PersonNumber; otherwise require explicit selection of one accessible worker | OwnedByPersonId or OwnedByPersonNumber plus owner display | Zero or many requires correction, explicit selection, or Skip |
| resolve_classroom_contact | Contact is retained | Any nonempty search string; exact person ID is a separate lookup | GET /hcmRestApi/resources/11.13.18.05/workersLov?finder=findByWord;FilterAttributes=DisplayName PersonNumber WorkEmailAddress,PrimaryAssignmentOnly=true,SearchTerms={quoted_search_literal}&onlyData=true&limit=10&offset={page_offset}&fields=PersonId,PersonNumber,DisplayName,WorkEmailAddress via parent scripts/contact_search.py | PersonId, PersonNumber, DisplayName, WorkEmailAddress | Show up to 10 server-ranked accessible matches and require selection; offer Next 10 only when hasMore=true using nextOffset; reset offset for a new string | ContactId or ContactNumber plus contact display | Zero or many requires correction, explicit selection, or Skip |
| resolve_classroom_set | Set is applicable or supplied | Set code, ID, or name | /hcmRestApi/resources/latest/hcmSetsLOV?finder=findByWord;SearchTerms={url_encoded_search_terms}&onlyData=true&limit=100&fields=SetId,SetCode,SetName,Description | SetId, SetCode, SetName, Description | Prefer exact SetCode or SetId; otherwise require explicit selection of one accessible set | SetCode plus SetId and SetName for proposal evidence | Zero or many blocks and requires correction or selection; never default COMMON |
| resolve_training_supplier | Supplier is supplied without a verified TrainingSupplierResourceId or TrainingSupplierResourceNumber | Supplier name or number | /hcmRestApi/resources/latest/learningTrainingSuppliers?onlyData=true&limit=100 | TrainingSupplierResourceId, TrainingSupplierResourceNumber, supplier title, status | Page the confirmed collection; prefer an exact resource ID or number, otherwise require explicit selection of one exact accessible Active supplier | Supplier ID or number plus display and status | Zero blocks or permits Skip; many requires selection; inactive blocks or permits Skip |
| resolve_existing_classroom_by_number | An explicit integration or migration ClassroomResourceNumber is retained | Exact classroom number; optional effective date when the caller needs date-effective evaluation | /hcmRestApi/resources/latest/learningClassrooms?finder=findByClassroomNumber;classroomNumber={url_encoded_number}&onlyData=true&limit=100 | classroomId, classroomNumber, classroomTitle, classroomStatus, classroomLocationId | Page all returned items and compare classroomNumber exactly. Zero accessible matches clears the stable-number collision gate. Title is not identity. | Existing classroom identity and display evidence, or verified zero-match evidence for the supplied number | One exact match blocks create and offers use existing or a corrected number; many exact matches is a contract or data ambiguity and blocks; zero clears only the stable-number collision gate |
| resolve_existing_classroom_by_keyword | Every ordinary create after Title validation, or whenever same-title candidates are requested | Exact user-provided classroom Title | /hcmRestApi/resources/latest/learningClassrooms?finder=findByKeyword;Keyword={url_encoded_title}&onlyData=true&limit=100 | classroomId, classroomNumber, classroomTitle, classroomStatus, classroomLocationId | Page all returned items, then retain candidates whose classroomTitle equals the trimmed supplied Title using a case-insensitive comparison. Treat matches as informational because Title is not unique. | Same-title candidate identifiers, numbers, titles, statuses, and location IDs for proposal evidence | Zero means no accessible same-title candidate was found; one or many must be shown so the user can choose use existing or create another; the result never proves global uniqueness |
| validate_classroom_resource_contract | Every create request, before source preparation and again before Data Loader approval | learningClassrooms | /hcmRestApi/resources/latest/dataLoaderBusinessObjects?finder=findDataLoaderBos plus the returned business-object, child-component, attribute, and UCM-template links | BusinessObjectId, BusObjTopDiscriminator, component discriminator, attribute names, key metadata, data types, requiredness, flexfield contexts and segments, template columns | Require exact BusObjTopDiscriminator learningClassrooms; validate every Excel or DAT column, any explicitly supplied key strategy, DFF, Status value, and advanced reference against current metadata | Supported field catalog, accepted loader columns, optional key strategy, required fields, DFF definitions, and validation evidence | No exact match, inaccessible metadata or template, or an unsupported source column blocks Data Loader preparation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A required lookup path is TBD | Stop only the operation that requires that lookup; do not invent a service path |
| Every classroom create request | Run validate_classroom_resource_contract and use `core.data-loader`; never offer or issue direct REST POST creation |
| An ordinary create has no explicit classroom number | Run resolve_existing_classroom_by_keyword for informational same-title candidates; do not manufacture or request a classroom number solely for duplicate checking |
| A caller proposes an unfiltered learningClassrooms collection GET | Refuse the request; use resolve_existing_classroom_by_number when a stable number is retained and resolve_existing_classroom_by_keyword for informational same-title candidates |
| The stable-number finder returns HTTP 400 or an incompatible response | Classify the hard duplicate check as a lookup-contract failure and block rows that retain the supplied number; do not reinterpret the result as zero matches |
| The keyword finder returns HTTP 400 or an incompatible response | Record that informational title collision inspection was unavailable, warn in the proposal, and continue without claiming zero same-title matches |
| A lookup returns 401 or 403 | Classify as authentication or authorization failure, not no-match |
| An ad hoc address is supplied | Preserve unsupported input; offer reusable-location creation only as a separately chosen and approved alternative |
| No eligible location is returned | Report verified zero matches and offer refinement or separately approved creation through Manage Locations. Authentication errors and incomplete pages are not zero. Require fresh classroom readback after selection or creation |
| A paged lookup has hasMore true | Continue with the next offset until an exact match is found or all applicable pages are evaluated; never treat the first page as complete |
| A user supplies both an ID and a code or number | Confirm that both resolve to the same record; conflicting keys block |
| An optional lookup has no documented executable contract | Offer Skip; if the value is retained, keep the row blocked rather than trusting free text |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.RESOLVE_REFERENCES | decision | 2 | reference_lookup | resolved->CL.CHECK_DEPENDENCIES;selection_required->CL.BLOCKED;blocked->CL.BLOCKED;failure->CL.FAILED | CL.VALIDATE_INPUT | stop | Resolve the Data Loader contract, each location, retained owner, retained contact, applicable Set, retained supplier, any explicitly supplied stable classroom number through findByClassroomNumber, and informational same-title candidates through findByKeyword |

## Supplier discovery and empty-result handling

Use the parent `scripts/supplier_search.py` adapter for supplier listing and selection.
Its [lookup contract](../../references/supplier-discovery.md) distinguishes a list
from a nonblank keyword search and an exact number/ID lookup. This contract replaces
unfiltered scans for supplied supplier selectors in the tables above.
An empty unfiltered response is unverified, not evidence that the account has no
suppliers. Do not diagnose missing privileges from an empty HTTP 200 response.
