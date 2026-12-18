# Existing SPL/Event selection for Courses

Read when a Course create/update proposal includes existing Self-Paced Learning
(SPL) or Event activities. This is selection eligibility, not an association executor,
content-readiness check, publish operation or write authorization. Legacy offerings, replacement, move, removal and reorder remain unsupported here.

## Input and applicability

Use the existing catalog preflight request and CLI. Keep every proposed activity
under `inputs.activities`, including unsupported rows; do not drop blocked work.
Each supported row has exactly these fields; kind is self_paced or event:

```json
{
  "activityNumber": "SPL-SYNTHETIC-1",
  "kind": "self_paced",
  "intent": "add"
}
```

`intent` is `add` or `retain`. The exact Course number is `object_key` and/or
`inputs.learningItemNumber`; supplied values must agree. A numberless new Course
uses its nonblank selected `row_id` and request fingerprint. Updates require an
exact Course number. Numbers are preserved; blank, padded, control-character or
finder-delimiter-bearing numbers are rejected rather than interpolated unsafely.

Activity intent triggers `child_eligibility` even if `scope.new_children` is
missing or false. Legacy `children`, `child`, `offerings` and
`offering_and_relationship_plan` inputs trigger a blocked normalization result.
No activity intent means parent-only requests retain their existing behavior.

For an existing Course, resolve its exact number, follow its returned item link,
and read the complete returned `activities` collection. A `retain` row is exempt
from new-addition selection only when that membership is established. An explicit
`add` of an already-present activity is blocked with a request to use retain
intent; do not create a duplicate or silently change the proposal. Existing
inactive activities may be retained; lifecycle readiness remains separate.

## Declared read route

`scripts/course_child_eligibility.py` is the Course-owned resolver, integrated
through the existing foundation collector and preflight evaluator. Before reads,
require fresh verified identity, Course operation access and independently
assessed selected-owner read access using the existing access contracts. Course access
alone is insufficient. Reuse identity/role observations for the derived SPL/Event read
request without renewing their time window or inventing grants.

Resolve each candidate using the owning Self-Paced identity contract:
`GET /hcmRestApi/resources/11.13.18.05/learningSelfPacedItems` with
`findByLearningItemNumber;learningItemNumber={number}`. Require a unique exact
number, follow its returned item link and confirm the same ID/number. The owner
resource establishes SPL identity; require its type and observed Draft/Active
status for an addition. Both states are permitted for association to Draft or
Active Courses; see [activity status](activity-association-status.md). Index type representations are not substituted for the
owner's type. Do not fabricate a new mapping between index and REST type codes.

For an Event, resolve through learningEvents using the same exact-number finder
and returned item-link checks, require owner learningItemType ORA_IN_PERSON or
ORA_WEBINAR, and assess manage-events read access independently. Preserve this
subtype in identity evidence; ORA_EVENT is the Course activity/index category, not
the Event owner subtype. Self-paced owner validation rejects both Event subtypes. The supplied successful UI association HAR corroborates
the same Course selector for Events; the adapter keeps exact identity matching
and does not rely on optional UI type filters.

For each addition use only this fixed, read-only JSON search:

```text
POST /hcmRestApi/indexSearch/learningItemSearches
```

```json
{
  "finder": {"name": "findItemsToAddToCourse"},
  "securityFilters": {"type": "SPECIALIST"},
  "query": "SPL-SYNTHETIC-1",
  "searchFields": ["learningItemNumber"],
  "displayFields": ["learningItemId", "learningItemNumber"],
  "limit": 25,
  "offset": 0
}
```

This POST is a search, not a business-object create. It is not a standard
`/resources/...?...finder=` GET. The adapter fixes the endpoint, method, finder,
security context and field selection. It delegates HTTP and origin enforcement
to unchanged core REST/authentication helpers. SharedReads remains GET-only;
Course FoundationReads additionally permits the declared SPL and Event owner GET roots.
No API grants, proxy settings or role assignments are changed.

Use the selected reader's environment/Run Book binding, lock and total budget
(100 read requests), with 25-second search requests and at most 20 search pages
per candidate. The selector uses the existing cached session in memory and does
not log in, refresh, persist tokens or retry POST. A 401/403 latches the shared
session failure; resume through the authentication owner. The collector's
existing process-local proxy policy covers the search as well as its GET reads.

