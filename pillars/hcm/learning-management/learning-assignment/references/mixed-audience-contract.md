# One profile with mixed native audiences

Use this contract when one administrator profile contains more than one criterion
and at least one is FILE, Direct reports, Org or User group. This adapter also
handles a single User Group under the [group contract](user-group-contract.md). Supported types are Person
(`ORA_DEST_INDIVIDUAL`), person-list attachment (`ORA_DEST_PERSON_FILE`), Direct
reports (`ORA_DEST_DIRECT`), full reporting hierarchy (`ORA_DEST_ORG`) and existing
User Group (`ORA_LEARNING_ORGANIZATION`), in any combination. Several managers,
groups, individuals and distinct files may be retained.
Events use [Once processing and specific Required deadlines](event-create-contract.md).
Required/Voluntary, Once/Continuous and Course/Path/Self-Paced use the existing
[administrator matrix](administrator-create-contract.md), current target holds
and Core approval. Existing Worker assignment filtered lists extend this adapter under [their contract](worker-filtered-list-contract.md). Existing analysis reports extend it under [their contract](analysis-report-qualification.md), including a single report. Existing Learning filtered lists extend it under [their contract](learning-filtered-list-contract.md), alone or alongside Worker lists. Inline lists remain outside this release. A mixed profile is one root and one atomic requested population; never
split it into profiles or flatten a hierarchy into a file.

## Preparation and exact capture

Business quantities use `scripts/profile_values.py` numeric semantics at capture
and review boundaries: `30`, `"30"`, `30.0` and `"30.0"` compare as the same
number. Whole-day, month, year and calendar fields still require positive whole
values within their existing bounds. Booleans, non-finite values, changed numbers
and malformed text fail. All section/row/field membership, identifiers (including
leading zeros), codes, parent keys, audience order and attachment bytes remain
strict. This comparison never changes captured sources or approval digests.

Use [mixed_audience.py](../scripts/mixed_audience.py) `CapturedMixedAudience`
with the effective native profile, current Core schema and ordered selections:

- Person/Directs/Org: a unique temporary `reference`, native `type` and independently
  resolved `person` containing PersonId and PersonNumber.
