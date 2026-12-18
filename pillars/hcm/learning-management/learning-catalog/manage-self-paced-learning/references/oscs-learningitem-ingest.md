# OSCS Learning item ingest after an uploaded-file load

After the uploaded-file Data Loader request has an accepted identity and its
media-processing class job(s) have completed, submit **one** OSCS ingest for
`fa-hcm-learningitem` per archive, even when that archive contains many SPL
items. This is a global index operation. Check for an already running or
completed equivalent request before submitting another one.

The 26D Fusion
`AccessControlListInitialIngestionJob.java`
constructs the `FndOSCSIndexIngestJob` definition from package
`/oracle/apps/ess/fnd/applcore` and passes the named index as
`submit.argument1` (lines 98–100 and 230–235). The existing FSCR HCM Job and
Position workflows use application `FscmEss` with this same job and an exact
index name. Oracle's
[initial ingestion guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html)
requires the selected index parameter; leaving it blank may ingest all
supported indexes. The exact Learning payload is:

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob",
  "application": "FscmEss",
  "requestParameters": [
    {"name": "submit.argument1", "paramType": "STRING", "value": "fa-hcm-learningitem"}
  ]
}
```

Use `self_paced_post_import.plan` to bind this payload to one Data Loader
archive and receipt. Confirm target job availability, ESS privilege and no
known duplicate or active ingest. Show the exact target, payload and global
index scope in the combined load approval. After media verification, reuse the retained consent without another prompt; request approval only when omitted or changed. Submit it once through
`core.fusion-api.ess-job-submitter`, poll its returned request ID and retain
status/ProcessLog. An uncertain submission is reconciled by that request ID;
it is never replayed automatically.

Search readback is separate from ESS status. For each imported SPL, resolve its
exact Learning item number and ID, then check the specialist catalog index
with current filters and security. A successful global ingest does not prove
that a particular item is visible. Media processing and OSCS indexing have
different purposes; neither substitutes for the other.

## Reuse an applicable existing ingest

If the duplicate check finds an ingest for `fa-hcm-learningitem` started after
this item's media processing, poll that request automatically rather than submit
another. Confirm its index parameter and time; job definition alone is not enough.
If the single-request status omits parameters, use Learning Common's `learning_ess_recent.recent_requests` with the Core ESS
client and a bounded window with `fields=requestId,state,requestParameters,submissionTime,completedTime`.
After terminal success, independently verify the exact item in specialist search.
Record that the existing job satisfied the follow-up and was not submitted by this
run. An active job with unknown parameters requires reconciliation; do not overlap
it or claim it indexed the requested item. Poll at 30 seconds for at most 30 minutes,
honor stop, and preserve the request ID and last status on timeout.
