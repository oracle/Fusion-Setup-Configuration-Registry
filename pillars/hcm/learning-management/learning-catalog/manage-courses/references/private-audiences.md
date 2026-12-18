# Add audiences to a Private Course

Accept Person (exact name, person number or work email), User Group (exact name
or number), and mixed selections. Resolve 1–100 exact references; ambiguous,
missing, duplicate or inaccessible references block. Do not create people/groups
or expand group participants. Active groups with successful processing are ready;
an active group needing processing carries the shared association-only warning.
Other processing states block. Association success is separate from learner access.

This is an additive workflow for a verified existing Draft/Active Private Course.
For new Courses, complete ordinary parent creation and independent readback, then
start this separate operation with the returned Course number. Keep the original
creation receipt. Never add audiences by recreating the Course, changing its
visibility, assigning learners, or modifying its administration profile.

## Inputs and route

Enter through the implementation router and retain the selected project, active
Run Book and exact Manage Courses task sequence. Use `course_audience.normalize`
with `task=manage-courses`, `operation=update`, `object_key=<exact Course number>`,
and `inputs={"learningItemVisibility":"PRIVATE"}`. Optional `object_id` must match
the independently retrieved Course. Retain `audience_intent` outside parent fields:

```json
[
  {"type":"Person","reference":{"kind":"number","value":"P001"}},
  {"type":"User Group","reference":{"kind":"name","value":"Example group"}}
]
```

Refresh local task context through the Core project planner so Manage Courses
declares both `learningCourses` and `learningItemAudiences`. Do not alter the
server Run Book. Collect current request-bound identity and Course read/update
access. Require the exact Course's returned `userActionHints` child to contain
`CAN_EDIT`. Audience-create access uses the exact source-backed role mapping or
an attributable current allow audit. When neither establishes a grant, the
Course-only Core Data Loader route may use `status: assessed`,
`grantsVerified: false`, with an explicit warning that Fusion enforces the
approved audience write. Successful metadata reads are never a write grant.
Invalid supplied audits, explicit audience/directory/loader/Course or person-scope
denials, failed reads, stale identity and changed targets remain blocking.

`course_audience.prepare` delegates exact directory, current Describe and
standalone loader qualification to the existing audience owner. It independently
resolves the Private Course, reads all audience pages using
`findAudienceByLearningItemId` (excludes CAP contributor relations), preserves
existing memberships, and proposes only missing associations. Unknown or duplicate
existing relations block. Zero missing rows is a no-op.

Start the retained host from the repository root:

```text
python3 pillars/hcm/learning-management/learning-catalog/scripts/course_audience_load.py --project project/<project> --request <project-request.json> --evidence <current-access-evidence.json> --task-context <project-task-context.json> --sequence <selected-sequence>
```

Use Python 3.11+ with the existing identity-verification dependencies. `--help`
performs no reads. `--check-only` qualifies the proposed associations without
starting a Core session; it still performs declared current read-only checks.
`--properties` must select the same target and trust profile as the project.

## Core capture and approval

The host starts one Core Data Loader process using private CSV input. Core owns
DAT/ZIP serialization, authentication, upload and initiation. Only the standalone
audience section is accepted, with the exact missing rows, `RestAction=POST`,
`learningItemType=ORA_COURSE`, verified `learningItemId`, and resolved `sourceType`
(`ORA_PERSON` or `ORA_LEARNING_ORGANIZATION`) / `sourceTypeId`.
No parent writes, generated relation IDs or administration relationships appear.

Evaluate the emitted Task Hook resources in their exact order against this
audience-only operation. Use `course_audience.prepare` for identity, access,
registration, field, duplicate and preservation checks; scalar Course fields,
Course activity edits and their parent DAT checker are not this load. Never
mark an unknown resource or unresolved applicable check passed. Send the complete
`rules` results, then `preview`, using the existing Core protocol. Display Core's
Markdown unchanged and show audience warnings/evidence expiry in the user's zone.
After the user's contextual approval, send
`{"command":"approve","user_authorized":true}` to this same retained host.

