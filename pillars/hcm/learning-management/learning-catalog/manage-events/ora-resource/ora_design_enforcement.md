# Events Design Enforcement

Apply the [source-confirmed create contract](../references/create-contract.md)
before approval. Wire metadata cannot waive server business validation.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Row and operation scope | Keep validation, dependencies, previews, approvals, writes, and results bound to one stable row key |
| 2 | Draft boundary | Permit omitted activation-only details only when the row explicitly remains Draft and every omission is disclosed |
| 3 | Schedule integrity | Validate supplied boundaries, activity order, time zones, and applicable resource evidence |
| 4 | Learner impact | Validate capacity, waitlist, enrollment, visibility, and activity-removal effects |
| 5 | Lifecycle safety | Confirm live values, writable fields, transition eligibility, and history preservation |
| 6 | Execution safety | Require a fresh fingerprint and explicit approval, one submit, and exact readback per row |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create Draft with required scheduled activities but omitted optional capacity or resource details | Warning | | The row is mislabeled activation-ready or any missing activation requirement is hidden | Keep the row at ORA_DRAFT and show every optional activation gap | Yes |
| Create, including Draft, without a complete activity schedule | Blocker | | No activities, or an activity lacks startDate, endDate or timezone | Supply the required activities within the same create operation; Draft is not an exemption | Yes |
| Parent schedule or activity identifiers supplied on create | Blocker | | Parent eventTimezone, eventStartDateUTC, eventEndDateUTC, eventStartDate or eventEndDate is supplied, or a create activity supplies activityId or activityNumber | Preserve business schedule intent on activity fields before preparing the immutable artifact; omit generated identifiers regardless of Describe flags | Yes |
| Create loader graph | Blocker | resolve_event_loader_registration | The loader has only a root template, lacks required activity mapping or submits parent/children in separate create operations | Stop before approval/upload; do not offer parent-first creation, adding the first activity later or Direct REST fallback | No |
| Activity offset and timezone disagree | Blocker | | Submitted offset differs from the named zone on that date, or local time is ambiguous/nonexistent, or seconds would be truncated | Resolve the schedule without silently shifting it; the server converts local clock time using the named zone | Yes |
| Create Draft with supplied malformed dates, unsupported fields, or invalid references | Blocker | | A supplied value is internally invalid, undocumented, read-only, or contradicted by lookup evidence | Correct or remove the supplied value; Draft permissiveness covers omissions, not invalid data | Yes |
| Create, update, copy, or reschedule with supplied activities | Blocker | | An interval is reversed, lacks required zone context, or lies outside supplied event boundaries | Correct the activity schedule or event boundary | Yes |
| Activation or active-event schedule change | Blocker | resolve_event_identity | Complete schedule, enrollment, capacity, current-state, or activity evidence is absent or stale | Refresh and complete all activation evidence | Yes |
| Course-linked event | Blocker | resolve_event_course_linkage | The course is missing, ambiguous, inactive, or mismatched | Select one exact active course | Yes |
| Supplier-backed activity | Blocker | resolve_event_training_supplier | A supplied supplier is missing, ambiguous, inactive, or mismatched | Select one exact active supplier | Yes |
| Instructor reference is supplied | Conditional | resolve_event_instructor_availability | The instructor is missing, ambiguous, inactive or mismatched; scheduling evidence is incomplete or a required availability/capacity condition is violated without a proven advisory exception | Resolve the exact resource and complete window; apply Resource Warning Policy to distinguish mandatory failures from target-supported advisory conflicts, disclose impact and require an explicit proceed choice for the latter | Yes, only for a product-supported choice |
| Classroom reference is supplied | Conditional | resolve_event_classroom_availability | The classroom is missing, ambiguous, inactive or mismatched; scheduling evidence is incomplete or a required availability/capacity condition is violated without a proven advisory exception | Resolve the exact resource and complete window; apply Resource Warning Policy to distinguish mandatory failures from target-supported advisory conflicts, disclose impact and require an explicit proceed choice for the latter | Yes, only for a product-supported choice |
| Instructor-provider webinar account is supplied | Blocker | resolve_event_virtual_classroom_account | The account is ambiguous or incompatible; for activation or active scheduling, the approved provider request or success contract is absent or validation is not explicit success | Select one compatible account and supply the approved provider contract when validation is required | Yes |
| Ad hoc resource is requested | Blocker | | No approved global identity, inventory, quantity, or schedule-availability provider exists | Remove the resource or defer the row until the skill has an approved provider contract | Yes |
| Capacity change, activation, reschedule, cancel, close, or activity delete | Blocker | resolve_event_identity | Proposed capacity is below current enrollment, learner impact is unknown, or usage/history safety is unresolved | Correct the plan or use a documented learner-impact workflow | Yes |
| Explicit Draft, activate, reactivate, cancel, reschedule, or close | Blocker | resolve_event_lifecycle_values | A live value, required reason field, writable-field mapping, or supported transition is absent or ineligible | Choose a documented enabled value and eligible transition | No |
| Copy | Blocker | resolve_event_identity | Source is not exact, target number is not unique, source equals target, or copy values differ from the preview | Correct source or target identity and rebuild the preview | Yes |
| Activity create, update, or delete | Blocker | resolve_event_identity | Parent or activity identity is ambiguous, the activity link was constructed rather than returned, or impact evidence is stale | Resolve exact links and current activity evidence | Yes |
| Finalize, parent-event delete, or exposed upsert | Blocker | | The requested operation is outside the approved supported contract | Select a supported operation; do not infer an alternative route | No |
| Any selected mutation row | Blocker | resolve_event_identity | Target, operation, payload intent, event or activity state, enrollment, resource evidence, or fingerprint differs from the approved preview | Refresh that row and obtain new approval | Yes |
| Multiple selected rows | Blocker | | The implementation assumes atomic batch behavior, one row's approval covers another, or an uncertain write will be retried | Submit once per independently approved row and reconcile before any dependent write | No |
| Applicable profile options | Blocker | read_event_profile_options | Required current values or prerequisite evidence are absent; a proposed change lacks exact approval, supported level/value, or configured and effective readback | Evaluate only triggered options; record already-correct values as satisfied and omit them from the dialog. Preserve values unless the approved design requires change. Use only core.fusion-api.apps-common.profile-options and verify dependent surfaces before continuing | Yes |
| Profile ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD: Events are managed through the unified Redwood catalog listing or CAP-based administration. | Conditional | read_event_profile_options | Missing/currently unreadable evidence or no explicit enable-or-continue decision | Offer enablement through the profile owner, or the narrow Public Draft feature deferral in ../references/disabled-catalog-profile.md. Preserve the N finding and independent access/CAP checks; disclose deferred UI outcomes before Core approval. | Enablement through the profile-options owner; continuation changes no profile value |
| Profile ORA_WLF_SS_CATALOG_SEARCH_MODE: Catalog search behavior is being designed or tuned for events. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Ask whether search should favor broader recall, balanced matching, or tighter precision; preserve the current value unless the user approves a change, then test representative searches. | Yes, through the profile-options owner |
| Profile ORA_WLF_ENABLE_ADMIN_LEARNING_CATALOG_CALENDAR: Administrators will use the catalog calendar to plan instructor-led learning. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set according to the agreed administration experience; preserve the current value when administrator calendar use is out of scope. | Yes, through the profile-options owner |
| Profile ORA_WLF_ENABLE_SELF_SERVICE_LEARNING_CALENDAR: Learner calendar discovery is in scope. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set according to the learner discovery design; do not ask when learner calendar discovery is out of scope. | Yes, through the profile-options owner |
| Profile ORA_WLF_ENABLE_ADVANCED_MEETING_OPTIONS: Virtual offerings require advanced meeting options. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set only when the delivery design requires it and the selected provider and target release support it. | Yes, through the profile-options owner |
| Profile ORA_WLF_DISABLE_AUTO_SYNC_ILT: Events or offerings are in scope. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Keep automatic ILT synchronization enabled unless the implementation intentionally schedules Sync Instructor-Led Training for Learning; keep the profile value and scheduling decision consistent. | Yes, through the profile-options owner |
| Profile FND_LANGUAGE: The current value is blank and Sync Instructor-Led Training for Learning will be scheduled. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Read the current value first. If it is populated, preserve it and never display this option to the user. Only when it is blank and scheduled ILT synchronization is in scope may the skill prompt for and set a supported installed language. Read it back and suppress it from all subsequent guidance once populated. | Yes, through the profile-options owner |
| Profile ORA_WLF_LEARN_ILT_ALLOW_JOIN_CONFERENCE_MINUTES_PRIOR: Virtual sessions are in scope. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Ask for the supported number of minutes learners can join early; leave unchanged when virtual sessions are out of scope. | Yes, through the profile-options owner |
| Profile ORA_WLF_MARK_ATTENDANCE_REDWOOD_PAGES_ENABLED: Instructors or administrators will mark attendance in Redwood. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set according to the attendance-management design and verify the action for the intended role. | Yes, through the profile-options owner |
| Profile ORA_WLF_CUSTOMIZE_CALENDAR_TEMPLATES: Learning calendar notifications require customer-specific template content. | Conditional | read_event_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Enable only when template customization is planned and has an identified owner; verify that the configured template is used. | Yes, through the profile-options owner |
| CAP-based administration or unified listing | Blocker | resolve_event_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Profile rollout prerequisite | Blocker |  | The applicable migration, assignment-management, synchronization or intended-role verification evidence is absent or inconsistent | Read FND_LANGUAGE when scheduled Sync Instructor-Led Training for Learning is in scope. Preserve a populated value and never display it as a decision. Only a confirmed blank permits an installed-language choice; a failed or absent read is not blank. Keep ORA_WLF_DISABLE_AUTO_SYNC_ILT consistent with the approved automatic-versus-scheduled sync decision; this task does not schedule jobs (LC-PREREQUISITES). | Yes, through the prerequisite owner |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_event_loader_registration | Every event create | Current core loader registration, parent/activity mapping and verified preflight containing both parent and activity rows | ora_reference_lookups.md |
| resolve_event_identity | Duplicate checks, existing-event or activity work, learner impact, stale-state check, and readback | Exact parent and child identity, returned links, lifecycle, schedule, capacity, metrics, usage, last-modified evidence, and fingerprint | ora_reference_lookups.md |
| resolve_event_lifecycle_values | Explicit Draft, activate, reactivate, cancel, reschedule, or close | Enabled target values, reasons, required fields, and supported transition eligibility | ora_reference_lookups.md |
| resolve_event_course_linkage | Course-linked mode | Exact active course identity, returned link, status, and fingerprint | ora_reference_lookups.md |
| resolve_event_training_supplier | An activity supplies a training supplier | Exact supplier identity, live status, returned link, and active-state evidence | ora_reference_lookups.md |
| resolve_event_instructor_availability | An instructor is supplied | Exact identity and live status; for activation or active scheduling, complete window, affirmative availability, and fingerprint | ora_reference_lookups.md |
| resolve_event_classroom_availability | A classroom is supplied | Exact identity, live status, location, and capacity; for activation or active scheduling, complete window, planned demand, affirmative availability, and fingerprint | ora_reference_lookups.md |
| resolve_event_virtual_classroom_account | An instructor-provider webinar account is supplied | Exact account, compatible states, and provider type; for activation or active scheduling, supplied validation contracts, explicit success evidence, and fingerprint | ora_reference_lookups.md |
| resolve_event_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |
| read_event_profile_options | An documented profile trigger applies | Exact code, target, configured scope/value, effective value, prerequisite evidence and readback | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVT.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->EVT.EXECUTION_GATE;blocked->EVT.HANDLE_ERROR | EVT.APPLY_DEFAULTS | stop | After applicable inputs, dependencies, lookups, and defaults are evaluated per row |

## Resource Warning Policy

Follow [resource policy](../references/resource-policy-implementation.md) for
AM/PM finder clock inputs. Undefined is a blocker, not an overridable Available
result. Previous Undefined-acceptance flags do not waive this check.

task behavior contract places scheduling conflicts and classroom-versus-event capacity
mismatches among warnings, but also requires eligible/available resources.
A missing/inactive/ambiguous resource, invalid interval, insufficient evidence,
service rejection or actual unsupported availability is a blocker. A known
operational conflict or planned-capacity mismatch is warning-only exclusively
when current authoritative target evidence confirms it is advisory and permits
the exact operation. Show the conflict, affected learners and correction/proceed
choice, then bind the user's choice to the preview. If the distinction is
unverified, retain the blocker and report LC-WARNINGS. Never fabricate
availability, substitute a resource, or treat approval as a service override.

## Preapproval readiness policy

The EVT-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final exact-artifact approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Optional activation-only findings do not block a valid Draft; requested optional
children stay visible and individually blocked until resolved or explicitly deselected.
