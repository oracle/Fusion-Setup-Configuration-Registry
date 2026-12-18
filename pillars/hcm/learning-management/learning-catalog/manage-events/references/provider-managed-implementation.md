# VILT delivery and provider implementation

## Implemented

`event_provider_contract.prepare` resolves Instructor Account through the lookup
owner and an exact active instructor/provider account, preserving conflicting
values. Use it on normalized activity rows before collecting bound foundations.
`provider_intent` retains activity_index, instructor_number, account_number and
provider_type for every selected activity. Account names/numbers are resolved
uniquely within the selected instructor directory; never choose the first match.
The prepared wire fields remain outside business workbook input requirements.

The event subtype is ORA_IN_PERSON when the event includes physical/mixed
activities, and ORA_WEBINAR for an entirely virtual event. An ORA_IN_PERSON event
can contain virtual-only activities alongside physical/mixed activities; do not
apply a parent-wide classroom requirement. Activities use ORA_ILT_ACTIVITY.
Virtual activities require an
explicit meeting and no physical classroom. Mixed activities retain classroom
checks. ORA_MEETING_URL requires a valid HTTPS URL without embedded credentials.
ORA_INSTRUCTOR_ACCOUNT requires an exact active Teams/Zoom instructor association.
The current meeting LOV and Describe were reread on 6 November 2026.

`event_vilt_intake.prepare` derives a missing parent subtype from the explicit
activity delivery answers and retains `delivery_intent` outside loader fields.
Existing explicit parent subtypes are preserved; a Webinar/classroom conflict
blocks instead of being silently rewritten. Intake, delivery, provider and
schedule gates compare each activity's own classroom/meeting combination to
its retained intent. An event-level classroom cannot silently turn a selected
virtual activity into mixed delivery. Classroom availability/capacity is checked
only for activities that use that classroom; instructor/account checks remain
per activity. Source capture and approval binding retain all intent values.
This heterogeneous graph is covered by offline capture/schedule regressions;
live creation, activation and Teams attendance acceptance remain separate.
Live read-only previously observed target verification on 6 November 2026 confirmed the lookup code,
enabled owner evidence, active selected account and same-load template fields.
This is preparation evidence, not live Data Loader acceptance.

Foundations qualify metadata, lookup, account and exact activity coverage.
Schedule validation preserves classroom, capacity and instructor checks.
Source preparation and Core capture independently require current qualification.
The approval summary retains provider accounts and discloses possible meeting
and invitation processing; Core retains exact-artifact approval and one-submit
ownership. Draft readback checks account association fields. Active readback
also requires a valid HTTPS generated meeting URL. Missing asynchronous provider
results mean reconciliation is required, never permission to recreate or replay.

Activation preserves provider fields and any generated URL in its full baseline.
The parent status update remains separate and uses registered effectiveOf.
Private audiences retain their independently approved audience load and readback.

## Provider validation implementation

`FoundationReads.validate_event_provider` delegates to the Events-owned
`event_provider_validation` adapter. It reads the username and provider account
number from the exact existing instructor association, checks current metadata,
and calls only validateProviderUser through Core REST transport. No username is
inferred from the HCM person or provider integration account. Missing stored
values require user/owner correction. Username, request and raw response remain
ephemeral; saved evidence contains account identity, binding and outcome only.

Source-backed request: `{ "payload": { "instructorNumber": "...",
"providerAccountNumber": "...", "instructorProviderUserName": "..." } }`.
The action route uses the instructor number. Content-Type is
application/vnd.oracle.adf.action+json. A dictionary result with null/absent
errors is accepted; missing results, errors, malformed templates, HTTP failures
and timeouts block. HTTP success alone never proves provider validation.
A successful request-bound result can be shared by both activities using the
same account. Failed/uncertain calls are reserved and never automatically replayed.

Inspected HCM CodeSearch Main-HCM-Learning/learning-administration-ui:
- instructor-details-page.js revision 46bce36d0d922a9b02266763afcadd27c0489e61,
  lines 260-267: request builder.
- validateVirtualAccountChain.js revision e62fd0ba8f307a22ad3f1bdda95af9a3d0727851,
  lines 23-30 and 40-57: endpoint, content type and result handling.
- Index update displayed: 5 November 2026 14:06:20 UTC.

These indexed revisions are not proof of deployment in previously observed target. Target validation
errors remain blockers; there is no speculative ID-based fallback. Learning
Resources design specification v7 requires account validation before use, but does not explicitly
require a new action on every Event activation. The current activation adapter
retains fresh validation as its conservative policy while live acceptance proceeds.

## Scope and acceptance

Mixed Teams Draft preparation/capture and activation integration are implemented
and offline tested. Synthetic mixed Draft creation and complete graph readback
passed on previously observed target in request 212579 (UCMFA196121): Event OLC564348 with activities
OLC564350 and OLC564353; one object, three loaded lines and zero errors. Exact
classroom, instructor, meeting-type and provider account values matched. Neither
Draft activity had a meeting URL at observation. This does not establish when
provider processing creates meetings. Live provider-user validation passed using the source-backed adapter. Full
activation preparation stopped at instructor availability: Meg returned
ORA_BOOKING_NOTAVAILABLE for the first unchanged persisted activity; an
identity-only exclusion lookup returned HTTP 500. Another booking versus
self-booking is unresolved. Activation and generated-meeting verification remain
not run; changing instructors or ignoring this result is not an accepted fix.
## Expanded implementation and remaining acceptance

- `event_vilt_intake.prepare` normalizes explicit delivery and meeting answers
  after resource resolution. No instructor, account or meeting URL is invented.
- `event_delivery` validates virtual/mixed URL and Teams/Zoom definitions against
  current meeting LOV, registered columns and writable fields. Workbook and Core
  capture independently require fresh request-bound delivery evidence.
- Webinar activation preserves meeting type/URL and provider fields. Provider
  validation is required for managed meetings; supplied URLs do not trigger it.
  Active provider readback requires a valid generated HTTPS meeting URL.
- Teams-only breakout rooms require an instructor account and current-session
  effective ORA_WLF_ENABLE_ADVANCED_MEETING_OPTIONS=Y. No profile is changed.
  Existing attendance threshold/unit/outcome checks remain in force. Generated
  attendance confirmation and QR links are read-only; learner outcomes remain
  unverified.
- Unchanged instructor windows use exact activityNumber only. HCM Bronze
  LearningInstructorsVOImpl.java lines 213-262 shows explicit windows bypass
  self-exclusion. The number-only branch resolves its own learning-item ID;
  Event child activityId is not assumed identical. Changed-window self-exclusion
  needs its own qualified contract. Target deployment revision is unknown.
  previously observed target number-only qualification returned HTTP 500 and remains blocking.
- Replacement Draft OLC568095 (request 215022) and both revised schedules passed
  live readback. The original Draft is preserved. Neither event was activated.

Virtual-only, supplied-URL, Zoom and breakout implementations require live loader
acceptance and persisted/provider/learner verification before certification.
Webex/Adobe-style providers lack qualified Event template-field and behavior
contracts. Existing provider meeting replacement/rescheduling, active learner
notifications, cancellation/reactivation/closure/deletion and attendance-outcome
processing require separate owner contracts and retained Core approval. No direct
meeting/REST mutation fallback or automatic replay exists. Live writes require
fresh complete preflight and the retained Core workflow.

Sources: [Create Event API](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningevents-post.html)
and [Teams usage](https://docs.oracle.com/en/cloud/saas/talent-management/favcl/use-microsoft-teams-with-oracle-learning.html).
