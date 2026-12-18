# Event title discovery for assignment creation

This is an assignment-owned read-only extension to `resolve_assignment_learning_item`
at `LAP.RESOLVE_REFERENCES`. It permits an exact Event title as input while
retaining the Events owner's exact technical identity reads. It does not change
the catalog Event skill's broader title-search policy or enable catalog writes.
Use it only after the selected Profiles plan, create scope, current configured
target/principal and read-access prerequisites pass. No new login, browser,
indexSearch POST or alternate service is selected.

## Connected reader

Use [event_title_lookup.py](../scripts/event_title_lookup.py)
`resolve_event_title(title, describe, context=..., core_get=...)`. Pass the current
Events Describe obtained through Core, and the actual host-established `origin`,
`environment` and `principal` context. The callback signature is
`core_get(endpoint, query, timeout=<seconds>)`: it uses the existing Core REST
client, Framework 9, managed authentication and the same configured target and
principal. It returns decoded JSON and must enforce the supplied timeout.
The helper neither attests credentials nor implements transport or authorization.

1. Require current Describe to advertise collection GET and queryable
   `learningItemTitle`. The collection is
   `/hcmRestApi/resources/{version}/learningEvents`; default supported version is
   `11.13.18.05`, with another version only when selected by the current workflow.
2. Send `q=learningItemTitle='<exact title>'` as a Core query parameter. Preserve
   case, whitespace and Unicode. Apostrophes are doubled inside the ADF literal;
   Core URL-encodes parameters. Backslashes, control characters, blank titles and
   titles longer than 250 characters stop locally; request the Event number for
   a title the parser cannot safely represent. Do not perform fuzzy/LIKE matching.
3. Read all pages, at most 20 pages of 100 results. Check count, offset, limit,
   `hasMore`, exact returned titles and unique Event IDs/numbers. A finder may
   report a server page capacity larger than the requested 100; accept that
   positive integer only when the actual count matches the rows and does not
   exceed either 100 or the reported capacity. Keep the page/time budgets and
   completeness checks unchanged. One logical
   lookup, including technical finder/item reads, has a 60-second budget, with
   each Core request bounded by 15 seconds or the remaining time. Incomplete,
   repeated or malformed pages cannot release a partial candidate list.
4. For one candidate, use the Events owner's `PrimaryKey;learningItemId=<id>`
   finder and follow the returned same-origin Event item self link from `links`
   or Framework 9 `@context.links`; require one unambiguous self link and retain
   the same origin/path checks. Compare the
   title, ID and number across discovery, finder and item responses. Never
   manufacture an opaque item key. The item read supplies current state for
   the existing eligibility checks.

## User-facing results

- `resolved_identity`: use the returned `item` as the independent Event owner
  observation for the existing profile preparation. Keep `family='event'` and
  rerun current publication/effective/lifecycle/schedule/access and assignment
  checks; identity resolution alone is not assignment eligibility or approval.
- `needs_selection`: present all candidates, using number, status, Event start/end
  and time zone to distinguish repeated titles. Ask which Event the user means.
  Reinvoke with `selected_number` under the same active scope; it repeats title
  discovery and rejects a selection absent from fresh results. Never select the
  first result, prefer an Active result silently, or discard other matches.
- `not_found`: report no exact-title match returned in this secured search and
  ask for a corrected title or Event number. Do not claim global nonexistence,
  create a replacement Event, change principals or broaden catalog access.
- A failed/denied read, unsupported Describe, inconsistent response, changed
  identity or exhausted budget remains a failed check, not `not_found`.
  `EventLookupError` exposes sanitized code/failure_class/message; Core failures
  retain their normal auth/authz, transport or Fusion API diagnostic workflow.
  No automatic retries or mutations are implemented by this helper.

Keep raw titles, candidates, identities and item payloads in active memory only.
Persist only the existing sanitized diagnostic summary and target/run binding.
Selection is an intake answer, not a load approval. Core capture, ready task
rules, immutable preview and contextual load approval remain unchanged.

## Evidence and limits

Current public Oracle documentation checked on 5 November 2026, alongside
[26D Learning readiness](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-f52320.htm):
[Events collection GET](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningevents-get.html)
lists title as queryable, number/PrimaryKey finders and pagination.
[ADF REST query syntax](https://docs.oracle.com/en/middleware/developer-tools/adf/12.2.1.4/develop/consuming-adf-restful-web-services.html)
documents doubled apostrophes for Framework 2+ string literals; this framework
syntax reference is not a Fusion release or a target acceptance receipt.
Local tests exercise the callback, selection, paging, quoting, technical rereads,
failure boundaries and the handoff to Event profile preparation. Live target
title-query acceptance remains untested; current Describe and secured reads must
pass on each use. No claim of partial-title search or index-search support is made.
