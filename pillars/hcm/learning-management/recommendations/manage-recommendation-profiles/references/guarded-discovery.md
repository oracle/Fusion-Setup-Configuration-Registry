# Generated recommendation profile identity

This pillar-local route follows Self-paced Learning guarded discovery and
Community reconciliation. It is not a loader-returned identity, and no Course
title-uniqueness guarantee is assumed. Identical external concurrent creation
remains a residual attribution risk. Product-wide live acceptance is separate.

## Selected reads and preparation

Use `recommendation_discovery.CoreReads`, which delegates GET only to the existing
Core `fusion_rest_client.py`. No private HTTP, write endpoint, Core modification
or VM change is introduced. Confirm current configured target, authenticated
principal, administrator/read privileges, active Run Book and task context first.
The adapter resolves the authenticated principal through Core standard REST GET
`/hcmRestApi/resources/11.13.18.05/selfDetails`, requesting only `Username`,
`onlyData=true`, `limit=2`, `offset=0` and REST-Framework-Version 9. Require exactly
one nonblank username, count one, offset zero and `hasMore=false`. This uses the
same current-user identity contract as shared Learning access checking; it does
not select its ACS privilege query or prove write access. Do not decode a token,
use the removed UCM-author helper, or accept a supplied username as identity proof.
The host binds that observed identity and the independently checked environment,
host, Run Book and task in `scope`; supplied evidence alone does not grant access.

The adapter checks the configured target and OAuth context before and after each
Core call, and re-reads current identity before and after every profile GET. A
changed principal/context or failed, incomplete or ambiguous identity read stops
discovery and invalidates affected evidence/preview. Reconstruct the adapter for
fresh preparation after remediation; no reader or security fallback is selected.
These checks detect observed drift, not cross-process locking of authentication.
Both identity reads and the profile request share the caller's read deadline;
paginated discovery retains its overall 60-second limit, including the final page.
Timeout diagnostics omit private query values and do not retry the request.

The current cumulative [Oracle Self Details REST contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-selfdetails-get.html)
documents `Username` as the session's user identifier. The
[HCM readiness page](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html)
identifies 26D as the latest published HCM update at verification. Target support
still requires the declared read; documentation is not current tenant evidence.

`qualify(request, scope, reads, controls)` reads
`/hcmRestApi/resources/11.13.18.05/wlfRecommendationProfiles/describe` and requires
GET plus queryable string title, type, ID and number.
Use the same collection with exact AND predicates on recommendationProfileTitle,
recommendationProfileType. The administrator context is bound to the authenticated
principal and approved ORA_ADMIN create intent. Do not filter on
dataSecurityPrivilege: its persisted readback is null, and the live positive
control returned zero rows with that predicate. Title plus type returned the
known profile correctly. Search uses limit=100,
advancing offset, at most 20 pages and a 60-second page-sequence budget with
bounded Core requests. Two distinct known numbers must resolve by exact number
and independently by ID, and their title queries must return those identities.
A random nonexistent-title control must return zero rows. Reject unsupported
quotes, backslashes and control characters; do not rewrite business titles.

`baseline` requires those controls within 15 minutes, unchanged metadata, and
zero exact matches. Keep the original baseline private. Immediately before an
approved submit, refresh expired controls and repeat the baseline collision
check, revalidate current loader registration and compare Core-captured rows
with the original request using `captured_matches`. Any drift cancels the session
and requires fresh preparation/preview; do not mutate a pending preview.

Only one create for this request may be pending. The host retains the current
session/attempt in memory; do not start a parallel or replacement create for the
same title. Interruption or lost evidence requires reconciliation with retained
receipts, never an inferred zero-attempt state or automatic replay. Do not claim
cross-process title locking or protection against external concurrent creates.

## Core handoff and recovery

Prepare rows with `recommendation_contract.prepare`, then generate reference
workbooks using unchanged Core services. For the submission source use
`recommendation_workbook.prepare` with the current Core-loaded ADF_REST schema:
it selects only supplied fields in template order for populated sections,
preserves unused sections header-only, and delegates XLSX writing to Core's
`write_sample_workbook`. No custom DAT/ZIP serializer is added. The number column
must be absent, not blank; captured validation enforces this. Preserve generated
references and the original sample; write a separate submission workbook.
The import key links sections only. Evaluate the task graph and present
Core's immutable preview for its required separate approval. The host may call
`bind_submission` only after Core accepts that exact approved session, retaining
its actual captured record, original request and RequestId/ContentId/dataSetName.
The helper stores a captured-record fingerprint, not a fabricated ZIP hash.
Never persist captured records, preview IDs, or approvals in tracked files.

Pass complete fresh output from Core `get_data_load_info` to `recover`. It checks
request/content/dataset/Run Book/task correlation, queried dataset IDs, terminal
import/load/transfer success, one expected root, exact line counts, and empty
error diagnostics. Missing diagnostics or held/unprocessed rows block recovery.
Counts alone never identify the profile. For delayed recovery refresh controls
against the original metadata fingerprint; do not overwrite the historical
zero-match baseline with a post-create observation.

Exactly one post-load candidate is required. Resolve it independently by number
and ID, compare both, then verify every supplied root field and complete child
collections. An incomplete child collection remains unresolved. The earlier
number-recovery qualification used future-start, one-time processing and an empty
audience; that historical test did not establish learner delivery. New preparation
requires a resolved, type-appropriate audience. The old empty person-list
placeholder is rejected; it must not be reused to bypass audience validation.

Report load_outcome, persistence status, generated ID/number and mismatches,
with recovery_method=guarded_discovery, loader_returned_identity=false,
creation_correlation=unverified and automaticRetry=false. Missing/multiple or
conflicting candidates cannot become verified; resume bounded reads for the
existing receipt. Do not recreate or silently choose the newest row.

## Host API and command line

Private input envelopes contain request, scope and command-specific evidence:
controls for `qualify`; qualification for `baseline`; submission, load and fresh
qualification for `recover`. Each CLI command delegates only declared GETs.
`--dry-run` validates local request/query shape and performs no reads.

```sh
python3 scripts/recommendation_discovery.py qualify --input private-input.json
python3 scripts/recommendation_discovery.py baseline --input private-input.json
python3 scripts/recommendation_discovery.py recover --input private-input.json
```

The host alone owns approval and submission. All raw evidence remains in private
runtime storage; only sanitized acceptance facts belong in pillar references.
Normal project persistence remains subject to the user's current scope.
