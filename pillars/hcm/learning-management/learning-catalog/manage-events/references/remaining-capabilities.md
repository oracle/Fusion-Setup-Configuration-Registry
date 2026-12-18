# Draft activity maintenance and remaining capability gates

design specification v14, Events / source requirement. Current target: previously observed target, October 30, 2026.
Implementation, offline checks, terminal processing, readback and learner outcomes
are separate acceptance results. The October 30 findings below are historical.

## November 4 live acceptance update

Current design specification comparison uses page v16 (implementation baseline v14). Request
198461 created Public OLC560131/activity OLC560133; request 201804 created
Private OLC563145/activity OLC563147. Both passed terminal creation and Draft
readback. Separate audience request 202652 completed successfully and the complete
finder verified exactly Dept_Test_A_003 on OLC563145, preserving parent/activity
business fields. Group/mixed processing and learner-session outcomes remain
incomplete. Resources now resolve; the earlier empty-resource finding is not a
current blanket blocker.

Later OLC560131 readback shows Active with no activation receipt from this
workflow; transition provenance is unknown and does not establish a passed
activation test. Private activation preparation stopped at owner validation;
the successful Draft and audience are preserved. The current run's detailed
phase results and exact owner diagnostics are recorded in
`project/learning-catalog-events-baseline-previously observed target/state/runs/20261104-events-full-test-pack.json`.
No APEX registration or Core source changes were made.

Request 203219 subsequently created Public Draft OLC564148 and activities
OLC564150/OLC564152 together. Terminal processing (three loaded lines, zero errors),
both scheduled activities and derived event boundaries passed readback. Private
OLC563145 activation remains blocked: classroom OLC522095 returns
ORA_BOOKING_NOTAVAILABLE for OLC563147 even with both its persisted ID and number
provided for exclusion. These results do not establish overlap cause or a backend
defect. Earlier transient owner read failures subsequently stopped reproducing;
their root cause remains unproven.

## Implemented in this increment

November 4 live update: activities PATCH is **blocked on previously observed target** by missing
component-specific `effectiveOf` registration. Corrective request 204232 failed
both lines with "Effective-Of header is required for UPDATE operation on date
effective resource." Reconciliation proved no business changes. Preflight now
requires that child control and rejects legacy snapshots; root registration
alone cannot satisfy it. No APEX or Core changes were made. An owner-qualified
transport and separately approved retry remain required.

- `event_activity_update.prepare_request` reads an existing Public in-person Draft
  and prepares explicit activity add/update/remove intent. Existing IDs/numbers
  stay intact; new activity import correlations are generated once and retained.
  Parent metadata, CAP, visibility and lifecycle changes cannot be mixed in.
- `collect` checks current POST/PATCH/DELETE Describe operations, registered
  child/parent keys, supported fields, full before/after graph, schedules and
  preserved activity identities. A complete Draft with at least one remaining
  activity is required. Active/Private maintenance is outside this adapter.
- `event_update`, source workbook preparation, captured-record validation and
  the existing retained Core session dispatch this activity phase. The source
  contains only child rows and explicit parent linkage. Core still owns DAT/ZIP
  conversion, upload, initiation and exact load approval. No direct REST writes.
- Before approval, show every action, old/new business values and derived start/end
  boundaries. New/changed schedules or classrooms require fresh availability
  evidence. Undefined acceptance is no longer supported.
- After receipt-correlated terminal processing, verify the complete activity
  graph, remaining/removed/new identities, unchanged parent fields and derived
  event boundaries. Readback/reconciliation remains possible after preview expiry.
  Partial or uncertain outcomes never automatically replay a child operation.
- `event_activity_policies.collect` checks fresh registration, Describe and
  consuming enabled/effective LOVs. It validates completion/attendance fields,
  learner outcome selections, descriptions, expected effort and external details
  URLs. Attendance percentage is bounded by 100; minutes cannot exceed the
  offset-aware interval, including overnight activities. Breakout rooms require
  a qualified virtual/provider contract. Generated attendance URLs stay read-only.
