# Automatic Profiles search indexing after creation

Complete indexing as part of supported person-profile, Job/model-profile and
catalog/item creation. The agent owns any required ESS submission and monitoring;
do not ask the user to run jobs manually. A UI visibility check is not required.
Report the indexing result without claiming a visual UI check occurred.

This is a pillar post-load execution route through
[Core REST](../../../../../core/fusion-api/rest-api-client/SKILL.md) for diagnosis
and [Core ESS](../../../../../core/fusion-api/ess-job-submitter/SKILL.md) for
submission and monitoring. It does not add writes to Core Data Loader or change
the supported creation routes. Template/proposal/package-only work does not run
indexing. Honor an explicit submission-only request or a user stop.

## Choose the affected indexes

Derive the index set from the approved task and captured records. Retain required
identities in session memory; do not reopen or persist native source, previews
or Data Loader approvals for this step.

| Created or changed objects | Index Name to Reingest |
| --- | --- |
| Job/model profiles and their indexed translations/extra information | `fa-hcm-modelprofile` |
| Person profiles and their indexed translations | `fa-hcm-personprofile` |
| Item Catalogs and catalog-backed Content Items, including indexed translations/relationships | `fa-hcm-contentitem` |

For mixed person/model data, include both affected indexes. Translation tasks use
their parent object's index. Deduplicate by index, not skill or child row. Do not
run all three for a task affecting only one. No independent OSCS job requirement
has been established for Rating Models, Profile Types/Content Sections, Content
Subscribers, Talent Notifications, Content Types, Instance Qualifiers or
Educational Establishments merely because their task names contain Profile.

## Check incremental ingestion before initial ingestion

After successful loading, automatically choose the first applicable path:

1. **HDL/HSDL automatic processing:** inspect the data set's **Review Processes**
   or its documented REST `processes` / `subprocesses` children for **Update
   Oracle Search Indexes with HCM Data Loader Changes** and **Oracle Search Bulk
   Ingestion**. Match the load's Content ID and affected scope, not just a recent
   successful job name. Monitor an existing request through Core ESS and inspect
   its result/log. Successful processing covering this load satisfies indexing;
   do not also run initial ingestion.
2. **HDL captured changes without successful automatic processing:** use the
   supported on-demand **Update Oracle Search Indexes** process through Core ESS,
   scoped to this data set's Content ID, when its live parameter contract and
   captured-change applicability are established. The broader business-object
   scope is used only when intended. The agent submits and monitors this job;
   Oracle's term "manual" does not mean handing execution to the user. This
   process does not use `Index Name to Reingest`.
3. **Confirmed service ingestion:** for REST/ADF creation, a supported service
   contract and successful ingestion outcome covering the created records can
   satisfy indexing without another job. Do not assume all REST writes index
   records, or apply HDL post-processing to an FSM import. Profile
   synchronization jobs such as `PositionProfileSync` are not OSCS receipts.
4. **No applicable completed incremental path:** after successful creation,
   submit the initial-ingest job below for each affected index. This includes
   supported FSM catalog/item creation without a confirmed ingestion outcome,
   missing index initialization and cases where HDL change IDs were not
   captured. No empty UI search or separate troubleshooting request is needed
   to reach this step. Diagnose a failed incremental job before choosing this
   different recovery operation; do not blindly replay a failed request.

Oracle documents [automatic HDL ingestion](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/maintaining-oracle-search-indexes.html),
[data set process review](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/how-you-review-automatically-submitted-post-processes.html),
[process REST resources](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-dataloaddatasets-requestid-child-processes-get.html)
and [on-demand incremental ingestion](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/manually-submitting-the-bulk-ingestion-process-for-oracle-search-indexes.html).
Incremental ingestion is preferred for small loads. The effective configuration
and file overrides matter: `ORA_ENABLE_OS_BULK_INGEST=Y` and
`ORACLE_SEARCH_UPDATE_MODE=ORA_BULK` are documented defaults, while
`DISABLE_POST_PROCESS_TASKS OracleSearchBulkIngestion` suppresses automatic
submission but retains changes. Initial-update mode can disable change capture.
See the [SET instruction table](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-set-instruction.html).
Do not silently change loader settings, source SET instructions or profile options.

## Agent-executed ESS indexing

The initial-ingest job is **ESS job to create index definition and perform
initial ingest to OSCS**. The observed Fusion contract is
`JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob`, application
`FscmEss`; verify it against the selected target's live metadata before use.
Set **Index Name to Reingest** to one exact value from the table. Verify the
full parameter contract, including **Use Existing Index**, rather than guessing
REST parameter names or defaults from UI labels.

Check existing requests on the same target before submitting. Reuse a matching
running request only when it covers the current changes, and retain a successful
receipt only when it covers this load. An older unrelated success is insufficient.
Reconcile an unknown submission outcome before any new write.

Apply [one workflow approval](../../profile-types-and-content-section-configuration/references/workflow-approval.md).
Include the conditional indexing operation, exact job/parameter scope, full-index
impact and allowed receipt-derived ID bindings alongside the normal final load
preview. One approval of that complete workflow covers every declared ESS branch;
do not ask again when an approved branch or index becomes applicable. Materialize
only the reviewed payload and permitted same-load IDs, then derive Core's
`approved_submission` and exact payload hash from the existing workflow approval.
Core validation and monitoring remain required. Obtain a revised workflow
approval only for an unreviewed change or new retry, not for each approved job.

Submit required indexes serially and track each returned request ID before
continuing. Never leave the index blank, schedule recurring initial ingestion,
or submit an initial job after a confirmed applicable incremental success.
Oracle's [initial-ingestion guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faeos/run-initial-data-ingestion.html)
describes an on-demand initialization operation and serial execution.

Announce a 30-second polling interval and a maximum 1800-second post-load
indexing window, with the user stop option. Use separate Core status calls,
bounded by the remaining deadline. Monitor successful completion and inspect
available ingestion errors/counts; accepted submission alone is insufficient.
Do not retry an uncertain or failed write, replay the load, modify records or
substitute browser/direct API execution for a missing Core route.

## Completion and failures

Return a `search_indexing_result` with status `completed`, `pending`, `failed`,
`blocked` or `not_applicable`; include the selected indexes, ingestion route,
covered load/Content ID, ESS request IDs, terminal/last states and sanitized
diagnostic references. Retain only records permitted by the project policy.

Do not report the creation task as fully completed until every affected index
has a successful applicable ingestion outcome. On timeout, user stop or failure,
preserve the successful creation result and report indexing as pending/failed
with the request ID and the agent's next status/diagnostic action. If access,
prerequisite configuration or a verified execution contract is missing, report
that concrete blocker rather than asking the user to run the job manually.
An existing request can be resumed without reimporting or resubmitting it.

No UI visibility check is part of this completion gate. A later explicitly
requested UI investigation can check access, filters, effective dates and search
behavior separately; do not change business data merely to alter search results.