- FILE: unique `reference`, type, retained `prepared` result and current
  `username`. An optional `criteria_source_key` must be a distinct nonnumeric
  staging token; otherwise the builder allocates it once. Current text mappings
  and capture checks follow the [person-file contract](person-file-source-contract.md#collision-protection-and-evidence-reuse).
  Optional `key_mappings` are checked if supplied; history and hidden flags are
  not create prerequisites. Omit AttachedDocumentId and let Fusion generate it.
- User Group: unique `reference`, native `type` and intact `group` observation
  from `user_groups.resolve`; keep its ID/number, title, current participant count
  and private membership evidence. Missing groups cannot pass or be created here. An empty group alone cannot
  satisfy the audience gate. The builder emits only the native group criterion, never its roster.

- Analysis report: unique `reference`, type `ORA_DEST_ANALYSIS` and intact `report` observation from `analysis_reports.resolve`. Keep exact reportName and folder binding; require fresh unchanged catalog metadata before capture and readback. Advance population is unknown on the native route.

The existing builders validate each component. The combined source has exactly
one `learningAssignmentProfiles` row, all `learningAssignmentProfileCriteria`
rows and every `personAttachment` child with its exact parent key. Non-FILE
criteria omit generated IDs. FILE retains its qualified LOCAL criterion key and
attachment PARENT linkage. Distinct files require distinct filenames and source
criterion keys so saved linkage can be matched without guessing. Identical type/person
criteria or identical prepared file content are duplicate selections. A person
appearing by different methods is an intentional overlap, not an input duplicate.
Conflicting person numbers for the same ID across sources require fresh identity
resolution; never choose one silently.

Retain the context privately through Core capture and readback. Supply
`population()` to the existing Core source-preparation route. With current
`mixed_context`, `audience_sources()` and native criteria, call connected
`review_for_proposal`. On the released route use `population=None` and
`reference_observations` keyed by selection reference. Each observation must be
fresh, resolved and bound to the same environment, principal, Evaluate As and
learning item. Person/manager observations come from `resolve_assignment_person`
and bind exact ID/number. FILE observations come from
`resolve_assignment_person_list` after every entry resolves, and bind the
retained content SHA-256. These envelopes describe actual authorized owner reads;
a caller-created dictionary cannot establish privileges or completeness.
For groups use the fresh complete `resolve_assignment_user_group` observation,
bound to the same context and retained membership. Show the group summaries from
`population.evidence.user_groups` in the proposal. Membership or group-state drift
requires refreshed preparation, not silent replacement of the selected source.

Person plus FILE without a hierarchy has an exact retained static union. With
Directs/Org, the advance eligible count remains unknown and requirements audience
compliance partial under [the released policy](released-create-compatibility.md).
Show: “Fusion will combine these audiences during processing. I’ll check the
resulting assignments afterward; the total eligible learner count is not verified
in advance.” Strict requirements or explicitly requested advance-count validation still
requires complete secured evaluation for every criterion. Never discard a
failed/empty/stale population result to fall back to native expansion.

After actual Core capture, call `bind_capture` with the entire captured native
population, in addition to ordinary task/configuration/batch checks. It compares
every root, criterion, attachment byte and parent key with the retained source.
For any FILE selection, also pass `schema=current_schema`. Capture revalidates
current text mapping types/lengths, exact nonnumeric LOCAL/PARENT keys and bytes.
Optional `file_key_mappings` must match current identities if supplied. Missing
history or API-hidden flags do not block; changed/unsupported mappings or content
invalidate an earlier capture. Non-FILE rows need no FILE mapping evidence.
Changed sources require new preparation/capture/preview; no partial source may be
approved. Keep Core's one immutable contextual approval. Close the private context
after readback or explicit stop/expiry; do not persist rosters or file bytes.

## Processing and combined learner results

Use the existing declared processing/monitoring route and its receipt correlation,
bounds and diagnostics. Do not submit process again merely because an upload
succeeded without a processing ID. Follow the saved same-origin profile, criteria,
attachment and native `assignmentProfileRecords` links through Core REST. Read all
pages, all outcomes and null/error placeholders; a success-only query cannot prove
completion. Verify the selected target's native record view before relying on its
combined result semantics. Pass the actual observations to `reconcile` only with
terminal successful load, attributable terminal processing and complete criteria,
attachments and records. An Active profile or loader acceptance alone cannot set
`processing_complete=True`. If terminal processing or complete native result
coverage cannot be established, report created/processing unverified and retain
the precise next check; do not claim assignment completion.
For groups also supply fresh after-processing `group_observations`, `context`,
aware `now` and freshness bound under user-group-contract.md. Reconcile a changed
source group against the original run without replaying profile creation.

Reconciliation checks the matching saved root/item/settings, all and only selected
criteria, exact manager/person identity, unique generated criterion IDs and
nonnegative counts. Each Person must have count one; each FILE count must match
its retained unique roster. Match every saved attachment by unique filename and
actual criterion parent ID, with unique real document IDs and FILE datatype.
Returned bytes, when available, must match; metadata-only readback does not prove
saved byte equality. Exact pre-submit capture and retained static learner outcomes
remain required.

The learner view is a combined native union. Do not add criterion counts to claim
the unique expected learner count. For hierarchy mixes, those counts provide
bounds only: largest criterion count <= unique union <= sum of criterion counts.
Every retained static learner must occur. For static-only mixes the observed set
must exactly match the retained union. An independently captured secured expected
population, if available, adds exact union comparison; never derive that expectation
from the returned assignment rows. Group members must occur in that union;
without a hierarchy, compare the exact
union of retained Person/FILE members and independently read current group
members. A group's criterion count must agree with its complete membership.
Check unique person and record IDs, exact profile/item/requested type,
Active/Created or explicit error outcomes, and required
due dates. Missing identities, pending records, duplicate records or inconsistent
counts remain UNVERIFIED. Explicit learner errors produce PARTIAL_SUCCESS/FAILED
with a nonzero result; zero terminal work is NO_WORK. Preserve every outcome and
never remove learners or replay a load to repair it.

Report the native-union verification basis and
`independent_hierarchy_membership_verified=false`. This establishes observed
native business outcomes, not independently verified workforce membership.
Do not feed a hierarchy mix into `bind_readback_completion` by manufacturing
`expected_people`: that helper requires a captured complete roster. Retain the
mixed result directly when no processing job ID exists. Actual correlated job
tracking and conditional ingestion retain their existing qualification/approval
rules. Future Continuous changes, ESS success, ingestion and search visibility
remain separate evidence requirements.

For multiple requested profiles, apply [batch planning](profile-batch-contract.md)
without breaking a mixed profile apart. Across profiles, repeated recipient/source
keys and same-item processing barriers still require the existing isolation.

## Evidence and acceptance boundary

Read-only source reviewed 3 November 2026 supports composition:
the UI submission module
`buildPostPayload` iterates audience selections and handles FILE separately;
the existing component adapters qualify native linkage. The following server
sources were inspected in HCM Bronze.
LearningAssignmentProfileCriteriaVOImpl.java
lines 164–202 rejects repeated type/recipient keys, not cross-type overlap.
AssignmentProfileRecordsVO.xml
lines 111–168 outer-joins destination membership to assignments, retaining missing
record placeholders; lines 169–223 use UNION with the manager-root branch. It
exposes no criterion ID for assigning an overlapping learner to a source count.

Local regressions cover one-root composition, all four methods, overlap, multiple
files, exact capture, freshness/security context, strict-mode evidence, matrix
rules and incomplete/error outcomes. No live mixed-audience load was submitted
for this update. Source build equivalence to the deployed target is unverified;
current schema, access, native result semantics and full readback remain runtime
requirements. Historical individual/FILE/Directs/Org live tests are component
acceptance, not live acceptance of their mixed combination.
