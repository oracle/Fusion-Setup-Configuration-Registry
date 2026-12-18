# Search verification and conditional Course indexing

Use after successful Course creation, including Draft/Open, Draft/Private and
supported combined creates. Administrator catalog search is separate from learner
publication, audience access and the REST Course readback. Do not activate a
Draft Course or widen Private visibility to satisfy a search check.

## Evidence and execution boundary

Oracle's current [background-process guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
says REST-created learning may require Process Learning Catalog Items depending
on background configuration. It also describes pending-content ingestion through
Bulk ingest to OSCS. This does **not** establish a mandatory media-processing job
after each Course parent create. Courses do not inherit SPL file-media jobs.

[Oracle initial ingestion guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html)
defines initial ingestion as setup, not a recurring per-create schedule.
[Grow's Learning index guidance](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/run-scheduled-processes-for-grow.html)
names `fa-hcm-learningitem` for initial setup or when required. This workflow
conditionally reuses the exact one-time Learning index payload already used by
SPL and Events; it does not schedule recurring reingestion or infer that every
new Course needs a full rebuild. Verify the job's availability and privileges on
the selected target before submission. Missing target qualification blocks the
follow-up, while preserving verified Course creation.

The fixed specialist search transport is the Catalog-owned
`self_paced_search.search_page`: POST `/hcmRestApi/indexSearch/learningItemSearches`,
finder `manageLearningCatalog`, `SPECIALIST` security, title/number search fields.
`course_search.collect` reuses only that transport, with Course read authorization
and independent Course number/ID reconciliation. It never uses SPL type filters,
the Course activity selector, or search results to discover a mutation identity.
The shared endpoint has reviewed SPL/HAR provenance; Course-specific behavior is
covered offline and still needs target acceptance for Draft/Active and restricted
access cases. Unsupported target responses leave search unverified, not absent.

## Combined approval before creation

The live Course runner displays `conditional_ess_followups.markdown` immediately
before Core's unchanged approval Markdown. `course_post_import.prepare` plans one
global `fa-hcm-learningitem` ingest for the complete creation load, including a
batch. The trigger explicitly requires successful load, independent Course
verification, a complete still-pending specialist search, target ESS qualification
and duplicate checks. Already-searchable Courses require no new ingest.

The same explicit response approves the load and these conditional jobs.
`include_followups=false` means load only. Session classes reject approval before
the job preview was displayed. Persist only the receipt-bound ESS authorization
and its capture fingerprint; Core preview IDs/approval and execution data remain
in memory. Maintenance, activation and Copy do not acquire new indexing behavior
from this creation-only contract.

## Automatic continuation by the Course host

1. Complete the existing load monitor and `course_readback.collect/assess` for
   every requested Course. Preserve each original baseline. A partial/failed load
   or unresolved member cannot trigger an aggregate ingest. Honor submit-only
   and stop before starting any new checks or jobs.
2. Refresh read authorization with `catalog_identity.collect`. Pass that
   envelope, the original request, accepted submission, independently computed
   verification report and `FoundationReads` to `course_search.collect`.
   This checks at most 20 pages of 25 rows within 60 seconds; it compares the
   exact authoritative Course number, ID and title. Store the sanitized result
   alongside the creation verification in the selected project.
3. Report `searchable` when the identity is found. If all Courses are searchable,
   call `course_post_import.handoff` to validate retained consent and return
   `already_searchable`; submit no job. `search_pending` requires a complete
   query. Failed, denied, malformed or incomplete search stays `unverified` and
   blocks a job; it never proves global absence. Resolve permissions, filters,
   lifecycle or configuration issues rather than treating them as index lag.
4. For a qualified still-pending search, use Common
   `learning_ess_execution.CoreEss(project, context, properties,
   principal_reader=...)`, with the exact approved plan context. Supply a trusted
   principal reader using `catalog_identity.collect(request)` with the same
   selected properties/cache; the client checks it on each changed cached token.
   An expired session blocks and routes back to Core authentication before any
   browser sign-in. `client.recent(payload()['jobDefinitionId'])` uses
   Common's bounded recent read through Core. Pass its complete result, the
   latest accepted-at time for this load, and `client.core.summarize_status` to
   `course_post_import.duplicate_check`. Only `clear` permits a new submission.
   Track a matching newer active/completed ingest automatically; an older active
   job, unknown active parameters, failed matching job, incomplete recent read or
   ambiguous identity requires reconciliation. Never submit an overlapping job.
5. Obtain current target/job/privilege findings through the declared Core ESS
   owner; a successful recent-list GET is not proof of submission permission.
   Build trusted prerequisites with `setup_outcome=verified`, `job_ready=true`,
   `duplicate_check=clear` and a real `evidence_ref`. Call
   `course_post_import.handoff(requests, records, project_id, verifications,
   searches, prerequisites)`. The aligned lists must contain every original
   load member; no row may be silently dropped. Changed/stale observations,
   consent, target, payload or receipt block. Legacy receipts without disclosed
   consent return `approval_required`; show one concrete remaining-job preview
   under the Common approval policy before any submission. Never infer consent
   from the historical load approval.
   The host may use `course_post_import.continue_indexing` to compose the same
   handoff, fresh duplicate check, exclusive dispatch/reuse, durable journal and
   interruptible monitor. Pass aligned original rows/results and the Common
   client. This continuation returns immediately for already-searchable,
   setup-only, stopped, unsupported or unqualified cases; it never creates or
   resubmits Courses. After it returns, perform step 8 only for successful ESS
   and a still-running host.
6. For `ready_for_core_submission`, call
   `course_post_import.dispatch(ready, project, client.submit_once)`. It validates
   the Core envelope and reserves an exclusive durable journal before one
   submit-only Core call, then persists the returned request ID immediately.
   An uncertain write or receipt-persistence failure leaves the reservation;
   reconcile it and never replay the submission. For an applicable existing job,
   retain its exact ID/parameters/time and track it instead, recording that this
   run did not submit it. An existing ID alone does not establish applicability.
7. Announce **30-second checks for at most 30 minutes** and the stop option.
   Call `course_post_import.monitor(request_id, client.read_once, save, stopped=…,
   notify=…)` in the active host. `save` must persist each observation into the
   selected project's ESS journal with target, operation and request ID. `notify`
   supplies progress updates at least every 60 seconds. Core performs each
   bounded status GET; the host controls interruptible one-second waits between
   checks. Do not use a second nested Core poll loop. Honor stop during an
   in-flight read and do not advance to readback or another job afterward.
8. Success of ESS does not establish Course search visibility. After terminal
   success, repeat fresh read authorization and the same exact Course search.
   If still absent, report `search_verification_pending` and resume reads; do not
   reingest automatically. Store Course creation, job processing and search
   verification as separate outcomes. A failure preserves Core's status and any
   available ProcessLog via the Core owner; report nonzero/incomplete overall
   follow-up status without changing a verified creation into a failed create.

At timeout or interruption retain environment, operation, job definition,
request ID, last status and elapsed wait. Stopping local checks never cancels the
server job. An explicit resume opens another bounded monitoring window on the
same ID, without dispatch; no automatic new submission or recurring automation.

## Acceptance

Offline tests cover real Core capture/preview/receipt integration, one batch
authorization, no index for an already-searchable Course, denied/incomplete search,
identity conflicts, stale or changed evidence, setup-only consent, legacy receipts,
exclusive no-replay dispatch, duplicate jobs, terminal errors and interruptible
30-second/1800-second polling. No new Course or ESS job is submitted by these
tests. Live Course indexing acceptance remains separate from these results.