Require `items`, integer `offset`, `limit`, `count`, `totalResults`, and boolean
`hasMore`. Offsets advance by 25. Counts must agree with rows and totals; totals
must remain stable, intermediate pages must be full, identities must not repeat,
and all pages must finish within the budgets. Do not pass on an early match while
later pages remain unread. Only a unique exact ID **and** number match passes;
keyword/fuzzy matches do not establish identity. The minimal retained search
rows contain IDs/numbers only, not catalog titles/descriptions.

## Evidence and outcomes

`foundations.child_eligibility` uses the existing binding, `checked_at`,
`expires_at` and 15-minute maximum lifetime, provider
`learning-catalog.manage-courses`, and source
`course_child_eligibility.collect_observation`. It retains target Course,
membership observations, each original activity intent, exact owner identity,
fixed search request, complete sanitized page evidence and collection failures.
Partial pages remain recorded with `complete: false` when a later page fails.
The evaluator recomputes decisions from these observations; a supplied satisfied
flag is not evidence. The envelope is an audit binding, not a signed capability.

| Observation | Preflight outcome |
|---|---|
| Unique exact resolved SPL/Event appears in complete selector results | `satisfied` for selection only |
| Exact candidate is absent | `missing`: selection eligibility not established; exclusion reason unknown |
| Failed access/read, stale evidence, mismatched identity or incomplete/malformed pages | `unverified`, blocking |
| Verified retained Course activity | `not_applicable` for new-addition selection |
| Unsupported child operation/type or unnormalized relationship intent | `unsupported` |

Keep every candidate result, including mixed success/failure. Changing the
Course, candidate list, operator, environment, operation, scope or artifact
invalidates evidence under the existing request fingerprint. Do not clear another
gate, reinterpret an absent result as a specific relationship, or infer
exclusivity from a null parent, empty where-used collection or zero metrics.

The separate association_execution requirement assesses current LOCAL/PARENT
mapping and verified Draft membership for existing-Course additions. Selection
alone cannot clear it. See [association and activation](association-and-activation.md)
for preparation and exact child-byte validation. Parent-only requests still reject
populated child sections with UNSUPPORTED_CHILD_ROWS. Unsupported operations keep
LC-ASSOCIATION. No extra Data Loader approval or post-approval refresh is introduced.

## Source and acceptance limits

Reviewed Oracle series: `FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64`, indexed
2026-10-05 20:02:32 UTC. Its correspondence to an acceptance pod is unverified.

- AdminLearningItemSearchQueryUtil.java, lines 420–438
  excludes existing `elearning.parentLearningItemId`, positive configured
  enrollment/usage statistics, and `eventRelatedContent` membership; it adds a
  Draft/Active status filter. These are the finder-owned eligibility rules.
- LearnIndexSearchService.java, lines 267–303
  establishes JSON POST, administrator access validation and handler routing.
- LearningItemSearchesHandler.java, lines 330–345, 589–651 and 795–816
  selects the administrator query for SPECIALIST, applies data security and
  supplies paging metadata. Missing context defaults to learner search.
- LearningItemSearchesInput.java
  and LearningItemSearchQueryUtil.java
  establish request fields and search/finder assembly.

Offline tests prove adapter/evaluator behavior using synthetic fixtures. They do
not prove pod permissions, index freshness or association rejection. Subsequent
read-only acceptance must use known existing standalone, Course-associated and
Learning-Path-associated SPL fixtures and verify their actual selector outcomes.
Record those results through the existing acceptance project workflow.

Index lag and changes after observation can invalidate apparent eligibility.
Fusion must enforce exclusivity when processing association; selector success
does not guarantee atomic protection. Association writes and backend negative
acceptance tests remain later milestones with the existing exact-load approval.

## Event representation evidence

The 2026-10-08 target HAR returns ORA_IN_PERSON/ORA_WEBINAR from learningEvents;
the index returns learningItemType ORA_ELEARNING, learningItemTypev2 ORA_EVENT
and learningItemSubType with the owner subtype. The Course child response uses
ORA_EVENT. The Event POST rejection of ORA_SS_VIDEO and successful retry with
ORA_WEBINAR corroborate the owner boundary. These observations do not broaden
permissions, make historical selection current, or certify loader serialization.

Oracle's [Learning Events Management API example](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26b/lear-26b/26B-learning-wn-f46412.htm)
uses ORA_IN_PERSON. The [Event REST schema](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningevents-post.html)
listing ORA_EVENT as a default is not an exhaustive valid-subtype contract.

For Active Courses with existing learners, the resolver also collects the added
SPL metrics, whereUsed and changeRequests via returned child links. The bounded
[addition impact contract](spl-addition-impact.md) evaluates these fresh reads;
parent-course learner counts alone do not require a manual impact finding.
