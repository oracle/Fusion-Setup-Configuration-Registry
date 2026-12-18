# Courses Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Applicable profile and CAP readiness | Resolve applicable effective/configured profile values through the shared owner, validate existing CAP through its integrated read workflow, and retain separate migration, assignment-management, intended-role and learner-audience gates |
| 2 | Target contract | Use the matching raw Describe for methods, finders, writable fields, copy, children, defaults, lookup routes, and DFF context |
| 3 | Current course and person state | Resolve exact course and any required owner, instructor, or facilitator identities |
| 4 | New child eligibility | For only rows that add or replace a child, require authoritative eligibility and exclusivity evidence |
| 5 | Lifecycle readiness | Resolve exact status/mapping and supported transitions; assignment impact is operation-specific, not universal for activation |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CRS-DEP-EARLY-PREFLIGHT | Signed-in operation access and applicable foundations | Yes | Immediately after intent normalization; captured-input validation before exact approval | Lookup | task behavior contract and task-owned references/access-contract.json and foundation-contract.json | resolve_course_preflight | Functional grants, object scope, learner audience, HCM person scope and loader access are independent | Proposals may retain unresolved evidence; missing, unverified or unsupported required checks block execution approval; only loader_access and the bounded Course audience assessment under their documented compatibility policies may continue with their warnings | Source, evidence time, affected row/scope, status and next action |
| CRS-DEP-READ-CONTRACT | learningCourses target read schema | Yes | Identity, validation, preview, or reconciliation | Satisfied | Supplied raw target Describe: 15 nodes, 307 attributes, 46 LOV-decorated attributes, 252 queryable attributes | | Exact finders, fields, children, links, defaults, and lookup routes are confirmed for the described target | Refresh after a target or release change | Identity, fields, child resources, lookup routes, defaults, and WLF_LEARNING_ITEM |
| CRS-DEP-FIELD-UPDATE | Draft/Active field update snapshot | Yes | Existing parent field update | Lookup | Current Course metadata, exact state/impact and field LOVs | resolve_course_field_update_snapshot | Draft/Active Public fields or Private CAP/visibility scope, impact and supported sparse field mapping must be established | Collect request-bound snapshot and validate exact PATCH bytes before approval | Identity, baseline, complete field-specific impact, mappings, applicable source-backed access effects and complete enabled/effective LOV evidence |
| CRS-DEP-PARENT-IDENTITY | Parent-only generated identity recovery | Yes | One new numberless Course without activities | Lookup | Functional-owner title uniqueness clarification 2026-10-09 and references/parent-only-create.md | resolve_course_parent_identity_recovery | A successful row count does not identify the created Course | Require the current zero-match baseline and exact numberless Draft artifact with approved Public or Private visibility before approval | Request-bound title baseline, supported read contract and current mapping |
| CRS-DEP-WRITE-CONTRACT | learningCourses write and copy contract | Yes | Create, update, copy, activate, or retire | Satisfied | Supplied raw target Describe declares POST, PATCH, and exact copy action | | Supported writes and copy parameters are known; parent/activity DELETE is absent and upsert is not exposed | Select an explicit supported operation | Method/action, writable fields, parameters, and returned item link |
| CRS-DEP-IDENTITY | Existing course identity and duplicate evidence | Conditional | Create collision check or non-create operation | Lookup | Exact target finders and returned item links | resolve_course_identity | Identity must not rely on title or a manufactured opaque hash | Supply an exact number or technical ID | Exact identity, current state, item link, and fingerprint |
| CRS-DEP-OWNER | Owner or coordinator person identity | Conditional | A person label must become a writable identifier | Lookup | Oracle Workers or Public Workers read contract | resolve_course_owner | Display labels may be ambiguous and are not writable technical identities | Prefer person ID/number or exact work email | Person ID, person number, display name, and evidence |
| CRS-DEP-DEFAULT-INSTRUCTORS | Default instructors | Conditional | One or more instructors are supplied or changed | Lookup | Supplied learningInstructors Describe and ORA_WLF_LI_STATUS lookup | resolve_course_default_instructors | Every instructor must resolve exactly and be active | Supply exact instructor numbers and an approved request representation | Instructor identities, status evidence, links, and readback values |
| CRS-DEP-FACILITATOR-TYPE | Default facilitator type | Conditional | Facilitator type or number is supplied | Lookup | Course commonLookupsLOV for ORA_WLF_FACILITATOR_TYPE | resolve_course_facilitator_type | The enabled meaning selects the owning resource | Supply an exact type and number | Enabled code, meaning, and routing category |
| CRS-DEP-FACILITATOR | Default facilitator reference | Conditional | A facilitator number is supplied | Lookup | Supplied learningInstructors or learningTrainingSuppliers Describe selected by facilitator type | resolve_course_default_facilitator | Instructor and Training Supplier identities have different authorities | Resolve the type first and then one exact active number | Facilitator type, ID, number, name/title, status, and link |
| CRS-DEP-MEMBERSHIP | Current activities and assignment impact | Conditional | Existing course validation, update, activation, copy, or retirement | Lookup | Confirmed activities child, metrics, whereUsed, and changeRequests | read_course_memberships | Current impact must be refreshed, but it is not new-child eligibility evidence | Resolve the current course before preview | Membership, assignments, schedule, metrics, usage, and change-request state |
| CRS-DEP-CHILDREN | Existing SPL/Event selector eligibility and retained membership | Conditional | Course create/update includes activity intent, even with omitted/false new_children | Lookup | Oracle findItemsToAddToCourse specialist search and exact selected SPL/Event owner identity; offline implementation, pod acceptance pending | resolve_course_spl_eligibility | Existing activities only establish retained membership; complete exact selector results establish selection, not association authorization | Preserve per-candidate findings; block missing/unverified selection and unsupported child operations | Bound exact identities, status/type, complete selector pages and current target membership |
| CRS-DEP-ASSOCIATION | Association execution contract | Conditional | New or unsupported child changes are requested | Lookup | Current Course UCM, canonical Describe and LOCAL/PARENT keys through core Data Loader | resolve_course_loader_registration | Eligibility, mapping and exact final bytes are separate gates; support existing Draft/Active Course SPL/Event additions with applicable impact or one new numberless Draft Course with eligible Draft/Active SPL additions or exactly one eligible Draft/Active Event addition and current CourseImportKey mappings; mixed kinds and multiple Events block only combined creation; existing Active association permits eligible mixed additions | Run course_association_contract or course_combined_create and the matching explicit Course checker mode before handoff | Exact parent binding, every requested child row and request-bound eligibility |
| CRS-DEP-LIFECYCLE | Lifecycle value and transition | Conditional | Activate or retire | Lookup | commonLookupsLOV for ORA_WLF_ELEARNING_STATUS plus supported transition rules | resolve_course_lifecycle_values | Current enabled values and transition eligibility must be live-validated | Resolve before preview | Current status, target status, enabled evidence, and transition |
| CRS-DEP-EXTENSIBILITY | Target DFF segments | Conditional | Every proposed create or update, even without supplied custom values | Verify | Saved Describe confirms WLF_LEARNING_ITEM and WLF_LI_COURSE; current metadata supplies segments | resolve_course_dff | Segment names and loader mappings must be target-confirmed; DFF write encoding remains blocked | Resolve exact current segments and values | Context, segment identifier, and value |
| CRS-DEP-DATALOADER | Data Loader BC REST registration and operation | Yes | Any create or update mutation | Lookup | Current core.data-loader business-object registration, template, component, attribute, and operation metadata | resolve_course_loader_registration | Taxonomy mapping and REST availability do not prove a current loader registration or operation | Correct the learningCourses registration or use only an explicitly documented Direct REST exception whose loader operation is proven unsupported | Registration discriminator, exact business object, template, components, attributes, selected operation, and metadata fingerprint |
| CRS-DEP-PROFILE-OPTIONS | Applicable applicable profile options | Conditional | A profile trigger in ora_design_enforcement.md applies | Lookup | Application Profile Option Foundation shared service | read_course_profile_options | Each triggered effective/configured setting and prerequisite must be resolved before proposal or dependent work | Read applicable values; omit satisfied options from the dialog; include exact changes in approval and readback | Code, trigger, scope, values, prerequisite status and evidence timestamp |
| CRS-DEP-CAP-READINESS | Applicable CAP readiness | Conditional | CAP reference, private access, default CAP or unified listing is requested | Lookup | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles supported read workflow | resolve_course_cap | The CAP identity and active state must be validated through its owner | Use the integrated CAP read workflow; verify intended-administrator access separately | Verified CAP identity, state, visibility, processing, timestamp and separate access evidence |
| CRS-DEP-AUDIENCE | Person, User Group or mixed audience additions | Conditional | Explicit audience intent requires the standalone audience-only workflow after verified Private Course resolution | Lookup | ../references/private-audiences.md | resolve_course_audiences | Require unique directory identities, current independent audience-create access and exact standalone loader registration; preserve current members | Missing/denied/stale evidence blocks; removal/replacement remain unsupported | Exact Course identity, resolved selections, baseline membership, schema and access evidence |
| CRS-DEP-RECONCILIATION | Learner-assignment reconciliation | Conditional | An approved change requires reconciliation of existing learner assignments | Blocked | the task behavior contract requires a separate approved plan; execution method/schema and assignment verification remain in backlog LC-RECONCILE |  | Metrics and change-request reads do not initiate learner-assignment reconciliation | Capture affected active/completed counts and explicit decision; block the dependent mutation until the supported reconciliation operation is available | Before/after impact, approved decision, supported action and payload, history preservation and assignment readback |
| CRS-DEP-REFERENCES | Other supplied packaged-rule references | Conditional | Skills, qualifications, questionnaires, certificates, currencies, related learning or people lack a declared resolver | Blocked | packaged field/reference validation; backlog LC-REFERENCES |  | Do not infer reference validity or serialization from display text | Use a declared authoritative resolver or block only the affected requested field/row | Unique active accessible reference and writable field contract |

