# Course creation, association and activation

Use the [Course live-session workflow](session-workflow.md); historical acceptance does not certify this migrated route.


This contract adds preparation, not a new executor. Use unchanged core Data
Loader, final readiness, assisted Task Hook rules and one exact-load approval.
New Courses can use the established separate Draft creation and association routes,
or the bounded combined creation route below. Activation remains separate.
Combined creation with one existing Active SPL passed target acceptance on
2026-10-07 in the recorded test environment. Multiple-SPL creation retains offline coverage only;
other association and activation paths retain their own acceptance boundaries.

Normal-session test-pod acceptance on 2026-10-17 also verified adding a second
existing Active SPL to an Active, Private Course with zero observed usage and an
unchanged Active, successfully processed custom CAP. Receipt-bound membership
readback and a separate comparison of 75 readable Course fields passed. This
bounded scenario does not certify nonzero usage, other roles or other targets.

Read [activity status and preservation](activity-association-status.md) for the
source-confirmed Draft/Active rule and separate learner-readiness checks.

## Evidence and supported scope

The reviewed Course registration uses Activities activityNumber as LOCAL surrogate
and learningItemNumber as PARENT surrogate. The root key remains learningItemNumber.
Canonical Describe advertises activities collection POST and a writable activityNumber;
the child's learningItemNumber is read-only REST data and loader routing information.
The supplied UI HAR shows successful existing-Event association with only
activityNumber in the body. Reviewed loader source supports child-only POST when
distinct LOCAL/PARENT keys are registered. These establish the proposed contract,
not certification of deployed loader serialization or current write grants.

Live metadata on the reviewed target did not expose payload inclusion/exclusion
flags. The saved registration evidence preserved parent-key exclusion and activity-key
inclusion. Record this limitation and prove the deployed behavior during separately
approved association acceptance. Known contradictory flags block the resolver.
Never invent absent metadata flags or change registration from this workflow.

One existing Draft or Active Course per association session is supported. Active
Courses can receive mixed eligible Draft/Active SPL/Event additions. Complete current
metrics and membership are required. The association-specific impact check permits
an additive load when all ten Course usage metrics are explicitly zero, complete
where-used and change-request collections are empty, and both membership reads
agree on every retained identity and status. Existing members alone are not usage.
Missing, null or malformed metrics never count as zero. Nonzero Course usage
may use the automatic [eligible SPL addition finding](spl-addition-impact.md).
It requires fresh child zero-usage/dependency evidence and the exact selector,
parent and membership checks. Other additions or Course where-used dependencies
retain reviewed `field_impact` findings bound to the exact baseline, as described
in [field maintenance](field-update.md). Supplied negative or stale findings are
never bypassed; unknown impact or pending reconciliation blocks. The source-backed
child-only POST contract above, exact selector and current mapping still apply;
independent receipt-bound readback is required. Parent-field impact rules are unchanged.
Preserve every existing member. Retain the
existing request fields: task manage-courses, operation update, exact object_key,
inputs.learningItemNumber and inputs.activities. Activity kind is self_paced or
event; intent is add or retain. Complete current membership must establish retain.
The [selector contract](spl-eligibility.md) independently establishes every addition.
Do not silently drop unsuccessful candidates or turn an existing membership into
a duplicate POST. Retain-only proposals produce no association load.

No removal, movement, replacement, reordering, legacy offerings, child activation,
or existing-parent changes with association are enabled. Unsupported rows stay
in the proposal and block the affected selection. A corrected subset needs a new
request, evidence, capture and approval.

## Mapping and captured input

### Optional generated-number creation with existing activities

Use `operation=create` and `inputs.activities` for one new Course and one or more
distinct existing eligible Draft/Active SPL additions, or exactly one existing eligible Draft/Active Event.
SPL requests use kind=self_paced; the single Event uses kind=event. Every row
requires intent=add. Mixed SPL/Event and multiple-Event requests are unsupported. Supply an explicit `learningItemStatus=ORA_DRAFT`, Public or Private visibility, title and approved
create fields; omit `learningItemNumber` and `learningItemId` entirely. Retained/removal rows, existing-course edits, new Event creation and activation
are outside this mode.

Before collecting approval-bound evidence, persist the request with:

```text
python -B scripts/course_write_handoff.py initialize --request REQUEST.json --context TASK-CONTEXT.json --project-root PROJECT --output INITIALIZED-REQUEST.json
```

This generates one `inputs.CourseImportKey` when absent. Resume from the retained
request; initialization reuses the same key and rejects changed intent at an
existing destination. The key is loader routing information, not a REST attribute
or an idempotency guarantee. Never generate a replacement key for the same request.

