# Courses Input Validation

Sources: the current task behavior contract, current target Describe metadata,
and the Oracle Worker read contract.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request identity | target environment; requested operation; row identifier | Stop the affected row before preview | Supply one exact environment, supported operation, and row identity | All requests | |
| Course definition | title; optional user-supplied number; visibility; explicit Draft intent; ownership when applicable; validity and renewal values when supplied | Return row-specific missing fields | Complete the minimum parent definition | Create or parent update | |
| Owner or coordinator identity | technical person ID/number, exact work email, or exact person name | Stop only the affected row when a writable technical identifier is required | Resolve exactly one person through the read-only Worker contract | A person label must become a writable identifier | resolve_course_owner |
| Course defaults | capacity, waitlist, facilitator type and number, instructor references, validity, renewal, and assignment defaults that are being changed | Stop default preparation for the affected row | Supply one internally consistent default plan | Defaults are created or changed | |
| Offering or child plan | Exact target Course; inputs.activities rows with activityNumber, kind=self_paced or event and intent=add/retain | Stop the affected relationship row; retain all inputs | Resolve exact owner identity and finder eligibility, or prove retain membership; other operations remain unsupported | Activity intent is supplied regardless of new_children flag | resolve_course_spl_eligibility |
| Existing course identity | exact learningItemNumber, technical learningItemId, or title for search/disambiguation; technical identity and fingerprint required before execution | Accept a title at intake; block execution until technical identity resolves | Use Title Search Policy; if search is unsupported request an ID/number and report the missing contract | Duplicate check, non-create operation, or reconciliation | resolve_course_identity |
| Extensible attributes | WLF_LEARNING_ITEM and WLF_LI_COURSE plus target-confirmed segments | Stop extensibility processing | Refresh target metadata and resolve every supplied segment and value | DFF values are supplied | |
| Approval evidence | immutable row previews and fresh approval for the exact valid-row selection | Stop before mutation | Refresh applicable evidence and obtain exact approval | Any live mutation | |
| Effective-date intent | Optional current context date or explicit YYYY-MM-DD | Apply the defaulting rule when omitted; clarify ambiguous dates only | Validate against the final effectiveOf instruction using the course-local checker | Parent PATCH | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A supplied default instructor is unresolved, inactive, or ambiguous | Invalid | Correct the instructor number or defer that row | resolve_course_default_instructors |
| A default facilitator is supplied | Lookup required | Resolve the enabled facilitator type before routing the number to an instructor or training supplier | resolve_course_facilitator_type |
| A row adds or replaces a child without authoritative eligibility or exclusivity evidence | Blocked for that row | Preserve unaffected rows; obtain an approved resolver before the relationship mutation | |
| Existing activities are returned | Current-state evidence only | Read assignment impact; do not infer eligibility for a new child | read_course_memberships |
| Course, defaults, activity, assignment, or resource evidence changed after preview | Stale | Refresh, rebuild the preview, and obtain new approval | resolve_course_identity |
| Activation or retirement is requested | Lookup required | Resolve an enabled status and supported transition | resolve_course_lifecycle_values |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact REST/component mapping | Validate every requested scalar payload against its full canonical Describe path and current registered template with catalog_component_contract.assess; never silently discard unmapped fields. Child rows require their own ancestry. Continue task-specific business checks after eligibility | A parent or child loader mutation is prepared | resolve_course_loader_registration |
| Course number behavior is explicit | Accept a writable user number; reject an exact-number collision | Create | resolve_course_identity |
| Create visibility is explicit | Normalize Open/Private Scope business labels through catalog_create_intake.normalize to PUBLIC/PRIVATE. Preserve independent Specialization/Community override choices as learningItemLearningPathOverridesVisibility and learningItemCommunityOverridesVisibility Y/N fields in parent-only and combined creation. Explicit neither sends both N; omission adds no flags. Reject conflicting choices, invalid flags and missing/ambiguous/read-only current mappings; preserve every supplied value through capture and readback. Private and override flags do not request audience management; explicit Person/User Group additions require the separate audience-only workflow in ../references/private-audiences.md. See ../references/catalog-visibility.md | Create | |
| Draft-first status is explicit | Send ORA_DRAFT and reject silent acceptance of the target ORA_ACTIVE default | Create | resolve_course_lifecycle_values |
| Course defaults are internally consistent | Reject negative capacity, invalid waitlist bounds, unresolved resources, or incompatible validity/renewal values | Defaults are supplied | |
| Default instructor serialization is authoritative | Normalize add/remove/replace against the complete baseline; preview added/removed numbers and send the full nonempty list; do not build it from courseDefaultInstructorDetails | Default instructors are changed | resolve_course_default_instructors |
| Facilitator type is enabled and supported | Reject missing, disabled, expired, ambiguous, or non-routable values | Facilitator type or number is supplied | resolve_course_facilitator_type |
| Copy parameters are exact | Require learningItemNumber, learningItemTitle, and learningItemCatalogProfileNumber; verify the returned copy is Draft | Copy | resolve_course_identity |
| New child evidence is authoritative | Reject zero, multiple, inactive, ineligible, or exclusivity-conflicting references | A child is added or replaced | |
| DFF context is target-confirmed | Resolve both WLF_LEARNING_ITEM and WLF_LI_COURSE from deployed metadata; reject absent or ambiguous segments and unqualified loader child serialization | DFF values are supplied | |
| Operation is supported | Permit create, update, copy, activity create/update, and status PATCH; reject parent delete, activity delete, and user-facing upsert | Any mutation | |
| Approved row selection is unchanged | Invalidate approval when a row is corrected, excluded, added, removed, or reordered | After preview | |
| Captured input contract | Run course_capture.validate on Core’s live records/native sources, independently resolved intent and current core mapping evidence; reject populated non-root sections with UNSUPPORTED_CHILD_ROWS for parent-only requests; explicit association mode validates only requested activities POST rows; create_with_activities validates one numberless Draft parent and ordered eligible Draft/Active SPL additions or one eligible Draft/Active Event addition with the persisted CourseImportKey; record findings under CRS.VALIDATE_INPUT; BLOCKED prevents approval/upload | Parent POST or PATCH preapproval | |
| Date instruction is valid | Require effectiveOf for PATCH, UPDATE mode and an optional real ISO RangeStartDate matching effective-date intent; reject duplicate parameters, body effective-date substitutes and unsupported ranges | Parent PATCH | |
| Text and configured fields conform | Validate nonblank title and target maximum lengths, markup, URLs, certificate fields and configured-required DFFs; a supplied PATCH title must be a nonblank string (PATCH_TITLE_REQUIRED), while an omitted title is allowed; do not invent missing mappings or limits | Supplied or runtime-required fields | |
| Offering numeric values conform | Minimum capacity cannot exceed maximum; capacities are nonnegative integers; waitlist values require enabled flags; prices are nonnegative and require uniquely resolved available currency | Offering defaults supplied | |
| Date and period values conform | Validate publish, feature, enrollment, due, renewal, validity and reassignment chronology, units and day/month combinations using the selected target contract | Dates or periods supplied | |
| Lookup-backed fields conform | Validate format, notification, business driver, approval, withdrawal, renewal, validity and other supplied lookup values against current target metadata; absent resolver blocks only dependent work | Lookup-backed values supplied | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.VALIDATE_INPUT | decision | 1 | validate_input | valid->CRS.CHECK_DEPENDENCIES;invalid->CRS.HANDLE_ERROR | none | stop | One or more Courses rows are normalized |
| CRS.EVALUATE_RESULT | decision | 7 | evaluate_result | accepted->CRS.RETURN_ACCEPTED;verified->CRS.RETURN_SUCCESS;issues->CRS.HANDLE_ERROR | CRS.EXECUTION_GATE | stop | Accepted loads automatically monitor and use course_readback with the versioned receipt and original baseline; creates then verify specialist search and conditionally consume disclosed ESS consent, keeping creation, index processing and search outcomes separate; explicit submit-only or stop defers continuation |