- Activation and Draft metadata updates retain activity policy values. Covered
  policies, instructors and suppliers use their dedicated owner checks instead
  of the blanket unknown-reference blocker. Unmapped fields remain blocked.
- Person audiences now accept exact name/work email as well as person number.
  Alias duplicates are rejected. Audience-create access cannot override failed
  directory, person-scope, loader, identity or read evidence.
- `event_capabilities.inspect` provides per-operation metadata findings and owner
  handoff reasons. It is read-only evidence and never enables an execution.

## Historical October 30 previously observed target findings

Core sign-in succeeded; verified operator is Meg.Fitzimmons. The existing Public
event OLC543096 is still readable. Resource collection, exact-number and
schedule-aware lookup returned zero accessible classrooms/instructors; supplier
collection and exact-number lookup also returned zero. This is not proof that
the resources were deleted or that the cause is authorization rather than data
filtering. No alternate resource or access grant is fabricated.

The advertised date finder still returns HTTP 400:

```text
GET learningInstructors
finder=findByInstructorNumber;instructorNumber=OLC172023,SysEffectiveDate=2026-11-15

GET learningTrainingSuppliers
finder=findByTrainingSupplierNumber;trainingSupplierNumber=OLC213110,SysEffectiveDate=2026-11-15
```

Describe advertises SysEffectiveDate as an optional finder attribute of type
object. The working Learning Resources owners resolve these current,
non-date-effective resource identities without that optional object parameter.
Events now follows those selectors and the consuming ORA_WLF_RESOURCE_STATUS
LOV; it no longer treats this failed probe as a required daily resource query.
Temporal resource metadata still requires owner qualification. Instructor person
visibility and exact scheduled availability are separate checks. Current empty
resource responses remain blocking; no association load has been certified.

Independent policy qualification passed for Required / Using Attendance Form /
80 Percent / Attendance Processing Yes. Private audience registration, exact
source type ORA_ELEARNING, access and synthetic person Dept_Test_A_003 resolved
successfully. Active synthetic people Dept_Test_A_003 and Dept_Test_A_005 were
found through the Learning Resources person owner. No learner login or controlled
notification destination is available yet, so positive/negative learner access
and notification outcomes remain not run.

Evidence directory in the active project:
`artifacts/pillars/hcm/learning-management/learning-catalog/manage-events/remaining-20261030/`.
It contains current Event/resource Describe and registration, exact query findings,
schedule results, policy/audience qualification and operation capability report.

## Remaining work and owner handoff

