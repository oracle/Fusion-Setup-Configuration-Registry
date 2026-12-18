# Assignment profile index after creation

Prior successful job history is optional corroboration of the declared job
contract, never a requirement for its first execution. Empty history is distinct
from denied/incomplete history reads, which still block that ESS operation.

The create workflow includes one conditional ESS request for
`fa-hcm-learningassignmentprofile` in its normal final load preview. After a
successful load and complete exact-profile readback, submit it through Core ESS
and monitor its request ID. This is **an entire-index operation**, covering other
assignment profiles too. Coalesce all profiles in the complete approved creation request/workbook into one job,
even when the batch planner requires multiple Core loads;
never submit per learner, criterion or profile row. No recurring schedule is created.

The default completion boundary is **submission plus ESS outcome monitoring**.
Do not automatically query profile search or navigate the UI after the job.
Report `profile_search_visibility=not_checked` and "Search visibility was not
checked." A separate user request may select the existing qualified search
verification route; lack of a search check does not make a successful index job
pending or failed. This boundary does not waive profile, audience or attachment
readback and does not change the Python or `jsonschema` submission dependencies.

This is separate from learner-record incremental ingestion in
[processing and ingestion](processing-and-ingestion.md). A missing
Process Learning Records ID or `AR_BULK_INGEST` program name does not block this
profile-index branch. Those identifiers still govern the learner-record branch;
never fabricate them or substitute the profile-index job for that batch job.

