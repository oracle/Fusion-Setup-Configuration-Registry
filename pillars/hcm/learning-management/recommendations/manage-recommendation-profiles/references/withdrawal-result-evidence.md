# Individual withdrawal result and preservation

`scripts/recommendation_withdrawal_result.py` assesses RW-AT-06 evidence locally.
It performs no authentication, reads, mutation, approval or retry. Its output is
`supplied_not_live_verified`; `acceptanceComplete`, `liveReady` and
`executionEnabled` remain false even when the supplied observations match.
Use this helper for supplied or historical evidence only. Live withdrawal is
unsupported: the direct REST route has been removed and Data Loader integration
is deferred. Profile cancellation is not a substitute.

## Evidence contract

Use `assess(case)` for one exact target or `assess_batch(cases)` to retain each
target's outcome. The CLI accepts a JSON array using `--input ... --dry-run`.
Target readback and preservation are assessed separately. Invalid or missing
preservation evidence leaves preservation unverified and the overall result
partial, while retaining an independently valid target readback, submission
uncertainty or failure. This does not convert an incomplete case into a pass.
Do not store real record snapshots, ETags or approval material in the repository.
The returned summary omits identities, business values, source URLs and ETags.

Each case contains:

- `scope`: environment HTTPS origin, recommendation `id`/`number`, `profileId`,
  `personId` and `learningItemId`, with IDs as decimal strings.
- `design`: the existing guard's unchanged offline design. It is absent for an
  already-withdrawn target; such a target must have no mutation attempt.
- `baseline` and independent `readback`: an observation envelope plus `record`
  containing the exact identities, linkage, `status`, `reasonCode` and `comments`.
  A readback must follow the recorded attempt and must not reuse its response or
  the baseline observation. Omitted request comments must remain unchanged;
  explicit comments and the reason must match exactly.
- `submission`: `kind` (`response`, `timeout`, `transport_error`, `not_attempted`),
  nullable `httpStatus`, timezone-aware `startedAt`/`finishedAt` and `sourceRef`.
- `before` and `after`: independent preservation envelopes. The before read must
  precede the attempt by no more than 60 seconds. The after read must follow both
  the attempt and the target readback. This is a local comparison window, not a
  guarantee that asynchronous work has settled or that there was no concurrency.
  For a composite before capture, use the oldest component observation time,
  not the time the aggregate file was written. All after components must follow
  the independent target readback. Retain component timestamps and provenance in
  the private capture manifest; recapture reads if the final window expires.

Every observation envelope requires the exact `scope`, timezone-aware
`observedAt`, `sourceKind=independent_read`, distinct `sourceRef`, `complete=true`,
`accessVerified=true`, and `errors=[]`. These fields are supplied assertions;
only the owning authorized reader can establish their provenance and completeness.
A denied, failed, partially paginated or missing read must not become an empty
collection. A digest or boolean supplied by a caller cannot authenticate evidence.

## Preservation projection

The authorized capture must provide all business fields in its qualified
projection, including explicit nulls for absent nullable fields:

| Domain | Required comparison |
|---|---|
| Parent profile | `profile.configuration` includes all `recommendation_contract.CREATE_FIELDS`, `recommendationProfileId`, `recommendationStatus`, `reasonCode`, `statusChangeComments`, `sourceId`, `sourceType`, and `additionalProcessingParams`; `profileCriteria`, `recommenderConfig`, and `resourceConfig` contain all business fields and complete children. |
| Enrollment | Complete learner/item `enrollments` collection: `id`, `personId`, `learningItemId`, `status`, `completionStatus`, `completionDate`. |
| Completion | Complete learner/item `completions` collection: `id`, `personId`, `learningItemId`, `status`, `completionDate`. |
| Unselected recommendations | Complete union of recommendations under the selected profile and recommendations for the selected learner/item, excluding only the selected recommendation. Fields: `id`, `number`, `profileId`, `personId`, `learningItemId`, `status`, `reasonCode`, `comments`. |

Collections are compared by identity, including additions and deletions; profile
children are compared independent of response order. Missing fields and duplicate
record identities fail assessment. Child capture must exclude representation
metadata such as links, ETags and audit timestamps. Statistics may be retained
separately but are not profile configuration. Expected changes to status counters
do not by themselves establish a configuration change. Qualify the protected
business projection and its capture adapter for the selected environment.
The persisted profile cancellation reason/comments and source/processing settings
remain protected even though they are not ordinary create inputs. Runtime
`processId` and `lastProcessedOnDate` belong with operational observations;
changing `processingRule` or `additionalProcessingParams` is a configuration
change. Record any normal processing separately without attributing it to the
withdrawal merely because its timing overlaps.