## Description and captured-input gate

Apply [the Courses write contract](../references/course-write-contract.md). Preserve
short/long intent separately and reject derived plain-description writes regardless
of Describe flags. The [Course session workflow](../references/session-workflow.md)
validates Core’s captured records/native sources against independently resolved intent
and all business checks before final readiness and Task Hook approval. Record actual
findings under this resource’s validation/dependency/design node. No dummy hash or
omitted final gate is permitted. Legacy archive checks are for investigation only.

## Bounded field updates

Validate actual submitted effort, capacity and waitlist fields with `check_submitted_fields`; optional normalized defaults cannot replace or contradict them. PATCH affected groups require fresh baseline counterparts. Explicit clearing is unsupported.
See [the field update contract](../references/field-update.md).

Current Course extension behavior and remaining blockers are defined in the
[capability matrix](../references/capability-matrix.md) and
[field maintenance contract](../references/field-update.md). Apply these conditions
under this file's existing task nodes; no additional transport or approval owner is introduced.

## Course CAP replacement

For Course CAP replacement, retain current cap_number and resolve the destination from inputs.learningItemCatalogProfileNumber, cap_name or explicit replacement_cap_intent=system_default. Reject conflicting/blank/null selectors. Omission preserves the CAP; same-CAP intent removes only the redundant CAP write. See [CAP replacement](../references/cap-replacement.md).

## Private CAP-only preservation

Reject every extra Private-course input beyond CAP and identity/date controls, even unchanged values. Check the observed baseline before dropping a redundant same-CAP value. See [Private CAP replacement](../references/private-cap-replacement.md).


For multiple new Courses, follow [creation batches](../references/batch-and-monitoring.md):
complete all requested items before one combined preview, one Core approval and
one Data Loader submission. Keep independent validation, parent/activity links and
verification for each item. Unresolved members block the complete preview until
corrected or explicitly removed from scope; partial success never authorizes replay.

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
