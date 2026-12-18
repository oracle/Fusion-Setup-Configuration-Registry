# Events extension status — requirements v16 (v14 implementation baseline)

Functional source: implementation requirement, Events section of Learning Catalog requirements v14.
Target inspection: configured target, 2026-10-29. Project evidence:
`state/runs/20261029-events-capability-metadata.json`.

Acceptance update, 2026-11-10: course-linked Private virtual Event OLC579085
reached independently verified Active status (load 238085). Primary Cover Art
and the exact private audience were verified. The Teams meeting URL remains
pending provider reconciliation. This creation/activation evidence does not
qualify general edits to Active, Private or virtual Events.

Event/activity mutations use Core's live Data Loader session. Separate explicit
post-Draft attachment additions are declared in the current SKILL.md and its
media/material references; these use Core transport with exact approval and
independent readback. REST reads and Describe are
evidence, not mutation fallbacks. A generic MERGE_DELETE registration does not
establish lifecycle action support. The following states are deliberately separate
from actual processing, persisted readback and administrator/learner UI acceptance.

| Capability | Implementation and contract status | Live acceptance / owner follow-up |
|---|---|---|
| Public in-person Draft creation with one/multiple activities, then activation | Implemented with exact captured graph, registered correlation keys, separate activation and date-effective controls | Previously verified on OLC537105 and OLC539111; preserve both. Multi-event administrator visibility verified only after separately approved index repair. |
| Draft parent metadata, capacity, waitlist limits, visibility/enrollment/feature windows | Parent PATCH, omission preservation and exact warning disclosure implemented. Enrollment mode/date precision still requires qualification. | Metadata 204734 and capacity/waitlist 213153 verified. Date-window 213267 processed but four values mismatched; retain OLC564380 Draft and block activation pending reconciliation. Publication instants and omitted fields/activities were preserved. Learner effects remain unverified. |
| Explicit clearing | Execution blocked; blank cells are not qualified null transport | Core Data Loader/backend owners must provide supported null representation and persisted-null acceptance evidence. |
| Activity add/update/remove and rescheduling | Public in-person Draft adapter implemented. Child-only add blocked for current failed BO; PATCH requires component effectiveOf. Active/Private maintenance remains blocked. | Add 212942 failed backend processing; unchanged graph reconciled. PATCH 204232 failed missing child date transport. Removal preparation passed but no removal load/readback. |
| Active updates/rescheduling | Blocked by current update adapter; current enrollment and notification impact evidence missing | Learning assignment/notification owners: exact affected enrollments, before/after schedule and controlled destinations. |
| Activity completion/attendance policies; manager/withdrawal policies | Current mappings/LOVs and operation applicability validated. Automatic online attendance requires a qualified instructor-account meeting. | Manual attendance Draft OLC564380 / load 213083 succeeded: Required/Optional activities, descriptions, effort, disabled automatic processing and generated confirmation URLs verified. Automatic in-person configuration 213051 failed and absence was reconciled; preflight corrected. Learner outcomes and manager/withdrawal policies remain incomplete. |
| Cover Art and Trailer | Events-local tracked upload and nested asset addition implemented | Cover Art fixture OLC579096 on OLC579085: upload, exact bytes and primary=Y verified. Trailer live acceptance remains unverified. |
| Related Materials | Separate post-Draft file/URL addition, current visibility LOV, nested binary/enclosure transfer, receipts and activation verification implemented | Local regression coverage; previously observed target acceptance remains unverified. See related-materials-and-notifications.md. |
| Notifications, evaluations, certificates, skills/qualifications and flexfields | Custom notifications and remaining extensions are not implemented; existing notification defaults can be preserved | Respective owners must qualify each component/key, required configuration, access and readback. |
| Virtual-only and mixed VILT activities | URL, Teams and Zoom delivery qualification, UI-answer normalization, capture/workbook gates and activation baseline preservation implemented. Teams breakout rooms require current advanced-meeting profile Y. | Mixed Teams Drafts OLC564348 and OLC568095 live verified. Virtual Teams OLC579085 activated successfully; provider meeting URL remains pending. URL/Zoom/breakout variants remain unverified. Template-based providers and existing meeting changes remain unsupported. |
| Course-linked events | Creation linkage implemented and verified for Course1 Test / OLC168008 | OLC579085 created and activated with that linkage. Changing an existing Event's course and broader inherited-policy behavior remain unqualified. |
| Duplicate | Blocked: Describe collection action `copy` explicitly has `batchEnabled: false`; no verified Data Loader copy mapping | Backend/Data Loader owners: supported copy contract with approved copy scope, new Draft identity, no enrollments or source status. No direct REST fallback. |
| Cancel/reactivate/close | No qualified Data Loader lifecycle adapter. Describe/source expose a status-upsert POST candidate; absence of named actions does not prove lack of support. | Qualify exact Upsert-Mode/Effective-Of transport, transition eligibility, withdrawals, notifications, no automatic reenrollment and explicit closure outcomes. Execution remains blocked. |
| Private audiences | Intake, linked Audience sheet, identity/access/metadata qualification, separate Core session and activation gates implemented. | Person 202652, Group 203688 and mixed 204365 association loads reached terminal success and exact audience readback. OLC579085 Private activation and exact audience readback verified. Positive/negative learner-session outcomes and existing-audience maintenance remain unverified. |
| Parent delete | Logical lifecycle deletion may use status-upsert POST; absence of physical DELETE is not a support conclusion. No qualified loader adapter. | Backend/Data Loader owners must qualify exact transport, eligible states and explicit completion-history handling. No guessed status mutation. |

