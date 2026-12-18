# Events Dependency Readiness

Dependency readiness is evaluated per event row. A conditional blocker affects
only a row that requests that dependency; it does not make the Events task or
unrelated Draft rows unavailable.
For create, use the [source-confirmed create contract](../references/create-contract.md)
and its offline checker. At least one scheduled activity is required even for
Draft; a create-capable root alone is not sufficient loader evidence.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Applicable profile and CAP readiness | Resolve applicable effective/configured profile values through the shared owner, validate existing CAP through its integrated read workflow, and retain separate migration, assignment-management, intended-role and learner-audience gates |
| 2 | Target capability | Use only confirmed learningEvents GET, POST, PATCH, copy, and activity contracts; reject parent deletion, finalization, and exposed upsert |
| 3 | Current event state | Resolve exact identity and applicable lifecycle, schedule, capacity, activity, metric, usage, and last-modified evidence |
| 4 | Lifecycle values | Resolve enabled values from exact commonLookupsLOV routes and apply supported transition rules before lifecycle PATCH |
| 5 | Course linkage | Resolve one exact active course when course-linked mode is selected |
| 6 | Supplier and instructor | Resolve exact active supplier and instructor identities and schedule-aware instructor availability when requested |
| 7 | Classroom | Resolve exact active classroom identity, location, availability, and sufficient capacity when requested |
| 8 | Virtual classroom | Resolve a compatible provider account and use the validation action only with an approved provider-specific contract |
| 9 | Ad hoc resources | Stop only a row requesting an ad hoc resource until an authoritative identity and availability provider is supplied |
| 10 | Extensibility | Use only WLF_LEARNING_ITEM and exact segments from current target metadata |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| EVT-DEP-EARLY-PREFLIGHT | Signed-in operation access and applicable foundations | Yes | Immediately after intent normalization; final artifact validation before exact approval | Lookup | task behavior contract and task-owned references/access-contract.json and foundation-contract.json | resolve_event_preflight | Functional grants, object scope, learner audience, HCM person scope and loader access are independent | Proposals may retain unresolved evidence; missing, unverified or unsupported required checks block execution approval; only loader_access assessed under the documented compatibility policy may continue with its warning | Source, evidence time, affected row/scope, status and next action |
| EVT-DEP-DATALOADER | Data Loader BC REST registration and operation | Yes | Any create or update mutation | Lookup | Current core.data-loader business-object registration, template, component, attribute, operation and parent-child mapping evidence | resolve_event_loader_registration | Core validates registration, mapping, target binding and the prepared archive; Events validates the linked parent and required activity rows against business intent | Use the core preflight envelope and artifact facts before approval/upload; reject missing activities or mismatched parent references | Registration discriminator, exact business object, template, components, attributes, operation, core preflight envelope, archive checksum and metadata fingerprint |
| EVT-DEP-ROUTE | learningEvents capability | Yes | Every row | Satisfied | Public Oracle REST guidance plus sanitized raw target Describe with 21 nodes, 365 attributes, 56 LOV-decorated attributes, and 283 queryable attributes | | Supported methods, exact finders, copy, activity CRUD, required/defaulted fields, and LOV routes are confirmed | Select only a documented operation | Selected route and supported operation |
| EVT-DEP-STATE | Current event state | Conditional | Duplicate checking, a non-create operation, learner-impact validation, stale-state recheck, or readback is required | Lookup | learningEvents parent, activities, metrics, userActionHints, whereUsed, and server-returned links | resolve_event_identity | Preview and reconciliation require one exact current snapshot | Supply a number or ID and retain the normalized fingerprint | Identity, lifecycle, schedule, capacity, learner impact, usage, activities, links, and fingerprint |
| EVT-DEP-LIFECYCLE | Lifecycle value and transition contract | Conditional | Activate, reactivate, cancel, reschedule, close, or explicit Draft status is requested | Lookup | Exact commonLookupsLOV routes exposed by current raw metadata plus supported transition rules | resolve_event_lifecycle_values | Writable fields and lookup routes do not alone prove enabled values or an eligible transition | Resolve exact live values and task behavior contract eligibility before preview | Current status, target status, reason values, required fields, and transition eligibility |
| EVT-DEP-COURSE | Exact course linkage | Conditional | Course-linked mode is selected | Lookup | Raw target learningCourses read contract | resolve_event_course_linkage | A linked event must reference one exact active course | Supply the exact course number or ID | Course identity, returned link, status, and current-state evidence |
| EVT-DEP-SUPPLIER | Training supplier | Conditional | An activity references a training supplier | Lookup | Raw target learningTrainingSuppliers Describe with 3 nodes, 64 attributes, 3 LOV-decorated attributes, and 49 queryable attributes | resolve_event_training_supplier | A supplied training resource must be exact and active | Supply the exact supplier number | Supplier ID, number, title, status, link, and active-state evidence |
| EVT-DEP-INSTRUCTOR | Instructor identity and availability | Conditional | An activity supplies an instructor | Lookup | Raw target learningInstructors Describe with 5 nodes, 96 attributes, 9 LOV-decorated attributes, and 80 queryable attributes | resolve_event_instructor_availability | Exact active identity and complete schedule-aware evidence are required; the design-owned Resource Warning Policy decides whether a reported conflict is advisory or mandatory | Resolve the exact resource and window; preserve actual availability and capacity evidence without guessing an override | Instructor identity, status, conditional availability, supplier, provider summary, link, and schedule evidence |
| EVT-DEP-CLASSROOM | Classroom identity, capacity, and availability | Conditional | An activity supplies a classroom | Lookup | Raw target learningClassrooms Describe with 5 nodes, 142 attributes, 4 LOV-decorated attributes, and 99 queryable attributes | resolve_event_classroom_availability | Exact active identity and complete schedule-aware evidence are required; the design-owned Resource Warning Policy decides whether a reported conflict is advisory or mandatory | Resolve the exact resource and window; preserve actual availability and capacity evidence without guessing an override | Classroom identity, status, conditional availability, capacity, location, supplier, link, and schedule evidence |
| EVT-DEP-VIRTUAL | Virtual-classroom provider account | Conditional | Instructor-provider webinar delivery or account details are supplied | Lookup | Raw target learningInstructors learningVirtualClassrooms child and validateProviderUser action | resolve_event_virtual_classroom_account | Every supplied account must be exact and compatible; activation or active scheduling also requires the caller-supplied provider request and success rule | Supply the provider account and, when validation is required, the approved provider validation contract | Account identity, provider type, account states, conditional validation evidence, and meeting-template evidence |
| EVT-DEP-ADHOC | Ad hoc activity resource | Conditional | An activity requests an ad hoc resource | Blocked | Event assignment rows confirm assigned values but no approved global identity, inventory, or schedule-availability provider exists | | Assignment evidence cannot prove that a resource is globally valid or conflict-free | Remove the ad hoc resource or supply an approved provider contract in a future skill revision | Resource identity, status, quantity, availability, and conflict evidence |
| EVT-DEP-SECURITY | HCM security profile | Conditional | Visibility requires security-controlled access | Lookup | Approved HCM security-profile evidence already returned to the task context | resolve_event_security_profile | Visibility must not exceed established security | Resolve the applicable profile before preview | Exact security profile identity and evidence fingerprint |
| EVT-DEP-EXTENSIBILITY | Descriptive flexfield metadata | Conditional | Every proposed create or update, even without supplied custom values | Blocked | Current raw metadata confirms only the WLF_LEARNING_ITEM context, not portable target segment definitions | | Custom segments from another target are not portable | Defer the DFF change until exact live target segments and write support are supplied | Context, segment identifier, datatype, allowed value, and write support |
| EVT-DEP-PROFILE-OPTIONS | Applicable applicable profile options | Conditional | A profile trigger in ora_design_enforcement.md applies | Lookup | Application Profile Option Foundation shared service | read_event_profile_options | Each triggered effective/configured setting and prerequisite must be resolved before proposal or dependent work | Read applicable values; omit satisfied options from the dialog; include exact changes in approval and readback | Code, trigger, scope, values, prerequisite status and evidence timestamp |
| EVT-DEP-CAP-READINESS | Applicable CAP readiness | Conditional | CAP reference, private access, default CAP or unified listing is requested | Lookup | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles supported read workflow | resolve_event_cap | The CAP identity and active state must be validated through its owner | Use the integrated CAP read workflow; verify intended-administrator access separately | Verified CAP identity, state, visibility, processing, timestamp and separate access evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | The row's documented route and every dependency applicable to the requested operation are exact | Yes for read-only checks; mutation still needs preview and approval |
| Draft With Activation Gaps | A create-Draft row contains required scheduled activities in a supported same-operation graph but omits optional activation capacity or resource evidence | Yes for Draft create only; no activation |
| Blocked | A required identity, contract, conflict check, provider, value, or transition is unresolved for that row | No for that row |
| Not Required | A conditional dependency does not apply to the row | No lookup needed |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; verification continues through
automatic Data Loader status monitoring under the Learning contract. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.CHECK_DEPENDENCIES | decision | 2 | resolve_dependency | ready->EVT.RESOLVE_REFERENCE;draft_gaps->EVT.RESOLVE_REFERENCE;not_required->EVT.RESOLVE_REFERENCE;blocked->EVT.HANDLE_ERROR | EVT.VALIDATE_INPUT | stop | After row inputs and the selected operation are validated |
