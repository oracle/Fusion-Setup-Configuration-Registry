# Existing User Groups as assignment audiences

Use this contract for administrator profile creation with an existing Learning
User Group, alone or mixed with Person, FILE, Directs or Org criteria. It applies
to Required/Voluntary and Once/Continuous within the existing catalog matrix;
Events remain Once only. Continuous evaluation and renewals are separate rules.

## Business input and missing dependencies

Accept an exact accessible group name or number. Do not require an internal ID.
On the Audience workbook sheet select **User group**, put the name/number in
**Reference**, and optionally select **Group name** or **Group number** as the
Identifier Kind (legacy Name/Number labels remain valid intake). A blank kind
checks both meanings without preferring either.
Names are exact, case-preserving matches. Several matches, including a name
matching another group's number, require explicit selection by group number.

Show title, number and available participant count for candidates. Use the group
number for names containing unsupported query escapes such as backslashes. For the
resolved group show the complete current active participant count and observation
time; label the advertised count unavailable when omitted. This is group
membership, not a guarantee of item eligibility or generated assignments.
An empty group contributes no members and cannot satisfy the nonempty-audience
gate on its own. Keep its zero count visible. A mixed audience can retain it when
another selected source satisfies the profile gate; never discard the group or
replace it with individual people.

A complete no-match returns the dependency `CUSTOM_MANAGE_USER_GROUPS`, owned by
[Learning Audience / Manage User Groups](../../learning-audience/manage-user-groups.md).
Ask for a corrected reference or route the missing dependency to that capability.
Do not create a missing group in this assignment workflow. Inactive, unsettled,
empty or inaccessible groups need their specific recovery action. A denied,
failed, incomplete or timed-out read is not evidence that a group is missing.

## Selected Core reference step

This is part of `LAP.RESOLVE_REFERENCES`, through
`resolve_assignment_user_group`, after normal project, task readiness,
environment/principal, catalog and read-access checks. Reuse Core REST with
Framework 9; the helper receives the authorized Core GET callback and current
`learningOrganizations` Describe. It does not log in, use a private API, create
groups or select a new execution route.

Call [user_groups.py](../scripts/user_groups.py) `resolve` with the Reference,
optional `identifier_kind='name'/'number'`, current Describe and context containing
origin, environment, principal, Evaluate As and selected learning item. Current
Describe must advertise the chosen queryable fields and collection GET. Exact
`q` equality queries escape apostrophes and are encoded by Core. This selected
name/number discovery complements the Audience owner's existing exact-ID/number
reference contract; it never scans every group or calls a search POST.

Complete bounded pagination, distinguish ambiguity from no-match, then independently
query the chosen numeric group ID and reread its returned `@context.key`, encoded
once. Require an Active group and succeeded source processing. Read every page of
its returned `participantPersonList` link. Only active, nonremoved persons count;
inactive records do not count. Reject duplicate identities, unknown statuses,
incomplete pages and advertised-count discrepancies. Do not submit source-group
reconciliation as a fallback.

For a private group, resolve the authenticated principal's person ID through its
existing owner and supply `principal_person_id`. Require that person in the
complete current active/nonremoved `managerPersonList`, using its returned child
link. Being a participant or appearing in unresolved manager criteria is not
proof of management rights. Missing membership/access evidence blocks that
selection. Follow only exact same-origin links beneath the selected opaque key.
Reread the group after child pagination and reject identity/status/count drift.
Read errors propagate without automatic retries or broader-security fallback.

The result retains the group identity, title, number, item key, current private
membership, participant count, observation time and target/security binding with
an integrity digest. This is a private owner observation, not write authorization.
Keep it in memory and use sanitized counts/codes for project diagnostics.

## Native preparation, proposal and capture

