# Manage Classrooms Design Enforcement

For `operation=update`, enforce [Classroom maintenance](../../references/classroom-maintenance.md):
PATCH-only exact converted archive, one stable existing classroom ID, no extra
rows/children, current foundations, immutable Set and before/after comparison.
Booking-sensitive changes, unverified DFF update mappings and clears block before
preflight. Approval binds the archive and separate material operation list.
Never use the create-only restrictions below to reroute maintenance to POST.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Enforce Data Loader creation | Use `core.data-loader` for one or many rows; never ask for or offer a REST creation route |
| 2 | Preserve user input | Keep the user-provided Title; validate loader identity fields only when the user explicitly supplies them |
| 3 | Enforce mandatory references | Require one existing active location with address details per classroom |
| 4 | Preserve optional input | Omit absent optional values without questions; validate retained values and require correction or explicit removal/deferral for invalid or unsupported supplied data |
| 5 | Validate conditional and advanced data | Enforce Set, DFF, key-pair, and explicit integration-mapping requirements |
| 6 | Build Data Loader proposal | Show every field, provenance, loader attribute, lookup result, default, Skip, warning, blocker, and exact Data Loader action |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every classroom creation request | Blocker | validate_classroom_resource_contract | Direct REST POST, a browser create, or an executor choice is proposed | Use `core.data-loader` with the registered `learningClassrooms` business object | Yes |
| Every supplied or generated source | Blocker | validate_classroom_resource_contract | Friendly Excel has unknown/duplicate/missing required columns, or the mapped technical source is unavailable or invalid | Correct the business fields or regenerate the friendly XLSX; never expose the raw technical template as the fix | Yes |
| Every classroom row | Blocker |  | Title is blank or derived | Require a user-provided Title | Yes |
| Any loader identity field is supplied | Blocker | validate_classroom_resource_contract | The retained optional identity is incomplete or unsupported | Supply ClassroomResourceNumber, supply both SourceSystemOwner and SourceSystemId, or remove all optional identity fields | Yes |
| An explicit ClassroomResourceNumber is retained | Blocker | resolve_existing_classroom_by_number | One exact existing classroom has the same stable number, the result is ambiguous, or findByClassroomNumber cannot run successfully | Use the existing classroom, provide a different supported number, or omit the optional number for an ordinary create | Yes |
| Location is evaluated | Blocker | resolve_classroom_location | Name search is unselected, discovery incomplete, or selected identity is inaccessible, inactive, ineffective or addressless | Delegate search to Manage Locations; show Select/Refine/Create and verify selection or creation through locationsLov | Yes |
| Owner is retained | Blocker | resolve_classroom_owner | Owner is inaccessible or ambiguous | Select one existing worker, correct the value, or Skip | Yes |
| Ad hoc address is supplied | Blocker |  | Current learningClassrooms load contract has no mapped address columns | Offer a separately chosen reusable-location request and verify its result | Yes |
| Capacity is supplied | Blocker |  | Value is not a whole number | Supply a whole number; never round | Yes |
| Contact is retained | Blocker | resolve_classroom_contact | Contact is unresolved or ambiguous | Select one worker, correct it, or Skip | Yes |
| Supplier is supplied | Blocker | resolve_training_supplier | Supplier identifier is unverified, inaccessible, ambiguous, or inactive | Supply a verified Active supplier ID or number, or remove it | Yes |
| Set is applicable or supplied | Blocker | resolve_classroom_set | Set is unresolved, ambiguous, or inaccessible | Select one accessible Set; never assume COMMON | Yes |
| DFF values are required or supplied | Blocker | validate_classroom_resource_contract | Context or segment is missing, unsupported, or type-invalid | Use current metadata and correct only the affected context or segment | Yes |
| Status is supplied | Blocker | validate_classroom_resource_contract | Accepted create values are not documented by current metadata | Remove Status and use Fusion default, or select a documented value | Yes |
| Optional fields are absent | Informational |  | None | Show omissions in the proposal without asking for explicit Skip; never omit a configured required field | No |
| Advanced source-reference field is supplied | Blocker | validate_classroom_resource_contract | No explicit integration mapping justifies the field or related values are incomplete | Remove it or provide the complete documented mapping | Yes |
| Related material is supplied | Warning |  | Material is not a learningClassrooms loader column | Retain it for a separately supported post-create workflow | Yes |
| Same-title candidates are inspected | Warning | resolve_existing_classroom_by_keyword | findByKeyword returns one or more exact same-title candidates | Show candidate identifiers, numbers, statuses, and location IDs; require the user to choose use existing or create another because Title is not unique | Yes |
| Title-collision inspection is unavailable | Warning | resolve_existing_classroom_by_keyword | findByKeyword returns HTTP 400 or an incompatible response | Disclose that same-title candidates were not inspected, do not claim zero matches, and continue without a readiness override | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_classroom_location | Location discovery and selected-location verification | Same-target selected or exact-key identity; fresh active/effective accessible address evidence | ora_reference_lookups.md |
| resolve_classroom_owner | Owner is supplied | Verified owner person | ora_reference_lookups.md |
| resolve_classroom_contact | Contact is supplied | Verified contact person | ora_reference_lookups.md |
| resolve_training_supplier | Supplier is supplied | Verified Active supplier | ora_reference_lookups.md |
| resolve_classroom_set | Set is applicable or supplied | Verified SetCode and display values | ora_reference_lookups.md |
| resolve_existing_classroom_by_number | When an explicit integration or migration ClassroomResourceNumber is retained and mapped to classroomNumber | Existing classroom identity or verified zero-match evidence | ora_reference_lookups.md |
| resolve_existing_classroom_by_keyword | Every ordinary create after Title validation | Same-title candidate evidence or a disclosed lookup warning | ora_reference_lookups.md |
| validate_classroom_resource_contract | Every create request | Live Data Loader schema, template columns, source format, and normalized populated rows | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CL.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->CL.READY;blocked->CL.BLOCKED;failure->CL.FAILED | CL.APPLY_DEFAULTS | stop | Before handing the exact validated Data Loader source and task context to core.data-loader |
