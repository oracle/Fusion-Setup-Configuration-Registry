# Local preparation and reconciliation

The task release boundary applies to all helpers below. They have no network or
approval authority. Keep inputs and outputs containing business references in a
private workspace. A local proposal is not a Core approval or registered import.

## Inputs

Use `recommendation_intake.py` for normalized business intent and
`recommendation_bulk.py` for the linked XLSX. For CSV or pasted tab-separated
tables, `recommendation_tables.py --input <private.json> --dry-run` accepts:

```json
{
  "texts": {"Profiles": "Profile key,Include in load,...\n...",
            "Selections": "Profile key,Selection kind,...\n...",
            "Audiences": "Profile key,Selection method,...\n..."},
  "context": {"operationDate": "YYYY-MM-DD", "timeZone": "Area/City"},
  "delimiter": ","
}
```

The ellipses above denote omitted examples, not literal valid input. Use the exact
headers in the workbook layout. Tables are keyed by sheet name; an absent table
is empty. Parent inclusion and child requirements are unchanged. All values stay
text, preserving leading zeros. Source rows are CSV/TSV record positions (header
1, data 2), including for quoted multiline values. Formulas are rejected as input.
Meaningful unknown columns are reported, not discarded. No CSV import capability
is enabled by accepting CSV as business intake.

## Reference evidence

Use the shared [name-resolution review and owner recheck](name-resolution.md) for
supported named destinations/resources in creation and maintenance. Existing
number/ID resolution remains available; the mapper continues to require resolved IDs.

`recommendation_references.records`, `resolve`, and `audience_union` consume
normalized snapshots from the route's declared readers. Each snapshot binds to
environment, administrator principal, input fingerprint, observation time and
source reference. Complete contiguous pages are required. Matching identifiers
must all agree; exact-name ambiguity blocks that unit. Eligibility predicates
require exact values and types. Default freshness is 300 seconds and cannot be
extended by the caller. This validates supplied evidence, not its authenticity.
Only the selected Core route may obtain/authenticate it. No new endpoint is implied.

Saved audiences require evaluated membership, not only their definitions. Union
is accepted only when explicitly established by the service. Overlap collapses by
person ID while retaining contributing criteria. No AND/exclusion semantics are
inferred from prose. These helpers do not grant access or create prerequisites.

Specific Career Role names use the [Career Role reader](career-role-name-resolution.md).
Retain its `resources` plus `resourceScope` only for a complete same-session
result; questions/blockers never release partial resource mappings. Rebuild after
expiry or restart; a durable local proposal is not a reusable lookup grant.

## Mapping and immutable subset

`recommendation_mapping.py` maps the local contracts described here and in
[additional profile mappings](variant-mapping.md).
Each applicable gap/skills switch requires `matching` evidence keyed by business switch,
with exactly `value` (Yes/No), `code` (Y/N), and a nonblank `basis`. Blank input
requires an applicable default basis; explicit input must equal the supplied
effective value. Applicability is recomputed from the business selections.
Notes to Recipients and unqualified combinations remain blocked. Saved-list
mapping requires the complete captured evaluation contract in
[additional profile mappings](variant-mapping.md); a list ID alone is rejected.
Never pass unresolved fields as generic JSON.

`recommendation_prepare.py --input <private.json> --dry-run` combines mapping and
proposal building. Inputs are `assessment`, `evidence`, explicit `selectedKeys`,
`target` (`environment`, HTTPS `origin`, `principal`), positive `version`, and
timezone-aware `now`. All selected units must map. Other blocked units stay visible.
The operation date must still be current in the stated timezone. Each unit retains
its parent key, exact request, section and mapping fingerprints, expanded audience
origins and required execution checks.
Changed input, target, subset or version changes the proposal fingerprint.

The selected route must independently validate target metadata, evaluate the
[creation access policy](create-access-policy.md), and validate actual column
selection and the captured immutable artifact through Core, then obtain Core
approval. The local hash never reconstructs or substitutes for Core approval. No extra ESS jobs or
recurring schedule are added by these helpers.

## Receipt reconciliation

For a bounded multi-profile creation proposal, select two to ten independent
units and use `recommendation_workbook.prepare_many` with their exact requests
and the current Core schema. It preserves template order and each parent's
import key while combining the selected rows in one XLSX. Require distinct keys
and titles; retain every held/excluded source row in the business assessment.
Generated-number columns remain absent. The original single-profile functions
retain their existing behavior.

At the selected Core route's captured-input step,
`recommendation_batch.validate_captured(proposal, scope, record)` requires exactly
those selected parents and their expected children. It rejects orphan rows,
cross-profile links, extra roots and changes to supplied values, then reuses
single-profile validation for each independent unit. No local proposal hash
supplies user approval; Core binds its own retained source and preview.

After Core accepts the approved batch, `recommendation_batch.bind_submission`
binds the actual receipt and pre-create baselines in runtime memory. On a
separately selected status/readback step, `recommendation_batch.recover` requires
the full aggregate Core load/error response, exact profile/line counts, fresh
discovery controls and independent number/ID/root/child verification for every
selected profile. Record per-profile mismatches; do not recreate uncertain or
partially saved roots. Guarded discovery establishes persisted state while
creation correlation remains unverified. Check held/excluded titles separately
to establish that the load did not include them.

