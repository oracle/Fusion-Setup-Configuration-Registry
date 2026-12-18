# Manage AutoPost Criteria Sets Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| GL-781527 / GL_AUTOPOST_OPTION_REQUIRED | Native save/import requires at least one criterion, including for a disabled set. Reconcile the failed exact identity through the declared current-state reads; do not infer persistence from a nested row-processed counter. If no parent exists, an add-only request cannot proceed as an update. Retain a draft and collect the first criterion before a separately validated complete create. Do not invent All selections or automatically replay the rejected parent-only ZIP. |
| GL-781536 | Saving a new set with an existing name was rejected: specify a unique AutoPost name. Preserve the existing record; do not silently convert a create into an update. |
| Source/template failed | Stop before payload construction. Preserve the existing export process reference and obtain ProcessLog through the shared export workflow. A metadata-only ZIP with COMPLETED_ERRORS is a failed template, not an empty successful template. Do not automatically replay the export or switch to a populated definition as a data source. |
| Server initialization failure | A process log reporting null HelperContext in a definition import or independent export is a service failure, not a validated payload-field error. Preserve process evidence, do not infer a field correction, and do not replay a write. Reconcile actual state before a separately approved corrected attempt. |
| Required SecurityFlag | Blank was rejected by the import entity even though it is absent from the visible form. Verify the target-compatible UI-equivalent definition-security choice and apply only that approved field change, and reconcile current identities before a new immutable validation/approval lifecycle. Never invent an access assignment as a fix. |
| PeriodName required despite populated CSV | Preserve the failed row and compare the final immutable child cell, key fields, compatible blank template and attribute/type metadata. A named period and ALL both failed in observed create diagnostics, so do not classify every occurrence as a missing lookup or silently substitute a period. Controlled UI-versus-service envelope, XML attribute/type ordering and CSV header/value ordering probes did not resolve it. Stop speculative writes and bulk imports for the affected target contract. Preserve a minimal reproducible archive, metadata, logs and reconciliation evidence for product investigation. Indexed backend source also shows AutomaticPostingOptionEOImpl.setLedgerId clearing PeriodName on any change, including its initial null-to-ID assignment (lines 508-513). An isolated Java test of the extracted setter reproduced that loss. Combined with import-handler ledger resolution, this is a code-supported explanation for the observed signature, not proof of the deployed ADF call order. A backend candidate that preserves the supplied period on initial assignment needs a full ADF build, deployment and target import/read-back before it is called a fix. Do not encode a schema change or validation bypass as a skill workaround. Resume only after new mapping/deployment evidence and a bounded successful pilot with independent read-back. |
| GL-781250 | An exact criterion tuple was rejected even at a different priority. Correct the duplicate business tuple; distinct tuples may share priority. Do not renumber as a duplicate fix. |
| BOSS read incomplete or stale | Preserve the shared client diagnostic and return inconclusive; HTTP 200 alone, a failed filter or incomplete pages do not establish absence. Select full task-data export only through the declared fallback contract when REST cannot provide complete required evidence and the owning export prerequisites pass. Otherwise stop the dependent check. Do not replay an uncertain write. |
| BOSS definition GET returns 403 | Preserve the denial and use the declared authorized full-data export fallback in ora_reference_lookups.md. A successful full-data export with all expected CSV headers and zero business rows establishes an empty create comparison scope. Failed/error export status blocks import even when CSVs contain headers. |
| Staged request incomplete | Retain supplied parent inputs as a project draft, list the missing required criteria inputs and stop before payload approval. Never invent a broad condition or claim the draft is saved in Fusion. On continuation, resolve whether the target is still a draft or an existing exact-key record before choosing create or update. |
| Basic LOV input unresolved | Use Guided LOV choices for missing/uncertain inputs and scoped no-match recovery. Retain the original input and classify API failures as unresolved; require explicit selection and exact revalidation. No full-data export is allowed for choices, and account combinations remain user-provided. |
| Missing reference or incomplete duplicate evidence | Report the exact unresolved business reference and safe next action. Do not create dependent ledgers, accounts, rates, sources, periods or permissions implicitly. |
| Identical existing definition | Compare parent options and the complete child multiset after normalizing only documented technical representations. Report an idempotent no-op; do not submit another import. |
| Existing identity differs | Show the field-level differences and require an explicit update decision. Preserve unrelated current children and fields; destructive child removal and rename are outside the verified create contract. |
| Local Unicode output failure | A console/preview UnicodeEncodeError before upload is a local encoding failure, not invalid business text. Preserve the UTF-8 archive, invoke the owning core CLI with UTF-8 enabled, and rebuild a failed preview through Task Hook. Never transliterate approved names or bypass a missing envelope. |
| Authentication failure | Delegate the permitted cached-token read refresh and attempt bound to core authentication. Never infer a specific missing role from HTTP 403 alone; an authorization failure requires privilege review rather than repeated token refresh. No token, cookie or credential content in diagnostics. |
| Import accepted | Retain server process/request references and report accepted or in progress. Acceptance is not record verification. Use a separate requested status check through core.data-loader; review actual ProcessLog before assigning a terminal import outcome. |
| Errors or partial success | Preserve successful parents/children and every actionable error with its business key. Use the declared current-state resolvers, obtain a complete comparison source for uncovered fields, and prepare only a reviewed correction. Never replay the entire batch automatically or delete successful rows as rollback. |
| Timeout or unknown write outcome | Report environment, task, process/request reference, last status and elapsed bound. Stop polling at the declared timeout; use the owning shared/core status command when the user asks to check again. Reconcile before retry. |
| Post-import mismatch | Do not report success. Compare parent and every child through the declared read contracts with explicit field coverage. Obtain a complete alternate source for unexposed fields; count-only or identity-only reads do not establish full success. Import success with missing or changed children is a verification failure. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/invalid user field or CSV shape | Correct input before preview |
| catalog_or_metadata_mismatch | Wrong task/schema/unsupported contract | Resolve metadata and rebuild |
| auth_expired_or_invalid | Authentication evidence fails | Use core authentication |
| authorization_or_privilege | Access is denied | Preserve the actual diagnostic and confirm required privileges |
| transport_or_environment | Network/response not available | Record bounded read failure |
| fusion_api_error | Server reports a business error | Inspect ProcessLog and exact affected keys |
| process_timeout | Polling bound exhausted | Stop and preserve last status |
| process_failed | Terminal import/export errors | Reconcile partial state |
| artifact_persistence | Evidence or immutable file cannot be saved | Stop before side effects |
| approval_blocker | Required core approval/envelope missing | Complete the owning core workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preflight | Friendly task, target, intended record counts and missing business choices; retain technical digests internally. |
| Ready terminal | READY means task-rule preflight passed. It is not approval, a submitted job or imported-record success. |
| Verification | Actual process-log outcome and independent parent/child comparison; distinguish untested combinations from verified behavior. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.GATE | step | 60 | execution_gate | success->AP.READY;failure->AP.RETURN_ISSUES | AP.DESIGN | stop | Always; apply only the source rows whose conditions hold |
| AP.READY | terminal | 70 | terminal | none | AP.GATE | stop | Always; apply only the source rows whose conditions hold |
| AP.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Always; apply only the source rows whose conditions hold |