| Capability | Exact gap | Required next evidence / owner |
|---|---|---|
| New in-person live fixtures, Private association processing and activity maintenance acceptance | Prior zero-resource blocker is superseded by current successful fixture/readback evidence. Activity additions and PATCH still have distinct failed contracts; removal has not been processed. | See terminal receipt/current graph audits and scoped failure handoffs. Preserve successful Drafts; qualify each remaining action independently. |
| Instructor/supplier acceptance | OLC563220 / activity OLC563222, load 204457, passed supplier/instructor creation and persisted graph readback. Prior zero-match finding is historical. | Broader resource variants, date/Set/security failures and learner/provider effects require their separate evidence; do not substitute resources. |
| Active rescheduling | No qualified learner enrollment/notification impact evidence | Assignment/notification owner: exact affected learners, before/after schedule and controlled destinations; separate implementation and approved live test |
| Virtual/external/mixed delivery | Meeting/provider relationship and resource dependencies unqualified | Provider/resource owner: enabled account, supported meeting type/URL, required instructor relationship and current registered mappings; implement/test that delivery adapter |
| Course-linked creation | Parent number/ID are registered and writable, but inheritance, effective access and Course relationship behavior remain unqualified | Course owner: exact parent state/CAP/policy inheritance contract and independent relationship readback; implement/test adapter without guessing from whereUsed registration |
| Manager/withdrawal settings and learner policy effects | Attributes/LOVs alone do not qualify combinations or learner outcomes | Policy/assignment owners: consuming lookup mappings, interaction rules and designated learner sessions; implement remaining parent-policy adapters |
| Related Materials | Separate Events-local post-Draft FILE/URL addition implemented with current visibility qualification and readback; live acceptance pending | See related-materials-and-notifications.md; verify each approved addition in the target before activation |
| Notifications, questionnaires, evaluations, certificates, skills/qualifications and DFFs | Custom notification execution and other owning setup/per-component mappings remain incomplete | Respective owners: qualify exact references/actions/keys and dependencies; implement and test each supported component |
| Duplicate | Current copy action explicitly advertises batchEnabled=false; no verified Data Loader action mapping | Events backend / registration owner: supported batch/loader copy contract with explicit copy scope, new Draft identity and no enrollments |
| Cancel/reactivate/close | No verified lifecycle batch mapping/side-effect contract. Absence of a named action alone does not prove the backend lacks status-driven behavior | Events lifecycle/backend/assignment owners: qualify source semantics or documented mapping, transitions, withdrawals, notifications, no automatic reenrollment, ended-event eligibility and explicit unresolved learner outcomes |
| Parent deletion | Logical status-upsert POST candidate observed; missing physical DELETE does not disprove it. No qualified Data Loader lifecycle adapter or header/default proof. | Backend/Data Loader/lifecycle owners: exact batch transport, eligible states and explicit completion-history choice; no guessed status changes. |
| Explicit clearing | No qualified null representation; current blank cells mean omission | Data Loader/backend owner: exact null transport and persisted-null acceptance, preserving omitted fields |
| Broader suite failures | Windows portability and other Catalog/CAP contract failures remain | Exact current logs and JSON summaries are retained in the evidence directory; use an appropriate platform or fix the owning Learning modules. No Core modifications or green full-suite claim |

Source-browser inspection was attempted, but the available browser connections
were unavailable. Existing source evidence remains historical; no new lifecycle
source behavior was claimed. These handoffs are local artifacts, not messages
sent to owners and not registration/backend publications.

## Resume procedure

Once resource access is resolved, reread environment/principal, active Run Book,
registration, Describe, CAP and every applicable dependency. Prepare new synthetic
fixtures with future schedules and exact audience/resource/policy selections.
Require current Available results before presenting Core's load preview;
Undefined cannot be accepted as Available. Create Draft, audience associations, activity maintenance and activation
are separate approved actions. Preserve all existing fixtures. Reconcile partial
results before further writes. Offer optional OSCS only after all requested
actions finish; do not verify from UI or run automatic index repair.

## Resource scope follow-up

Fresh profile reads show ORA_WLF_LEARN_FILTER_BY_SET_MAPPING exists with Site Y and complete empty user/product overrides. User-to-Set mapping and HCM Set-filter applicability still need owner verification; this finding does not prove the cause of the empty resource collections. No profile/security setting was changed. Evidence: resource-set-profile.json.

## November 6 activity maintenance preparation

The two-activity synthetic Draft OLC564148 passed current add and remove contract
checks. Initial schedule checks falsely rejected an unchanged activity's own
booking. The Events collector now uses identity-only self-exclusion for exact
unchanged baseline schedules/resources during child maintenance. Added or changed
windows still use their explicit proposed interval; Undefined remains blocking.

A separate live repeat passed both preparation variants. For the add proposal,
OLC477785 was Available on November 25, 2026, 16:00–16:30 Asia/Kolkata; both unchanged
activities in OLC522095 were Available through their exact persisted identities.
The remove proposal retained Activity 1 and passed its booking check. All 63
affected offline regressions passed. No add/remove load was submitted and neither
variant has terminal processing or mutation readback acceptance. Preserve this
separation when reporting EVT-AT-06-012/014. The missing child PATCH effectiveOf
control still blocks rescheduling; no APEX or Core files were changed.