Approval is valid only for that live capture. The host rechecks Course identity,
existing membership, exact resolved people/groups, metadata, schema and access,
and freezes execution source/context before the first possible write. Changed or
expired evidence cancels the proposal and requires a fresh preview and approval.
No saved approval or another parent/load receipt authorizes this operation.

## Monitoring and recovery

The host reserves an authoritative per-Course journal before dispatch. Alternate
checkpoint names cannot bypass an uncertain or accepted attempt. Core initiation
is attempted once. Show its initiation Markdown immediately; monitoring checks
every 30 seconds for at most 30 minutes and can be interrupted. Readback must show
all originally present and selected associations and unchanged Course fields.
Preserve partial successes, errors and attributable external IDs; an empty query
is not proof of success. Do not replay uploads or writes after uncertainty.

`--resume` monitors and verifies the same saved audience receipt. An unresolved
or failed attempt requires reconciliation, not a new load. After verified success,
a later separately requested addition may start a fresh proposal/approval while
retaining history. Removals, replacement and enrollment remain unsupported.
No ESS job is introduced by this audience-only workflow.

Persist sanitized diagnostics, receipt and verification under the selected
project; register artifacts and skill runs and append token estimates. Do not
persist captured CSV/DAT/ZIP, Core preview IDs, approvals, raw identity responses
or credential material. Report input, access, metadata, transport, Fusion API,
process/timeout and persistence failures without claiming learner visibility.

## Evidence and acceptance

Oracle's current cumulative [Create a learning item audience](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningitemaudiences-post.html)
reference, checked 2026-11-06, includes Course as a parent type and Person/User
Group source values. The latest Learning readiness documentation reviewed was
[26D](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-t78656.htm).
The shared server-generated-field and finder evidence remains in
[SPL audience source evidence](../../manage-self-paced-learning/references/audience-source-evidence.md).
Those contracts do not certify a target deployment. Current registration,
permissions and independent readback remain mandatory. Offline tests establish
adapter behavior. Controlled live acceptance on 2026-11-06 verified one Person
addition to an existing Draft/Private Course through the retained Core Data
Loader session without a manual security audit. The source-backed Learning
Specialist mapping and current Course `CAN_EDIT` check passed; one association
loaded with zero errors, and independent readback verified the expected audience
and unchanged Course fields. No ESS was required. This certifies that recorded
test scenario only; the unmapped-role `assessed` fallback and other deployments
retain their offline coverage and current target qualification requirements.

### Source-backed access

Live indexed source reviewed 2026-11-06, HCM Bronze
`src/META-INF/jazn-data.xml` revision `/st_fusionapps_pt-v2mibhcmbronze/265`
(2026-11-01): lines 2324–2353 include `ORA_WLF_LEARNING_SPECIALIST_JOB` in
`ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING`; lines 22989–23007 grant
`WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV`; lines 19185–19188 explicitly include
`learningItemAudiences` actions `get,describe,create,delete`.
Use only complete, active, exact-user SCIM role evidence for this mapping.
The source mapping does not certify the target's deployed security policy;
disclose that limit and retain Fusion enforcement. Other roles gain no inferred
audience grant from their Course permissions.

VBS `Main-HCM-Learning/learning-administration-ui`, indexed 2026-11-06,
`course-details-page-template.html` revision
`46bce36d0d922a9b02266763afcadd27c0489e61`, lines 143–154, binds the shared
audience fragment to `ORA_COURSE` and the current `canEdit` result.
`course-details-page-chains/updateLearningItemObject.js:34` combines Course edit
permission with the server `CAN_EDIT` hint. The shared `addAudienceSaveChain.js`
revision `9f5508bf64c0274f41ab7cca2443d79d4f7047c9`, lines 27–72, validates the
selection, skips duplicates, calls audience create and handles Fusion errors.
No separate manual audit-report lookup was observed in that path. FSCR retains
its existing Core Data Loader route and separately approved capture; this source
does not authorize direct REST submission or certify the exact target build.