## Exact job and approval

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob",
  "application": "FscmEss",
  "requestParameters": [
    {"name": "submit.argument1", "paramType": "STRING", "value": "fa-hcm-learningassignmentprofile"}
  ]
}
```

Use [profile_indexing.py](../scripts/profile_indexing.py) `preview(context)` and
Learning Common's `preview_markdown` alongside Core's unchanged create preview.
Disclose the entire-index scope and exact target/payload. Follow the existing
[single approval policy](../../learning-management-common/references/ess-follow-up-approval.md):
one approval covers the create and this conditional job. Use Common `approve`
with the actual response, then `bind` to the accepted sanitized load receipt.
Setup-only, submit-only and stop defer this follow-up. Do not ask an additional
technical question about index names, processing IDs or batches.

An earlier create approval that omitted this job cannot authorize a later
submission. Recovery for an already-created profile needs this concrete remaining
job preview once; it never needs another profile create. Changing the skill does
not itself submit a job against an existing profile.

## Active host continuation

1. Prepare `preview(context)` for the complete selected proposal. Keep its
   `operation_ref` and `setup_fingerprint` stable across split loads. Before
   dispatch, use `profile_index_preflight.continue_indexing` with Common
   `learning_ess_execution.CoreEss`, the selected project/properties and a trusted
   principal reader from the verified Core OAuth identity. The Common client
   verifies the configured target, active Run Book and principal on token change.
   It reads the exact current account through Core REST SCIM and all requests for
   the exact job/application through the Assignment Profiles-owned
   [history reader](../scripts/profile_ess_history.py). Its `history` wrapper uses
   the unchanged Common session checks and existing Core `build_url`/`request_json`
   primitives. Pagination and completeness validation belong to this profile
   workflow; no new Core API or shared-client history method is required.
   This is an executable collector, not caller-supplied `job_ready` flags.
2. After each Core load succeeds, independently reconcile its profiles, saved
   fields, criteria and requested attachments, then call `bind_creation` with the
   actual receipt, times and verified IDs. Preserve every group. After ALL groups
   finish, call `bind_batch(context, expected_references, loads)`, where
   `expected_references` is the complete frozen proposal from BEFORE splitting.
   Each load supplies its sanitized `receipt`, `creation` binding and `profiles`
   map from proposal reference to saved ID. Missing, failed, extra or duplicated
   members block the aggregate. Use the returned aggregate receipt/creation for
   consent, preflight, dispatch and resume, including the one-group case.
   Bind Common consent to that aggregate receipt. Never call the indexing
   continuation inside the group loop. The final completion time is the latest
   completion of any load. No learner-processing ID is needed for this index.
3. The profile-owned history reader selects the documented paginated
   `GET /ess/rest/scheduler/v1/query/FscmEss/requests`, filtered to the exact job,
   ordered by request ID, with full parameters/status/timestamps. Numbered pages
   start at 1. An explicit empty page completes the read; the live target returns
   `items:null,count:0` there. Changed scope, repeated rows, malformed pages,
   timeout or page limit fails closed. It includes older active jobs, unlike
   the existing recent-only Course/SPL reader. Its unchanged limits are 100 pages,
   25 seconds per GET and 120 seconds overall; reaching a limit is incomplete,
   never evidence that no job exists. Use only for selected duplicate/recovery
   inspection; a successful GET does not authorize submission.
   Contract: [26D Scheduler paginated query](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-ess-rest-scheduler-v1-query-application-requests-get.html).
   Persist sanitized evidence before
   dispatch; never synthesize completeness flags from a partial response.
   The collector corroborates deployed job/application/STRING parameter shape
   from an observed successful execution. The supported named index remains
   grounded in Oracle's ingestion documentation. No matching executed contract
   leaves a catalog blocker requiring authoritative target evidence.
   Access is assessed from the current exact
   `ORA_FND_APPLICATION_ADMINISTRATOR_JOB` role and the documented
   `FND_MANAGE_SCHEDULED_JOB_DEFINITION_PRIV` chain. This is NOT proof of effective
   deployed grants; retain the warning, and let Fusion enforce the approved POST.
   An unknown/custom role needs security-owner assessment, not guessed inheritance.
   A request-list GET or permissions on an old request cannot prove new-job access.
4. Call `next_step` with bound consent, creation, qualification and lookup.
   Qualification and lookup must be at most five minutes old. A matching request
   submitted after successful load completion is tracked, including failed jobs
   whose failure must be reported. An older active request or active all-index
   request blocks a new submission until it finishes; then repeat the read-only
   checks. An older successful job cannot cover later writes. Unknown parameters,
   incomplete lookups and multiple matching requests stop for reconciliation.
5. On `submit_profile_index`, use the exact Core delegation and exclusive journal:

   ```python
   result = profile_indexing.submit_once(
       decision, project=project_path, journal_directory=journal_path,
       core_submit=client.submit_once, save=atomic_receipt_save,
       stopped=user_requested_stop)
   ```

   Use a dedicated profile-index journal directory inside the selected project.
   The helper reserves before Core's single submit-only call, saves the returned
   ID immediately and preserves uncertain/reserved state without replay.
   For an interrupted POST without an ID, explicitly select the read-only
   `profile_index_preflight.reconcile_uncertain` path. It may adopt one exact
   post-reservation request and records `submitted_by_run=False`; it never
   removes the reservation or retries. No match or ambiguity remains blocked. Core
   authentication occurs before the POST; the adapter never retries that POST.
   Persist only sanitized receipt/consent/binding/status evidence, not source or
   learner payloads. A persistence failure does not authorize resubmission.
6. Monitor `stage='ingestion'` with the existing `assignment_monitor` and this
   Common client, using a separate profile-index checkpoint. The status adapter
   calls `profile_index_preflight.observe(client, context, creation, request_id)`;
   it enriches missing job definition, application, parameters and submission time
   from the exact complete profile-owned history read through Core transport,
   never replacing status/error fields with historical values. Poll every 30 seconds for
   up to 30 minutes, with interruptible waits and progress at least every minute.
   Track an adopted request using its actual acceptance time. Status must match
   target, request, job, application, index parameter and post-load occurrence.
   If status omits parameters, enrich only from that exact request in the complete
   Core lookup. On timeout/failure preserve the request ID, last status and
   sanitized diagnostics; resume that ID rather than submit another job.
7. Finish this branch after the ESS monitoring outcome. Report the actual job ID
   and `profile_indexing` outcome separately from load, learner processing and
   learner-record ingestion. Set `profile_search_visibility=not_checked`; do not
   dispatch a search request or UI check automatically. ESS success alone does
   not establish UI visibility. Only for a separate explicit search-verification
   request, use a current target-qualified `learningAssignmentProfileSearches`
   request through the selected Core workflow for the exact profile number/ID,
   intended user and filters. Missing qualification leaves that separately
   requested check unverified. Do not substitute `learningRecordSearches`,
   recreate the profile or repeat ingestion automatically.

The host continues this profile-index branch even when the independent
learner-record ingestion branch lacks its processing/batch correlation. Keep
learner errors and both branches' statuses; profile indexing never clears them.

## User-facing index outcome

Use actual profile/job identifiers and observed states. Describe creation as
verified only when its independent readback passed; retain any learner
failures alongside the index outcome. The following messages describe this branch:

| Observation | Message |
| --- | --- |
| Submission accepted | "Search-index refresh job {id} was submitted. I'll check its status every 30 seconds for up to 30 minutes. You can ask me to stop checking." |
| Applicable existing request adopted | "Search-index refresh job {id} already covers this creation request. I'll monitor that job; no new job was submitted." |
| Terminal success | "Search-index refresh job {id} completed successfully. Search visibility was not checked." |
| Terminal warning | "Search-index refresh job {id} completed with warnings. {Sanitized warning details}. Search visibility was not checked." |
| Terminal failure | "Search-index refresh job {id} failed. {Sanitized available details}. The created profile remains saved; no retry was submitted. Search visibility was not checked." |
| Monitoring timeout | "Monitoring ended after 30 minutes for index job {id}. Last observed status: {state}. We can resume checking this job without submitting another. Search visibility was not checked." |
| User stop or interrupted checks | "Status checks stopped for index job {id}. This does not cancel the server job. Last observed status: {state or not yet available}. Search visibility was not checked." |
| Blocked before submission, including missing validator | "Index refresh was not submitted; no job ID is available. {Actionable blocker}. Search visibility was not checked." |
| Uncertain submission without a returned ID | "Index submission could not be confirmed; no job ID was returned. Reconcile the existing submission before any retry. Search visibility was not checked." |

Never classify an uncertain POST as definitely not submitted. Never report a
timeout as still running unless that was the actual last observed state. Keep
the environment, operation, request ID, last state and elapsed wait in the
existing monitoring diagnostics. Resume uses the same request ID.

## Evidence and scope of qualification

Latest Learning release verified on 13 November 2026: **26D**, through the
[current HCM Readiness page](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html)
and [Learning 26D](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/index.html).
[Current cumulative ingestion guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html)
lists `fa-hcm-learningassignmentprofile`. The original
[26A Redwood enablement note](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/lear-26a/26A-learning-wn-f42553.htm)
names the same process/index; no newer feature-specific replacement was identified.

Oracle describes initial ingestion as a one-time configuration task, not a
recurring scheduled process. The explicit requested FSCR behavior is one
disclosed **index-wide reingestion after the complete approved creation request**, not a claim
that Oracle requires rebuilding the index for every profile. The exact ESS
payload shape follows the existing Learning Core ESS integration. Its use for
this index still requires deployed-contract and privilege qualification above.
Do not quietly present it as targeted incremental ingestion.

Live source inspection of Main-HCM-Learning / learning-administration-ui showed
`postLearningAssignmentProfileSearchesFetch.js` revision
`f1128cc455f6d9b89bbc15d8f5f77f10cc22e15b`, lines 25–39, calling the dedicated
profile search with elastic transforms. `manage-assignments-page.json` revision
`e80827f4664886f61568995c1d542c429e69c9c3`, lines 420–426, includes
`assignmentProfileNumber` and `assignmentProfileTitle` in keyword fields.
Source index timestamp: 12 November 2026 14:07:53 UTC; deployed build equivalence
is unknown. Offline orchestration tests do not prove live ingestion or UI search.

## Compared workflows and evidence

Courses coalesce indexing per complete creation load; SPL coalesces per archive.
Reuse Common's Core client, retained consent and exclusive submission journal.
Neither workflow's caller-supplied readiness flag supplies a live qualification
collector. Profile indexing now has its own collector above and one aggregate
binding across all split loads. The same-item barrier in
[profile batch processing](profile-batch-contract.md) protects learner processing;
it does not justify multiple profile-index jobs.

Read-only qualification sources checked 13 November 2026:
[26D Scheduler query](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-ess-rest-scheduler-v1-query-application-requests-get.html),
[26D Application Administrator privileges](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacsm/Application_Administrator_job_roles.html), and
[current OSCS privilege guidance](https://docs.oracle.com/en/cloud/saas/talent-management/faidy/enable-oracle-search-for-exploring-careers.html).
The last topic is cumulative and documents the shared OSCS process privilege,
not the Learning profile index name. No job-definition metadata endpoint is
assumed. Local tests and successful preflight do not constitute live submission
or search acceptance.