The current registration must map root `learningItemNumber` as LOCAL surrogate and
child `learningItemNumber` as PARENT surrogate, both with
`UserKeyAttrNames=CourseImportKey`. Both sections must register one `CourseImportKey`
as `ORA_USER_KEY` and include it in their UCM templates. Child `activityNumber`
remains LOCAL. Current canonical Describe must support both POSTs and every parent
business field. Known contradictory payload flags or a REST attribute named
CourseImportKey block. Missing payload flags are disclosed and require deployed
serialization acceptance; do not invent them.

`course_combined_create.collect_observation` extends the existing mapping gate.
Course create and update permissions, independent selected-owner read access, CAP, DFF and
all existing create requirements still apply. Each selected SPL/Event must resolve uniquely,
be Draft or Active, expose empty parent ID/number fields and pass the complete Course
selector. Missing or stale evidence blocks preparation; index lag is a prerequisite.

The derived checker mode is `create_with_activities`. Captured input contains one populated
learningCourses row followed by ordered activities rows. Every row shares the same
CourseImportKey and has RestAction=POST; no row supplies learningItemNumber. The
checker validates both complete sections, routing mappings, linkage, field values,
unique activities and row IDs, order and evidence expiry. Extra writes,
multiple native DAT streams, duplicated or reordered rows block. Validate empty
sections against current registration. Core converts captured input into execution
DAT/ZIP only after its live-session approval.

After accepted initiation, monitor the load every 30 seconds for at most
30 minutes unless the user requested submit-only. Use
the versioned `course_readback` dispatcher, which calls
`course_combined_readback.collect` with fresh independent Course and selected-owner read access:
retrieve each exact original SPL or Event through its owning resource, take its
returned parent ID and number, resolve
that number through the existing exact Course finder, confirm the ID and read the
complete returned activities link. Never identify a generated Course by title.
`assess` compares the retained activity identities, generated Course number, Draft
status, all approved fields and complete membership, reporting the Course and
each association separately. Load counts alone cannot establish business success.

Preserve partial successes without rollback or replay. If Course identity is
established, prepare only missing associations using the existing child-only
workflow with fresh evidence, capture and separate Core approval. Conflicting parent
identities or no authoritative identity require reconciliation; do not repeat
creation. An import key does not make a retry safe. The single-Event extension uses one
ZIP with one DAT: the Course row precedes its existing-Event association row.
It retains generated numbering and requires deployed serialization acceptance;
the UI HAR alone proves the child POST, not the combined loader path.

Controlled single-Event acceptance passed on 2026-10-08 in the recorded test environment with one
Active ORA_IN_PERSON Event. Core Data Loader reported success, and exact Event-parent
readback verified the generated Course number, Draft/Public fields, default CAP
and complete membership. One ZIP containing one parent-first DAT sufficed.
Evidence is retained in the course-existing-event-20261008 project. This confirms
that target and request only; ORA_WEBINAR remains offline-tested, and the result
does not establish portable registration, atomicity or safe creation retries.

Two ZIPs/two DATs are the
acceptance target: first create and verify Active selector-visible SPL content,
then create the Draft Course with association. Extra SPL activation or indexing
work remains an explicit prerequisite. The Learning Course Surrogate Test Oct-7
project verified this two-ZIP/two-DAT path on 2026-10-07: the generated Draft
Course and its one original Active SPL association matched every approved field
and complete membership through exact SPL-parent readback. This establishes
deployed serialization for that target and one-SPL request, not portable
registration support, atomicity, retry safety or multi-SPL live certification.

### Existing Course association

course_association_contract.collect_observation consumes current core schema,
registration and canonical Describe. It checks full component ancestry, UCM columns,
LOCAL/PARENT roles and writable activityNumber. Its assessment also requires fresh
selector evidence and the target's Draft/Active membership snapshot and applicable impact findings. All evidence uses
the existing request/principal/environment/Run Book binding and 15-minute lifetime.

The captured input has a header-only learningCourses section to identify the registered BO.
Only activities has populated rows, each with learningItemNumber, activityNumber
and RestAction=POST. The intended REST body has activityNumber only. Do not send
activityStatus, effectiveOf, synthetic root rows or parent fields in the child body.
Date-effective parent PATCH checks are not applicable to this child-only load.

The existing Course checker CLI remains unchanged. Its additive envelope mode is
association, with courseNumber, rows=[] and ordered activityRows. Each activity row
has rowId and payload containing those three exact DAT fields. loaderContract adds
activityContract with discriminator activities, parentDiscriminator learningCourses,
localKey activityNumber/LOCAL, parentKey learningItemNumber/PARENT, operations POST,
current attributes, payloadFields activityNumber and routingFields learningItemNumber.
course_write_preflight.checker_input derives this envelope from retained intent and
attributed metadata; do not supply hand-authored capability flags as evidence.

