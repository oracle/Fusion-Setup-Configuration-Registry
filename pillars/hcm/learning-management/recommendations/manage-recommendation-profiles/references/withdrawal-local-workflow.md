# Local withdrawal workflow

The Recommendations-local coordinator combines exact supplied target review,
record reason selection, comments policy, duplicate consolidation and an explicit
subset into one immutable local proposal. It does not register a live action.
Core and Learning Records remain unchanged. Current release boundaries in the
task manifest and operation contract remain authoritative.

## Input and review

Use `scripts/recommendation_withdrawal_workflow.py` and
`schemas/withdrawal-workflow-input.schema.json`. Supply environment origin,
effective date, complete record reason catalog, comments constraints, explicit
protected/no-repeat number lists, refresh policy and exact request rows. Each
row includes request key, intent, snapshot, profile/person/resource context and
an explicit provide/leave-blank comments choice. Do not fabricate missing
profile linkage or call a supplied catalog live-verified. Real snapshots and
versions stay in private memory under the existing task contract.

`prepare(data, now=...)` validates and retains every source row. Identical
duplicates collapse with aliases; conflicting target IDs, numbers, canonical
paths, observations or field values block the affected identity. Protected and
no-repeat targets cannot be selected. Unknown and ineligible statuses are never
promoted from display labels. `select(review, keys)` freezes an explicit unique
candidate subset. Digests detect drift, not forgery or approval.

The CLI is local-only and requires `--input`, `--now` and `--dry-run`. Its output
contains row keys/dispositions and blockers, excluding raw snapshots, comments,
ETags and decision tokens. A zero exit means local input review succeeded, not
that a customer operation can run. A blocked input returns nonzero.

## Explicit profile reuse

`scripts/recommendation_profile_reuse.py` provides a separate local decision
flow. `review` uses the existing profile verifier to show each supplied existing
profile's exact identity, intended-setting comparison and complete children.
A generated number is bound only for comparison to that existing observation;
no loader receipt is fabricated and no create payload is changed. Multiple
candidates remain visible for a choice. Differences cannot be approved as reuse.

`Decisions.choose` requires an explicit `reuse_without_changes` choice for one
matching identity. `confirm` requires a fresh independent observation after the
choice and rejects any changed profile snapshot. It returns a local decision,
not a live Already exists/no change assertion or authenticated consent. Reuse
performs no write, loader submission or processing operation. A future declared
host must establish identity/read provenance and actual user decision authority
before using this result in the customer workflow.

## Execution boundary

Live recommendation withdrawal is unsupported and deferred. The direct REST
execution route and its host/session bindings have been removed. No developer
switch or registered provider can enable this offline simulation. Its
`capabilities()` result remains `executionEnabled=false` and `liveReady=false`.

Keep exact-number supplied-data review and historical outcome assessment local.
Do not authenticate, collect live execution approval, invoke a generic REST
writer, use browser submission or substitute a recommendation-profile load.
A future Data Loader withdrawal implementation needs its own qualified object,
operation contract, approval integration and independent acceptance evidence.
It is not part of this release. Planning/simulation completion never establishes
live withdrawal support.