`recommendation_proposal.py reconcile --input <private.json> --dry-run` accepts
`proposal` and `receipts` keyed by selected profile key. Each normalized receipt
must bind to the same proposal fingerprint and exact target; includes `attempted`,
optional Core `requestId`, `loadStatus`, exact expanded `actual`, `identityEvidence`
and optional `processing` (`requestId`, `state`). Unknown or omitted receipts do
not imply that no write occurred. Raw Core status must be normalized by the
calling route, never by assuming a successful HTTP response is a successful load.

Creation requires a successful load receipt plus full root/child persistence.
An ID/number mismatch leaves Outcome unknown without accepting the unrelated
root as persistence evidence. A matching identity with different root fields is
Persistence mismatch; only a matching root with child differences is Partially
persisted. Processing is separately reported;
a failed or warning process retains Created persistence and a nonzero overall
result with an errors entry. Pending processing remains pending. Readback without
a confirmed successful receipt is Outcome unknown, even if the record exists.
Exact no-change reuse requires an explicit `reuseConfirmed` decision and matching
readback; it is never an upsert. No outcome authorizes automatic replay.

For recovery across observations, use `recommendation_proposal.py recover
--input <private.json> --dry-run` with `proposal`, `original_receipts` and
refreshed `receipts`. Preserve the original Core evidence unchanged in the private
run. The local checker requires the same original request ID, proposal and target;
any already-resolved dataset/root identity and observed profile number must also
remain the same. Missing or substituted evidence stays Outcome unknown, retaining
other verified siblings. Failed logical roots without authoritative generated IDs
remain unverified; do not replace them with title matches.

This command consumes normalized evidence only. It does not fetch status, recover
an approval, prove that supplied IDs came from Fusion, or authorize another load.
The selected Core read route must resolve the original request/UCM receipt to its
dataset and retrieve complete diagnostics and root/child readback. If the original
request ID is missing, resolve it through Core using the retained UCM receipt
before using this checker; if neither can be recovered, stop without a replay.
Guarded discovery remains restricted to a fully successful load and retains its
unverified creation-correlation limitation.

Individual withdrawals remain separate: planning can collapse identical requests
or report already-withdrawn records without another action. Conflicting requests
for the same identity block all affected rows. The conditional guard retains the
exact New/Read allowlist and version precondition, but execution stays disabled
until manual reason applicability and the protected service contract are qualified.

For RW-AT-04 batch review, run `recommendation_withdrawal_plan.py --input
<private.json> --dry-run` with `assessment` and `evidence`. Review the complete
`results` and its `fingerprint`, then supply those same inputs plus explicit
`selectedKeys`, `reviewedFingerprint` and a positive integer `version` to the
same command. Only canonical candidate request keys may be selected; blocked,
excluded, already-withdrawn and duplicate-alias keys are rejected as a whole.
Unselected candidates and all other dispositions remain in `held`; collapsed
targets preserve their contributing source requests. No eligible row is selected
automatically. Changed evidence, corrections, source rows or environment require
a new review. Changing subset or version produces a new proposal fingerprint.

This is local review only (`executionEnabled=false`, `approvalVerified=false`).
The fingerprint neither authenticates evidence nor grants Core approval. A future
qualified route must capture exact identities/reason/comments, bind its own
approval to that immutable subset, recheck protected eligibility per record and
reconcile each attempted/excluded row. No execution adapter is selected here.

Ask the customer to choose a reason from the current individual recommendation
record catalog, `ORA_WLF_RECOM_REC_RSN`, before collecting optional comments.
Start with no selected reason. Never default to Other, the first option, a past
choice or a project preference. Missing reasons block the affected requests.
Do not reuse the separate profile-status catalog `ORA_WLF_RECOM_REASON_CODE`.

Use `recommendation_withdrawal_reasons.py --input <private.json> --dry-run` for
local choice intake. Its input contains `catalog`, `environment`, `effective_on`
and, after the customer responds, `selection`. The supplied catalog includes
`environment`, `lookupType`, timezone-aware `observedAt`, `sourceReference`,
`hasMore=false`, `count` and all `items`. Each item retains `LookupCode`, `Meaning`,
`EnabledFlag`, active dates and optional `DisplaySequence`. Only enabled,
effective choices are offered. The helper performs no live read and does not
authenticate the evidence. The active route must qualify the current UI binding
and complete lookup response before using it.

Present all returned `choices` without preselection; preserve `catalogFingerprint`
and pass it back as `reviewed_fingerprint` when processing the answer. Resolve an
exact code or unique exact label, and capture the selected code in each applicable
withdrawal row. A batch-wide answer applies only to the exact rows explicitly
included in that answer; it is not a stored default for future or blank rows.
If the conversation UI automatically preselects the first suggested answer, use
a free-text question listing the verified labels instead. Do not reorder Other
to the first position, mark any reason recommended, or treat an unanswered prompt
as a selection. Retain an explicit comments-omission answer for the same request
when the reason is corrected; do not prompt for comments again.
Reassess corrected XLSX/CSV/TSV inputs and regenerate their review fingerprints.
Legacy reason-default arguments are no longer supported. A selected reason still
requires fresh scoped evidence and the exact protected execution approval.