The comparison reports only these domains, fields and the observed time window.
For a multi-target operation, serialize attempts and capture a fresh before/after
window for each target. Other selected targets must remain unchanged during that
target's window. A single aggregate batch window with several changed targets
does not meet this single-target preservation contract; do not silently omit
those records or claim complete batch preservation from it.
It does not prove preservation of unprojected fields, unrelated tenant records,
future asynchronous effects, or the cause of an observed concurrent change.
An authoritative live projection/reader is still required before AT closure.

## Outcomes and next action

| Observation | Result |
|---|---|
| HTTP 200/204 plus matching independent readback and preserved state | Matching supplied evidence; retain source observations. Live acceptance remains separately qualified. |
| HTTP success without readback | Unknown outcome; read the exact target before considering another action. |
| Timeout, transport failure or error plus matching Withdrawn readback | Requested state observed, submission attribution unconfirmed; do not replay. |
| HTTP 412 | Version conflict, even if another actor has now withdrawn the record; refresh eligibility and review any revised action. |
| Already Withdrawn baseline, no attempt, unchanged readback | Already withdrawn; no mutation is needed. |
| Changed profile/enrollment/completion/unselected record | Preservation change; investigate concurrent activity and cause without claiming a Fusion defect. |
| Missing, stale, failed or mismatched evidence | Unverified; correct evidence rather than treating absence as success. |

Every result forbids automatic retry and gives a per-target next action. Mixed
batches retain completed comparisons alongside unresolved records; duplicate
target submissions are not synthesized. These comparisons cannot authorize a
new live attempt; no live withdrawal route is available in this skill.

## Explicitly agreed named controls (reduced acceptance scope)

`scripts/recommendation_withdrawal_bounded.py` provides a **separate**, opt-in
`named_controls_v1` assessment for a reviewer-approved bounded exercise. It does
not modify the exhaustive assessor, set its `baselineReady`, or establish full
RW-AT-06 acceptance. Use `validate_contract`, `validate_capture`, then `assess`.
Neither helper provides execution or approval. Live individual withdrawal is
unsupported and deferred.

The immutable contract identifies the exact target by its real number/ID,
origin and principal; the named unselected recommendation number/IDs; one named
readable profile; frozen management-record and profile-child field projections;
and the review/agreement reference. Do not insert inferred profile or learning
item IDs into management records. Profile control identity is independent of
whether target-to-profile lineage is exposed by the reader.

Every observation has that contract's fingerprint, an independent GET source
reference and timestamp, `readSucceeded=true`, `errors=[]`, and the exact
projected values including explicit returned nulls. Missing values must not be
manufactured. All enumerated controls must be present exactly once. Profile root
configuration includes the existing `PROFILE_FIELDS`; all three child collections
require complete count/offset/hasMore evidence and the frozen field sets.
Before-state freshness is measured from the **oldest** component (at most 60
seconds before dispatch); every after component follows the independent canonical
target readback. A receipt or duplicated observation never substitutes for a read.

Assessment requires a confirmed response and independent matching Withdrawn,
reason and comments values. Omitted comments compare exactly to the before value;
explicit text compares exactly to the request. Other projected target business
fields remain unchanged. Conflicts, failures and uncertain responses cannot pass
by observing Withdrawn alone. Named control changes stop dependent operations.
Serialize the attempts; the first withdrawn target is captured afresh as an
unchanged control of the second. Reconcile before proceeding; never replay a write.

The result labels a successful comparison `matched_bounded_supplied_evidence`.
It always keeps `fullPreservationVerified`, `acceptanceComplete`, `liveReady`, and
`executionEnabled` false. Any historical **revised** AT closure must be read with
its original scope; it does not establish current execution support. Explicit exclusions remain exhaustive
recommendation inventory, enrollment/completion coverage (no qualified positive
controls selected), additional learner UI, and unprojected/future effects. These
exclusions are deferred/unverified, never assertions that records do not exist or
that every related record remained unchanged. A future exercise that includes
qualified positive enrollment/completion controls needs its own reviewed contract.