For both a single group and a mix use `CapturedMixedAudience` in
[mixed_audience.py](../scripts/mixed_audience.py). Each group selection contains
unique `reference`, `type='ORA_LEARNING_ORGANIZATION'` and `group=<resolve result>`.
Its builder checks the current Core root/criterion schema and PARENT
`AssignmentProfileImportKey` linkage. It emits one criterion containing the
canonical group ID/number and omits the generated criterion ID. The participant
snapshot is never emitted as Person rows or a FILE. Continuous therefore retains
the native group reference and can reflect future membership changes.

Use the retained context as `mixed_context` in `review_for_proposal`, even for one
group. Supply fresh `reference_observations` keyed by selection reference. Show
`user_groups` (also in native `population.evidence.user_groups`) in the business proposal; preserve the title,
number, advertised/complete participant counts and observation time through
proposal selection. Revalidate before Core capture; changed identity, membership,
context or stale observations require revised preparation and proposal. Strict
audience evaluation still needs its actual complete secured provider; it cannot
replace these group reference/access/nonempty checks.

Compare all actual Core-captured rows with `bind_capture`, then run unchanged
task rules, native metadata/LOVs, duplicate, configuration and batch checks and
Core's normal immutable preview approval. Repeated canonical group criteria are
duplicates; overlap with another group, person, file or hierarchy is native union
membership, not a reason to drop a source. Multiple profiles retain existing
recipient-key isolation and same-item processing barriers.

## Processing and learner verification

Use existing profile monitoring, receipt correlation and ESS approval policy.
After attributable terminal processing, read the complete saved profile,
criteria and native learner-union view, including errors and missing-record
placeholders. Supply `reconcile` with fresh `group_observations`, `context`, aware
`now` and freshness bound (default five minutes) as well as the normal completion flags. Each group
must still match the retained identity and initial membership, and its saved
criterion count must agree. A changed group returns
`USER_GROUP_CHANGED_RECONCILE_REQUIRED`; reconcile the original run without replay.

Require all current group members in the returned learner union. Without a
hierarchy, the union of groups and captured Person/FILE members is compared
exactly. With Directs/Org retain the existing complete native-union checks and
count bounds; do not claim an independently verified hierarchy roster or add
overlapping criterion counts. Preserve individual learner errors as partial/failed
results with nonzero status. Report creation, processing, learner results,
ingestion and search visibility separately. Initial readback does not certify
future Continuous cycles; later cycles must use then-current membership, not
freeze the initial roster or resubmit the profile.

## Evidence and limits

The supplied design specification rule requires accessible group name/number, title/number/count
display, a retained reference for Continuous and nonempty audience validation.
Oracle's [current cumulative assignment guide](https://docs.oracle.com/en/cloud/saas/talent-management/famla/create-and-manage-learning-assignments.html)
lists user groups as assignment audiences; its cumulative documentation route was
verified through the [current Talent Management library](https://docs.oracle.com/en/cloud/saas/talent-management/).
The [public criteria create schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningassignmentprofiles-learningassignmentprofilesuniqid-child-learningassignmentprofilecriteria-post.html)
exposes criterion type, ID and number. Current target Describe and loader mapping
remain mandatory; the generic public schema is not group-specific acceptance.

Read-only Claw/ADEHub inspection on 10 November 2026 resolved HCM Bronze to label
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261028.1142`:

- `DefaultAssignmentProfilePersistenceHelper.java`, revision 37, lines 793–831:
  group ID validation and private-group processed-manager access checks.
- `LearningAssignmentProfileCriteriaVORowImpl.java`, revision 6, lines 387–410:
  group number resolves to the native LearningItemId.
- `DestinationProcessAMImpl.java`, revision 31, lines 434–446: group membership
  dispatch through `UserGroupsDestinationHandler`, with distinct person IDs.

These files are under
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/events/assignments/`,
in `profiles/persistence`, `view` and `applicationModule` respectively. ADEHub's
resolved label differs from the 8 November search index; do not treat either as
proof of target deployment parity. Local synthetic tests qualify the connected
adapter, including Once/Continuous reference retention. No live group-profile
load or future Continuous cycle is claimed by this change.