## Dependency Classification

For parent writes, the agent must run the course-local checker described in
[the write contract](../references/course-write-contract.md) during preapproval.
Record current loader capability failures under CRS.CHECK_DEPENDENCIES. An
eligible offline result does not discharge privilege, lookup, child, audience,
reconciliation, or other missing-contract gates. In particular, a mapped
effectiveOf field does not certify default-date processing on the target.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | All dependencies applicable to the selected rows and operation are exact | Read-only lookups may run; mutation still requires approval |
| Row Blocked | A dependency applies to only some rows | No for those rows; unaffected valid rows may continue |
| Operation Blocked | A required contract, lifecycle, assignment, or approval condition is unresolved | No for that operation |
| Not Required | A conditional dependency does not apply | No lookup needed |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before live-session approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted loads enter automatic status monitoring every 30 seconds
for at most 30 minutes and then perform declared readback, unless submit-only
was requested. Honor stop requests; resume the same receipt without resubmission.
Existing separately declared Direct REST exceptions retain their own gates;
these Course extensions add no Direct REST fallback.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.CHECK_DEPENDENCIES | decision | 2 | resolve_dependency | ready->CRS.RESOLVE_REFERENCE;not_required->CRS.RESOLVE_REFERENCE;blocked->CRS.HANDLE_ERROR | CRS.VALIDATE_INPUT | stop | Applicable dependencies are evaluated per selected Course row |