Evidence: project run 20261106-activity-maintenance-preparation.json and its
activity-maintenance-20261106 artifact directory. The activation of the separate
OLC564206 fixture remains subject to the current retained session and user approval.


## Existing-event child-only add: live backend failure (2026-11-06)

previously observed target request 212942 reached terminal ORA_IN_ERROR with zero loaded lines.
The activities backend returned HTTP 400, `ViewAttributeDefImpl.getIndex()` with
`vAttr` null. Reconciliation found OLC564148 and both original activities unchanged;
the proposed added activity was absent. Root cause is not established by that error.
`event_activity_add_contract` blocks child-only additions for BO 25046949126588874
pending Events backend/Data Loader owner qualification. Legacy add snapshots cannot
authorize submission. New Event + activities creation retains its separate route.
No automatic replay, direct REST fallback or APEX changes. This capability remains
failed/incomplete despite passing offline validation; removal is not live-certified.


## Date-window partial persistence (2026-11-06)

Request 213267 processed successfully, but OLC564380 failed exact readback for
enrollment start/end and feature start/end. Publication instants matched. Both
activities and omitted stable parent values remained unchanged. Preserve this
Draft and block its activation pending reconciliation; no date replay or direct
REST correction. Successful Data Loader processing is not functional acceptance.

The current enrollment mode remained ORA_WHEN_VISIBLE. Its registered/writable
mode field must be qualified with its consuming LOV before proposing independent
dates. Feature/enrollment values persisted at UTC midnight even though Describe
advertises datetime. Field-specific semantics and precision require owner/source
qualification; never loosen readback to accept a different approved date/time.
Self-Paced enrollment logic is a read-only reference, not an Events contract.

The parent-update confirmation now includes the snapshot's business warnings,
including the direct-link-only interval before catalog visibility. Forty-five
affected update/session/confirmation regressions passed. Date persistence remains
incomplete; actual learner/direct-link outcomes are not run.


## Source-backed date repair; live confirmation pending

The Events update chain is now traced through LearningEventUpdateRulesProcessor,
LEPatchAttributeSyncRule and the shared DigitalLearningValidationUtil. The Events
VO binds enrollment condition to ORA_WLF_DL_ENROLL_CONDITION. Explicit independent
dates require a currently qualified Specific date range selection; the adapter
never changes the mode automatically. Current configured choices must be listed
when a selection is needed, including optional LOV input; a supplied code still
requires enabled/effective owner validation.

Feature dates use date-backed timestamp wrappers. The updated adapter rejects
non-UTC-midnight feature inputs and discloses calendar-date precision. It never
rounds the supplied values or relaxes mismatch readback. WHEN_VISIBLE update
semantics use JVM-local midnight; that route remains conditional/blocked until
server timezone and derived-change approval are qualified. Date-contract evidence
is checked again immediately before a parent update is submitted.

The repair passed 249 Events regressions; 46 Catalog preflight tests also passed.
No corrected live update was submitted: fresh Event reads returned HTTP 503 twice
and the independent Apps Common enrollment lookup also returned HTTP 503. Preserve
the mismatch from 213267 and the Draft. The proposed correction is not a saved
Core preview or an approval. Source series/deployment correspondence remains
unverified; actual corrected persistence and learner effects are outstanding.


## 6 November VILT implementation update

URL, virtual-only and mixed Teams/Zoom delivery now has shared qualification,
UI-answer normalization, capture/workbook enforcement and activation baseline
preservation. Teams breakout rooms require a current effective advanced-meeting
profile. Provider account choice listing redacts usernames and distinguishes
inactive or unqualified providers. See [VILT implementation](provider-managed-implementation.md).

This supersedes the earlier blanket virtual-delivery implementation gap, while
retaining separate live acceptance. previously observed target instructor activity-number-only
availability still returns HTTP 500. Virtual/URL/Zoom/breakout loads and learner
attendance outcomes remain unverified. Template-based providers, meeting changes
and active learner/notification lifecycle operations require owner contracts;
metadata capability reports never authorize execution. No live mutation was
submitted for this implementation increment.