For a workbook row, `review(request, catalog)` binds that row to the choices
already qualified by the caller. Its projected catalog has `environment`,
`sourceReference` and `choices` containing `code`, `meaning` and boolean `enabled`.
Use `select(review, selected_code, reviewed_fingerprint=...)` to capture the
explicit code; changed requests or choices require a new review. The CLI exposes
the same `review` and `select` operations with `--input` and `--dry-run`. This
projection is only a local review interface and cannot replace full catalog
intake, effective-date validation or live evidence qualification.

After reason selection and before the final subset review, use
`recommendation_withdrawal_fields.comments_intake` for each selected request.
Ask “Would you like to add comments? Comments are optional; choose Leave comments
blank to continue without them.” Capture the answer once for the exact request.
Pass `choice='leave_blank'` to retain omission, or pass `choice='provide'` with
the exact supplied text. Do not manufacture filler text or send null/empty text
to clear existing comments. Supplied comments need no repeat prompt. Incorporate
new text into the input and regenerate the evidence and review fingerprints.
Known configured-required comments must not be presented as optional. A reason
choice or comments answer never supplies execution approval.

`recommendation_withdrawal_guard.capture_snapshot` normalizes an already-captured
exact `wlfRecommendations` item response. It matches recommendationId and number,
requires one consistent strong ETag from response headers or `@context.headers`,
and checks same-origin canonical/self links and snapshot freshness. It retains an
ineligible status for reporting; `prepare` separately requires exact New/Read
before producing a design. Collections, conflicting tags/links and numeric
coercion are rejected. Quoted HTTP and unquoted JSON representations of the same
strong ETag agree; a conditional design quotes the If-Match header exactly once.
Other response fields/headers are not copied. Keep snapshots and ETags private.
Prepared designs carry a content fingerprint checked during reconciliation;
changed requests must be prepared again. This is not approval or authentication,
and it does not enable PATCH execution or select a manual withdrawal reason.

For withdrawal fields, resolve either the exact supplied code or a unique exact
meaning against one enabled supplied reason match. Missing, disabled, ambiguous
or unmatched reasons block the row; never choose a default. A match remains an
assertion until the manual recommendation catalog and its current applicability
are independently qualified.

Optional `fieldConstraints` on each request's evidence supplies `environment`,
`sourceReference` and an explicit boolean `commentsRequired`. Optional
`commentsMaxLength` and `reasonCodeMaxLength` are positive character limits from
the qualified field contract; database precision alone does not establish its
character/byte semantics. The planner rejects missing required comments, invalid
constraints and cross-environment evidence. Absent policy is explicitly
`unverified`, not an assertion that comments are optional.

The conditional guard accepts the same object as `field_constraints` on `prepare`
or `review_targets`; target review retains it through refresh and fingerprints
detect changes. All supplied constraints remain `verified=false` and do not
enable execution. Do not infer tenant overrides from nullable REST attributes.
Comments retain exact spaces, line breaks, delimiters and Unicode; supplied blank
or null values are invalid, optional omission stays absent, and values exceeding
an explicit limit are rejected without truncation. Withdrawal uses JSON field
semantics, so loader delimiters are not imposed on its comment text.

For RW-AT-05, `recommendation_withdrawal_guard.review_targets` freezes supplied
intents and snapshots in memory. The caller must choose `same_targets_new_read`
(an unchanged target may remain eligible after a status/version change) or
`unchanged_snapshot` (any status/version change requires review again). There is
no default policy and no approval claim. Identity, origin, canonical path, reason
and optional comments are bound to that review; duplicate identities are rejected.

`recheck_targets` compares fresh supplied snapshots with that review before any
submission. New→Read can remain an offline candidate under the first policy,
using only the refreshed ETag. Engaged, InView, Viewed and all other non-New/Read
states are skipped; missing records are never replaced by another match. Newly
added or substituted identities invalidate the reviewed set: `targetSetChanged`
is true and no candidate design survives from that review. The caller must review
the exact set again; new rows never inherit the original reason/comments.
Keep named preservation controls separate from the selected-target snapshots.
Unsupported or unknown conditional-update support,
stale/invalid versions, inconsistent status/version changes and target drift block
the affected candidate. Ineligible and missing-target diagnostics remain visible;
the caller must not submit held or skipped rows.

All results keep `liveReady=false`, `executionEnabled=false` and
`approvalVerified=false`. A supplied protection flag is not server verification.
The review is not a saved approval envelope; keep real snapshots and designs in
private runtime memory. A supported route must bind actual consent to the exact
target subset, intent and policy. After 412 or an uncertain submission, stop and
reconcile; this pre-submit refresh must never be used as an automatic retry.