## Description and captured-input gate

Apply [the Courses write contract](../references/course-write-contract.md). Preserve
short/long intent separately and reject derived plain-description writes regardless
of Describe flags. The [Course session workflow](../references/session-workflow.md)
validates Core’s captured records/native sources against independently resolved intent
and all business checks before final readiness and Task Hook approval. Record actual
findings under this resource’s validation/dependency/design node. No dummy hash or
omitted final gate is permitted. Legacy archive checks are for investigation only.

## Bounded field updates

Draft/Active field updates require resolve_course_field_update_snapshot. It combines exact identity, complete membership/usage/change requests and counts, field-specific impact findings when nonzero for learner-impacting fields; CAP/visibility-only changes use their administrative contract, current mappings and enabled/effective returned LOVs; separate access and CAP gates remain.
See [the field update contract](../references/field-update.md).

Current Course extension behavior and remaining blockers are defined in the
[capability matrix](../references/capability-matrix.md) and
[field maintenance contract](../references/field-update.md). Apply these conditions
under this file's existing task nodes; no additional transport or approval owner is introduced.

## Course CAP replacement

Creation and scalar maintenance qualify default and custom CAPs through
[CAP integration](../references/cap-integration.md). Custom Everyone and Contributors
only profiles require Active state and successful processing plus independent
Course permission and CAP scope. Preserved CAPs must match the exact Course snapshot.

CAP replacement requires separate current-Course authority and destination eligibility,
exact CAP owner reads and current writable loader mapping. The destination must be
Active and processed, or satisfy the explicit-null Active system-default contract;
the Draft-create processing exception does not apply. Use
[CAP replacement](../references/cap-replacement.md); root processing is not proof
of effective contributor membership. Negative findings also block no-ops.

## Private CAP-only preservation

Apply private_cap_preservation independently of scope flags. Bind fresh target metadata and source-backed expectations; controlled acceptance separately verifies UI audiences. Do not request routine user-authored audience pass flags. An existing Private baseline is distinct from audience management. See [Private CAP replacement](../references/private-cap-replacement.md).

## Course Copy execution

For Copy, use the [source-qualified Copy workflow](../references/copy-course.md)
and its separate live approval session. Its copy snapshot owns exact action
parameters, source/destination scope, title baseline, current route qualification
and fixed copy effects; parent PATCH and Data Loader capture checks do not apply.
No source activities or learner assignments are copied. Preserve uncertain
attempts because the server can commit the Course before profile copying fails.

## Additive Course audience load

For Person, User Group or mixed additions, use `course_audience_load.py` and the
[Private Course audience contract](../references/private-audiences.md). This supersedes backlog-only guidance for additions.
Resolve the exact Private Course, Course update permission and current CAN_EDIT
hint separately from CAP scope. Use an exact audience-create allow audit or the
source-backed role mapping when available; otherwise disclose unverified write
privileges through the Course-only Fusion-enforcement assessment. Invalid audits,
explicit denials, failed reads and unresolved identities still block. Validate only the missing standalone audience rows through Core,
obtain its one live approval, retain the receipt and verify all preexisting and
selected memberships. Unsupported removals/replacements remain blocked.