## Evidence and Boundaries

UI evidence: fresh Create AutoPost Criteria Set form, saved synthetic criteria set and reopened options; Enabled initially clear, batch creator approval initially selected, Process All initially Yes, number-of-criteria conditional enablement, Actual row default and All/Actual/Encumbrance choices were observed. Numeric zero in the limited-criteria count produced GL-781529; signed date offsets persisted in a saved, reopened and exported UI case. Distinct tuples at equal priority saved; an exact duplicate tuple at a different priority was rejected with GL-781250. A ledger-set criterion with a compatible named period also saved, reopened and exported. These are UI/export results, not successful native-import claims. Before/after FSM exports confirmed exact linkage and ALL tokens. No tenant-specific choice is reusable input.

Oracle sources: [26D posting overview](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/automatic-or-manual-journal-posting.html), [26D AutoPost execution](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/how-can-i-run-the-autopost-process.html), [26D GL_AUTOMATIC_POSTING_SETS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingsets-10188.html), [26D GL_AUTOMATIC_POSTING_OPTIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/glautomaticpostingoptions-10185.html), [journal categories GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-journalcategorieslov-get.html), [REST endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html). Verify latest applicable docs and actual target metadata; do not equate API version with quarterly release.

Public ADF source/category resolution was live-verified. Public ADF catalog inspection did not establish a direct criteria-set definition GET. Code-backed conclusions and their revision limits are stated below; the root cause of the native create failure remains unresolved. Definition-read coverage is owned by ora_reference_lookups.md. Some optional UI fields may be absent from the FSM package; a visible input alone never authorizes an invented CSV column.

See the [verified code and runtime evidence](ora_reference_lookups.md#evidence-and-boundaries) for the task contract and revision limits.
