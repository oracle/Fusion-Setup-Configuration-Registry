# Events Input Validation

Sources: Learning Catalog requirements v10, Oracle Learning Events REST
documentation, and current target Describe metadata.
For create, apply the [source-confirmed contract](../references/create-contract.md)
reviewed 2026-09-25 before relying on Describe writability or mandatory flags.
Use its offline checker within the existing assisted Task Hook workflow.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Row identity | local row key; target environment; requested operation | Reject only the affected row | Assign a stable row key and obtain one exact environment and supported operation | Every row | |
| Event business identity | learningItemNumber; learningItemTitle; learningItemVisibility | Reject only the affected row | Preserve a user-supplied or explicitly approved title; automatically resolve/generate the event number and default omitted visibility to Public under Defaulting Rules. Never ask for a number or a separate generation approval. Validate the final identity and live visibility value before execution | Create Draft, create and activate, or copy target | |
| Catalog Administration Profile (CAP) | Accepted default or user-selected name/number, resolved to exact cap_number | Offer the default first; ask for a name/number only if declined; retain existing selection | Resolve through the CAP owner, reject missing/ambiguous defaults, validate usable state, and include learningItemCatalogProfileNumber in the create payload and preview | Every Event create | resolve_event_cap |
| Existing event identity | exact learningItemNumber, technical learningItemId, or title for search/disambiguation; technical identity and fingerprint required before execution | Accept a title at intake; block execution until technical identity resolves | Use Title Search Policy; if search is unsupported request an ID/number and report the missing contract | Readback, update, copy source, lifecycle change, or activity mutation | resolve_event_identity |
| Draft intent | explicit Draft lifecycle intent; supplied parent and child fields | Default to Draft only for create | Preserve incomplete activation details as named gaps; still validate every field actually supplied | Create Draft | |
| Create schedule | one or more activities with startDate, endDate and timezone; applicable activity type | Keep a title-only Draft request as an incomplete proposal; block create execution, including Draft | Supply the activity schedule in the same create operation; derive parent boundaries from activities and omit create activity identifiers | Every event create | |
| Activation schedule | derived event boundary; one or more activities; returned activity identities and operation-valid statuses; exact dates, time zones and delivery modes | Block activation for the affected row | Supply a complete internally consistent activation schedule | Create and activate, activate, reactivate, or active-event reschedule | |
| Enrollment controls | event and classroom capacities; planned demand; waitlist and enrollment behavior; current enrollment evidence | Block the learner-impacting operation | Supply applicable controls and fresh metrics | Activate, reactivate, reschedule, cancel, close, capacity change, or activity delete | resolve_event_identity |
| Activity create payload | startDate; endDate; timezone; applicable resource fields and explicit status when requested | Reject the affected activity | Omit activityId and activityNumber despite metadata non-null flags; preserve returned identifiers for later lookup/update selection | Activity create | |
| Existing activity selection | server-returned activity identifier or exact activityNumber; operation-specific changed fields | Block the affected update | Resolve existing identity through its declared finder or returned link; identity used for selection is not permission to write generated fields | Activity update | resolve_event_identity |
| Copy target | source event identity; new unique learningItemNumber; learningItemTitle; optional learningItemCatalogProfileNumber | Block copy | Supply the source and exact target values required by the approved copy plan | Copy | resolve_event_identity |
| Extensible attributes | WLF_LEARNING_ITEM context and exact segments returned by current target metadata | Stop extensibility processing for the affected row | Refresh live target DFF metadata and resolve each supplied segment and value | A row includes learningItemDFF values | |
| Approval evidence | immutable selected-row preview fingerprint; fresh explicit approval | Stop before mutation | Regenerate the preview and obtain approval for the exact row set | Any live mutation | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Course-linked mode is selected | Require one exact active course | Resolve the exact course before preview | resolve_event_course_linkage |
| Capacity is lower than confirmed enrollment or classroom capacity is lower than planned demand | Invalid for activation or an impact operation | Increase capacity, reduce planned demand, or use a documented learner-impact workflow; apply Resource Warning Policy only to a proven advisory condition | resolve_event_identity |
| An activity uses a training supplier | Require one exact active supplier | Resolve the supplier number and live status before preview | resolve_event_training_supplier |
| An activity uses an instructor | Require one exact active and available instructor | Resolve identity and the exact schedule window before activation preview; apply Resource Warning Policy only to a proven advisory condition | resolve_event_instructor_availability |
| An activity uses a classroom | Require one exact active and available classroom with sufficient capacity | Resolve identity, schedule window, location, and planned demand before activation preview; apply Resource Warning Policy only to a proven advisory condition | resolve_event_classroom_availability |
| Instructor-provider webinar delivery is selected | Require one compatible account and explicit provider-user success evidence | Resolve the account; run validation only with an approved provider request and result contract | resolve_event_virtual_classroom_account |
| An activity requests an ad hoc resource | Unsupported until an approved provider contract is supplied | Stop only that row or remove the ad hoc resource | |
| Draft omits activities or activity startDate, endDate or timezone | Blocked create | Supply at least one complete activity schedule; Draft has no exemption | |
| Draft has required scheduled activities but omits optional capacity, instructor, classroom or webinar data | Draft with activation gaps | List applicable gaps and keep learningItemStatus at ORA_DRAFT | |
| Event, activity, enrollment, or resource state changed after preview | Stale | Refresh the affected row and obtain new approval | resolve_event_identity |
| Lifecycle PATCH is requested | Require exact current status, live target values, required reason fields, and supported transition eligibility | Resolve target values and the transition rule before preview | resolve_event_lifecycle_values |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact REST/component mapping | Validate every requested scalar payload against its full canonical Describe path and current registered template with catalog_component_contract.assess; never silently discard unmapped fields. Child rows require their own ancestry. Continue task-specific business checks after eligibility | A parent or child loader mutation is prepared | resolve_event_loader_registration |
| Operation is supported | Reject finalize, parent-event delete, exposed upsert, or any inferred action | Every row | |
| Event number character rule | Require ASCII letters and digits only ([A-Za-z0-9]+) for create numbers; reject whitespace, underscores, punctuation and other characters without silently rewriting supplied values. Run scripts/validate_create_contract.py against the proposed and final artifact graph; see references/create-contract.md for live evidence | Create | |
| Event identity is present and unique | Resolve automatic numbering before final validation; use verified server generation only when supported, otherwise prepare and validate a unique number. Reject duplicate input numbers, an existing explicit create target, or ambiguous matches | Create, copy, update, or lifecycle operation | resolve_event_identity |
| Supplied fields exist and are writable for the operation | Apply source-confirmed business restrictions in addition to Describe; reject Redwood-only objective or ideal-learner fields and every undocumented or read-only write field | Any mutation | |
| Parent schedule is derived | Reject eventTimezone, eventStartDateUTC and eventEndDateUTC; treat eventStartDate and eventEndDate as readback-only and preserve requested schedule on activities | Create | |
| Create activity identifiers are server-owned | Reject activityId and activityNumber as create inputs, even if metadata marks them mandatory | Activity create | |
| Activity lies within event boundaries | Derive create boundaries from ordered activities; validate complete schedules rather than accepting missing activity fields as Draft gaps | Create, update, copy, activate, or reschedule | |
| Activity ordering and time zone are coherent | Require offset timestamps with seconds, IANA timezone and matching date-specific offsets; reject nonpositive/overlapping intervals, fractional or nonzero seconds, and unresolved ambiguous/nonexistent local times | Any supplied create activity schedule | |
| Instructor is active and available | Block activation or active scheduling on an inactive instructor or non-affirmative result for the exact window | An instructor is scheduled | resolve_event_instructor_availability |
| Classroom is active, available, and large enough | Block activation or active scheduling on an inactive, unavailable, or undersized classroom | A classroom is scheduled | resolve_event_classroom_availability |
| Training supplier is active | Reject a missing, ambiguous, or inactive supplied supplier | A supplier is referenced | resolve_event_training_supplier |
| Provider account is compatible | Block provider-backed delivery when the account or provider is ambiguous or incompatible, or validation is absent, failed, or indeterminate | Instructor-provider webinar delivery is selected | resolve_event_virtual_classroom_account |
| Draft and activation are separate | A create or update never implies activation; ORA_DRAFT is explicit for Draft | Create, update, or activate | resolve_event_lifecycle_values |
| Copy has a unique target | Reject source-equals-target and any existing or ambiguous target number | Copy | resolve_event_identity |
| Preview is current | Invalidate only the stale row approval when its event, child, resource, enrollment, target, or operation fingerprint changes | Any approved mutation | resolve_event_identity |

## Multi-Row Processing Rules

| Situation | What Happens |
|---|---|
| Input contains multiple rows | Assign stable row keys and validate, resolve, preview, execute, and reconcile each row independently |
| One row is invalid or blocked | Retain its exact issues and continue read-only evaluation of unrelated rows |
| Input contains duplicate target numbers | Block every colliding row until the intended single row is identified |
| Valid and invalid rows are mixed | Preview only explicitly selected valid rows and display excluded rows with reasons |
| More than one row is approved | Submit once per row in deterministic preview order; do not claim a cross-row transaction |
| A prior row write is uncertain | Stop further writes that depend on it, refresh state, and do not replay the uncertain write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.VALIDATE_INPUT | decision | 1 | validate_input | valid->EVT.CHECK_DEPENDENCIES;invalid->EVT.HANDLE_ERROR | none | stop | One or more event rows are normalized |
| EVT.EVALUATE_RESULT | decision | 7 | evaluate_result | verified->EVT.RETURN_SUCCESS;issues->EVT.HANDLE_ERROR | EVT.EXECUTION_GATE | stop | Row-scoped validation-only evidence or mutation readback is reconciled with the approved preview |
