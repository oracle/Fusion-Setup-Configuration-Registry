# Exact withdrawal target resolution — RW-AT-01

Target resolution is separate from eligibility, reasons, approval and mutation.
Resolving a record never means it may be withdrawn. Profile creation is released
separately; this reference does not enable live individual withdrawal.
Live withdrawal is unsupported: the direct REST route has been removed and
Data Loader integration is deferred. The bounded GET reader below is retained
only for separately authorized read-only validation, with no execution handoff.

## Inputs and targeted clarification

Use `scripts/recommendation_withdrawal_targets.py` with a typed selector:

```json
{"recommendationNumber": "SYNTHETIC700", "recommendedToId": "800"}
```

Require a recommendation number or recommendation ID. Without either, return
one targeted question and make zero external calls. Learner, profile, course
title, status and a previous conversational mention alone never select records.
Ask the user to supply or confirm the exact number/ID. A caller must not label
arbitrary workbook reference text as a confirmed number without clarification.

Optional exact cross-checks are `recommendedToId`, `recommenderType`,
`recommenderId`, `recommendationCategory`, `recommendedDate` and
`objectDescription`. They must all agree with the record. They never broaden or
replace the selector. Names, profile IDs and guessed resource relationships are
not alternative lookup keys. Numbers containing unqualified finder syntax
require the exact recommendation ID instead; never escape by guessing.

`resolve_many` accepts an explicit list of 1–10 `{requestKey, selector}` objects.
Keep every source row, including missing, ambiguous and conflicting requests.
Disclose identical number/ID references to one target as duplicates; retain the
first target with links to each source. Conflicting observations block all rows
for that target. Do not turn partial resolution into an approved subset or drop
invalid rows silently. Larger inputs require explicitly reviewed bounded groups.

Local CLI intake:

```sh
python3 scripts/recommendation_withdrawal_targets.py --input private-selector.json --dry-run
```

## Read-only provider contract

Only an active, explicitly authorized task-validation workflow may supply
the `CoreReads` adapter to `resolve` / `resolve_many`. A command-line flag is
not authorization. The packaged task's customer execution boundary still applies.

Preflight the existing active project, Run Book, configured environment/origin,
typed selector, user authorization and diagnostic destination. Reuse Core REST
and Core OAuth without copying credentials, tokens, HTTP transport or login code.
The selected GET sequence is:

1. `selfDetails` projects only `Username`; bind the authenticated principal.
2. `wlfRecommendations/describe` must advertise collection/item GET, needed
   attributes and the exact number or PrimaryKey finder.
3. Query that exact finder with offset 0 and limit 2. Require a complete, valid
   page containing exactly one record. Never scan or broaden the collection.
4. Check every supplied selector/cross-check. Validate the canonical/self links
   against the approved HTTPS origin and exact resource path. Independently GET
   that singular item and compare identity, recipient, cross-check fields,
   status, canonical URL and opaque ETag.
5. Recheck `selfDetails`. Bind the snapshot to the original input, principal,
   environment, metadata and observation time. The whole resolution and later
   handoff must each satisfy the 60-second freshness bound.

The adapter invokes the unchanged Core CLI with GET only and keeps raw responses
in memory. Core owns authentication and its one read retry for cached-token
401/403. A denied/failed request is never an empty page. Zero visible matches mean
absent **or inaccessible in this principal's scope**, not proven global absence.
Multiple matches, incomplete pages, conflicting identities, changed principals,
changed versions, stale snapshots and unsafe links block resolution. There is no
automatic write retry, browser fallback, broad query or alternate identity guess.

Fusion's JSON `@context.headers.ETag` may be unquoted. Normalize the opaque value
of quoted/unquoted strong tags consistently; reject missing, conflicting, weak,
wildcard and injected values. This is observed version evidence, not proof that
conditional PATCH or the server's withdrawal contract has been qualified.

## Outputs and handoff

The private immutable candidate snapshot contains the exact record, canonical
link, version, input/metadata fingerprints and observation scope/time. Its digest
detects accidental drift; it does not authenticate fabricated evidence. Keep
raw snapshots, ETags and principal details in process memory. Persist only the
sanitized `summary()` plus actual test results and their verification level.

Always return `action: null`, `executionEnabled: false` and
`withdrawalEligibilityVerified: false`. Pass the resolved record to the existing
eligibility/reason/planning contracts only through their own prerequisites.
RW-AT-02 owns the New/Read decision; RW-AT-03 owns reasons; RW-AT-04–06 own review,
protected execution and outcomes. None of those checks is satisfied by RW-AT-01.

Refresh the exact snapshot before any future approved operation. A target resolved
today is not authority to reuse its status or version later. Follow the
[validation evidence guidance](../../../../../../knowledge/validation-rules/fscr-validation-faq.md#7-where-evidence-comes-from-and-how-values-are-checked)
and keep synthetic negative cases separate from live observations.
