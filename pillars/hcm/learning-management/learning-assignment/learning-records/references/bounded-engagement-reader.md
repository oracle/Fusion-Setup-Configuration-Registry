# Bounded engagement reader

Owner: Learning Records. This is a read-only prerequisite delegation for
Recommendations through `core.fusion-api.rest-api-client`. It observes existing
records and does not release the native HDL `LR-BASELINE` contract. Do not use
the load workflow to perform this separate Recommendations prerequisite.

## Route and target checks

Begin with the implementation router and the active project. Record the exact
environment, origin, expected principal, active Run Book, requested facts and
learner/item reservation in a unique project run. Reconcile existing reservations
before any later mutation. Reuse existing fixtures; this operation creates none.
Verify configured origin/environment without editing properties, the active
project binding, and the expected principal through Core `selfDetails`. When
live Run Book verification is selected, use Core Run Book `get-journey`.
The Core role-access-check manifest supplies no executable grant-mode resolver;
do not treat its availability, a role name, Describe, or HTTP 200 as full access.

Read Core REST and authentication instructions before calls. Use framework version
9, normal caller security, same-origin returned links, and the approved external
token cache. Bound qualification to a known positive pair and one comparison
pair, 25 rows per page and at most four pages per pair/provider. A different
scope requires a new recorded route, not silent expansion. Do not alter browser
sessions or start a competing OAuth listener if another login is in progress.

## Current administrator reader

1. GET `/hcmRestApi/resources/11.13.18.05/learningAssignments/describe`.
   Require advertised GET, queryable `learnerId` and `learningItemId`, and the
   selected projection. Do not infer support from historical metadata.
2. GET the collection with `q=learnerId='<id>' and learningItemId='<id>'`,
   `limit=25`, `offset=0`, and `totalResults=true`. Validate decimal IDs before
   constructing the filter. Semicolon-conjoined predicates are not the qualified
   framework-9 query syntax. Use `fields` to minimize the projection.
3. Retain `assignmentId`, `assignmentNumber`, learner/item IDs and numbers,
   `assignmentStatus`, `assignmentSubStatus`, `completionDate`,
   `assignmentProfileNumber`, `assignmentType`, `assignmentSubType`,
   `isRenewalsEnabled` and selected assignment/validity dates when advertised.
4. Independently resolve the positive returned record with an advertised exact
   ID finder or same-origin canonical link and cross-check the pair. A record's
   canonical key can be its number; do not construct it from its numeric ID.
   If `findByAssignmentRecordId` advertises `SysEffectiveDate`, an explicitly
   selected date may be supplied with the exact `assignmentId`. Do not assert an
   effective interval from a record returned for one date.

Source qualification: `LearningAssignmentRecordsVO` reads
`WLF_ASSIGNMENT_RECORDS_F` with effective inner joins to the learning item,
translation and assignment profile. `LearningAssignmentRecordsSecurityUtil`
selects FULL_ACCESS for `RestROAccessLearningAssignments` or
`RestAccessLearningAssignments`; administrator view plus catalog permissions
selects filtered modes. `LearningAssignmentRecordsVOImpl` returns `(1=2)` for
NO_ACCESS, adds catalog-profile filtering for ADMIN_CAP_CATALOG and learner-data
security for both administrator modes. Source is not proof of deployed parity
or the caller's current grant mode. A successful known-positive read qualifies
that observation, not other learners or all historical/deleted records.

## Indexed comparison

When selected, POST `/hcmRestApi/indexSearch/learningRecordSearches` through Core
as a **read-only search**, with `securityFilters.type=SPECIALIST`, exact
`assignedToId` and `learningItemId` filters, and the same bounds. Use default
response fields: reduced `displayFields` can produce inconsistent count/items.
Never pass or emulate the internal `bypassSecurity=true` overload used by the
Recommendations consumer. The public service invokes the security-enforced
overload. The handler searches an index and catches internal exceptions;
index freshness and error visibility limit negative conclusions.

For each provider, require a list of items, integer count/limit/offset, boolean
hasMore, matching count/items, requested offset, stable totalResults and no
duplicate record IDs or repeated pages. Verify every row matches both exact IDs.
Reject absent/null pagination, empty pages with hasMore, changing totals,
unexpected identities/statuses and page-cap exhaustion. Preserve partial valid
observations without labelling the scope complete. Validate completion timestamp
equivalence as an instant, not string equality. A missing completion time cannot
support a completed-record baseline.

The source consumer excludes `ORA_ASSN_REC_WITHDRAWN`,
`ORA_ASSN_REC_REQ_REJECTED` and `ORA_ASSN_REC_DELETED` from engagement. A current
identity-confirmed Active/Completed record provides positive evidence. Do not
map an unknown code or a missing status to either engaged or unengaged. Empty or
excluded-only visible results never establish no engagement. Matching indexed
and administrator positives strengthen the exact observation; matching zeros
do not remove shared visibility limitations. Recommendation delivery/access
exclusion, attribution and profile-option behavior remain with Recommendations.

## Handoff, limits and recovery

Use [coverage qualification](coverage-qualification.md) to evaluate negative
engagement, native baseline and manual/report evidence independently. It defines
the minimum security/report handoff without selecting new execution or granting
readiness from an empty result.

Return environment/principal, observation times, selected date, exact private
pair/record references, status/completion/renewal observations, pagination,
source provenance and supported/unsupported assertions. A later current-state
test must refresh its baseline; this read is not retrospective before/after
preservation proof. Retain accepted withdrawal-preservation deferrals.

Persist sanitized diagnostics and token usage in the existing project. When the
user authorizes private fixture evidence, keep only needed identity/projection
observations in the ignored project run; keep execution evidence out of tracked
source. Never persist credentials, tokens, replayable approval or load payloads.
Classify input, catalog, auth/authz, transport, Fusion API, timeout and persistence
failures; stop the failed dependent step. Core owns its one cached-token refresh.
Do not submit an index job, invent a report endpoint or modify security to resolve
an empty response.

For a native load, qualify the facts the selected operation needs. Use the
[batch administrator result](coverage-qualification.md#bulk-administrator-results)
for applicable identities, invariants, renewal state, intervals or child scope.
Logical deletion requires a source that can still show the Deleted state. Current REST renewal flags and status fields alone are insufficient.

Oracle's current [HCM Data Loading Business Objects guidance](https://docs.oracle.com/en/cloud/saas/human-resources/fahbo/guidelines-for-loading-assignments-and-recommendations-to-oracle-learning.html)
identifies Learning Item Report (item numbers) and Assignment Report (assignment
numbers) as native-format sources. The [local report reader](../scripts/record_evidence.py) can compare a qualified operator export. Require the installed report/catalog path, parameters,
permissions, exact native mapping, effective/deleted coverage and a declared Core
execution route before any report call. Exports belong under the project exports
directory. The bounded engagement reader makes no report calls.

Documentation freshness: checked the [current cumulative books portal](https://docs.oracle.com/en/cloud/saas/talent-management/books.html)
on 2026-11-06. It links the current HCM Data Loading Business Objects guide
G34705-16 and REST guide G29489-06, last updated October 2026. Explicit 26C/26D
topic URLs were unavailable; no older quarterly release is substituted. Public
documentation for `learningAssignments` was not located in that lookup; qualify
this tenant-specific reader with source and current Describe, without claiming
a published public API support contract.