The session validator compares all populated captured rows, including their order,
parent linkage and complete fields. Missing, extra, duplicate, reordered or changed
rows block. Parent-only requests continue rejecting populated children with
UNSUPPORTED_CHILD_ROWS. Other child components are unsupported in both modes.
Expiry, size, directive, description and parent title/date checks remain. Digest
validation is retained only for historical artifact investigation. Passing returns
authorizesExecution=false; Core still owns the live-session approval.

## Separate activation readiness

Use operation activate, exact object_key, and inputs containing learningItemNumber,
optional learningItemStatus=ORA_ACTIVE and optional effectiveDateIntent. No activity
or other parent changes are accepted in this operation. An Active-status request
labelled update cannot bypass the activation gates.

course_activation_contract collects the exact Course and complete returned activities
links, resolves each supported owner identity with independent owner read access,
and captures current mapping for the sparse status PATCH. Match Event membership
category ORA_EVENT to owner subtype ORA_IN_PERSON or ORA_WEBINAR, retaining exact
number/ID checks; do not compare category and subtype for literal equality.
For new session readback, SPL membership may report category ORA_SELF_PACED;
require its explicit learningItemFormat to equal the exact owner subtype and
its status to match the owner. A missing or conflicting format/status blocks
verification. Legacy membership utilities retain their original contracts.
These are post-association
reads; association approval or loader completion is not membership evidence.

Activation requires the exact Draft Course ID/number, current operation-specific
permission, writable status PATCH mapping and the current or explicitly requested
effective-date context. Re-read this same Course for every operation; never select
another Course from a child Event number or a title-only approximation. Explicit
current lifecycle denials still block. The reviewed source supports status-only
Draft-to-Active without requiring an Active learning option; pod parity remains a
live acceptance concern. See [source contract](course-access-effects.md).

Learner readiness is a separate result: available only with attributable successful
owner checks; unavailable when there are no Active options; otherwise unknown.
Report unknown/unavailable readiness without blocking status-only activation or
claiming learner access. Do not fabricate readiness findings. Assignment counts
and manually asserted no-reconciliation decisions are not required for this
operation: status is absent from the inspected Course reconciliation attribute list.

Capture the preservation contract from the current Course Describe metadata and
read response. Preserve advertised supported fields, including the current
learningItemCompletionWorkflowEnabled, learningItemSupportedEvents and
learningItemCompletionSignalCondition fields. Preserve legacy completion fields
only when exposed by that target. Unsupported, advertised-but-missing and explicit
null are different states; missing advertised fields block, and nulls are never
manufactured. Do not infer semantic aliases between completion field generations.
Loader mapping checks apply only to submitted fields; obsolete unused template
columns do not block activation.

Prepare exactly learningItemNumber, learningItemStatus=ORA_ACTIVE, RestAction=PATCH
and effectiveOf=RangeMode=UPDATE, adding RangeStartDate only for explicit date intent.
Never activate children implicitly. Successful processing is followed by independent
readback of Active status, preserved fields, complete membership and each child's
identity/status. A successful job alone never verifies activation.

## Session validation and approval

Follow the [live-session workflow](session-workflow.md). Retain the selected
project, exact Course task and current independent business evidence. The runner
compares captured parent/child rows, linkage and order to resolved intent, and
requires complete final Catalog readiness. Display Core's unchanged preview and
use its single approval on the same process. No saved archive or preview authorizes
execution. Do not refresh metadata or rebuild input after approval.

## Live acceptance and readback

Qualify standalone SPL/Event and Course/Path-associated negative SPL fixtures through
read-only owner and selector checks first. The previously absent SPL cannot be
promoted to a positive fixture without new exact selector evidence. Never reuse an
Event already belonging to another Course as an assumed eligible fixture.

Perform one SPL association, then one Event association, then activation, each as
a separate validated and approved load. Capture title, status, visibility, CAP and
complete membership before each stage. Require expected successful row counts and
no failed rows, then retrieve the exact Course and complete returned activities.
Association must add only the approved identities and preserve existing membership
and parent fields. Activation must change only status to Active, preserving those
fields and membership. Report loader outcome and readback separately; stored
effective-date boundaries can remain unexposed.

After accepted initiation, check every 30 seconds
for at most 30 minutes under the Course monitoring contract, honoring stop requests. Failed, partial or uncertain results
are retained without automatic resubmission. Persist sanitized execution evidence
and token usage in the selected project during live execution. Selector/index lag
and unobserved changes after approval remain concurrency limitations.

## Receipt-bound association readback

At CRS.EVALUATE_RESULT use course_readback with the versioned Course submission,
original validation time, baseline and accepted receipt. It dispatches to
course_association_readback for association and receipt-bound activation checks. collect uses fresh read authorization;
assess verifies the same Course ID/number/status, preserves every original member
and checks each approved addition against its owner identity. Missing, replaced,
unexpected or duplicated members cannot verify. A partial load retains successful
additions and original membership; resume readback without resubmission.
Expanded parent fields, association and activation keep separate approvals.