## Draft update contract

See [existing Event updates](existing-event-updates.md) for Keep/Set intake,
baseline-bound reviewed AI handoff, additional reference/classification fields
and the current Data Loader upsert blocker. Parent PATCH eligibility remains
Public in-person Draft. New field update loads are not live certified.

Operation qualification now reports Unverified, Ready for acceptance, Qualified,
Requires owner change or Failed from separately scoped owner evidence. Missing
template columns are an investigation gap, not proof of an unsupported header.
See [operation qualification and recovery](existing-event-updates.md#operation-qualification-and-recovery).
The seven new parent fields require live acceptance qualification at pre-submit;
their offline validators alone do not enable execution. No broader maintenance
route has been enabled without its transport and captured-file contract.

Mixed/provider-managed qualification now has an Events-local metadata/account
collector and independent preflight/capture execution gates. See the
[implementation plan and remaining contracts](provider-managed-implementation.md).
Mixed Teams Draft creation and provider validation passed live. Virtual Teams
OLC579085 subsequently activated successfully. The historical saved-activity
availability HTTP 500 is not a current activation blocker: that ambiguous
self-booking check was removed from this stage, while instructor identity and
provider-account validation remain mandatory. Broader URL/Zoom variants and
existing meeting changes still require qualification.

Use `inputs.changes` for nonblank explicit scalar changes. Preserve omitted fields.
Reject `clear_fields`, mixed child mutations, identity/linkage changes, audience/CAP
replacement and unqualified lifecycle/delivery changes. Read the parent and all
activities first; retain exact parent number/ID and original activity identities.
`inputs.event` must match the fresh persisted definition plus those changes.
Do not regenerate numbering or correlations for existing records.

Text updates enforce decimal-string or integer Describe length limits and the
verified Summary maximum of 255 characters, taking the stricter limit. Malformed
length metadata blocks validation. The plain-text `learningItemDescription`
projection remains subject to current Describe writability and cannot be used to
bypass the editable `learningItemLongDescription` contract.

`event_update.collect` owns current-state, registration and Describe observations.
Its snapshot binds the before/after values to the request envelope. The retained
Core session validates only the captured root PATCH row; approval cannot be reused
after a changed input, expired observation or uncertain attempt. Present exact
before/after values and Draft-only impact with the current Core preview.

After terminal load success, `event_update.verify` compares requested changes,
all stable baseline parent scalars, and every activity including identities.
Partial or mismatched persistence blocks dependent work. No automatic replay.
Do not mark a capability passed from initiation alone.

## requirements acceptance groups

Use v14's six groups: EVT-AT-01 intake/template; EVT-AT-02 activities/delivery;
EVT-AT-03 metadata/defaults; EVT-AT-04 private audience; EVT-AT-05 validation and
batch results; EVT-AT-06 lifecycle/user control. Record individual variants as
passed, failed, blocked or not run, with distinct offline/live/readback/UI results.
No full-stage or full-suite success is implied by the targeted update tests.

## configured target update evidence, 2026-10-29

New synthetic Draft OLC540100 and activity OLC540102 were created by load 164708
(UCMFA149434): one object, two loaded lines, zero errors. Load 164738
(UCMFA149464) changed the title to `FSCR Events Extension Draft Updated 20261029`
and maximum capacity from 5 to 4: one object, one loaded line, zero errors.
Receipt-correlated owner readback verified both changes, retained Draft status,
all other checked parent scalars and the entire activity record. The activity
remains November 2, 2026, 10:00–11:00 Asia/Kolkata in OLC171027.
This fixture has not been activated; administrator UI visibility and learner
outcomes have not been tested. Other policies and lifecycle variants remain
incomplete. Evidence is under the project extension-20261029 artifact directory.

## 2026-10-30 resource and policy increment

See [current resource/policy implementation](resource-policy-implementation.md)
for instructor/supplier resolution, supplier normalization and preservation,
and capacity/waitlist/joining-rule preflight. These supersede earlier blanket
"not implemented" statements for those adapters. Instructor list writes remain
blocked by date eligibility/resource scope. Shared sign-in was renewed; the latest
findings and exact remaining work are in [current gates](remaining-capabilities.md).


Draft activity-only mutations now use the separate `phase=activities` adapter described in [current gates](remaining-capabilities.md). They cannot be mixed into a parent metadata update.
