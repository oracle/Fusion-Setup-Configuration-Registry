# Self-Paced Learning Error Handling

## Existing-item Evaluation addition

For the dedicated `existing_evaluation` request and standalone learnerFeedback
capture, use [existing-item Evaluation](../references/existing-item-evaluation.md).
Validate only one qualified learnerFeedback POST (empty collection) or PATCH
(single unconfigured ORA_NONE record) linked by the existing parent
number, with all unrelated sections empty. Parent-create defaults, main-content
creation rows and creation import keys do not apply. Require fresh same-user
access, complete protected-state/zero-usage and empty-feedback checks, current
registration/LOVs/questionnaire, exact captured rows, one Core approval, final
drift check and receipt-bound load/feedback/preservation readback. No direct REST,
write retry, automatic rollback, parent recreation or implicit indexing is selected.



## Repository preparation failures

Apply [repository failure and recovery](../references/repository-content.md#persistence-failure-and-recovery).
Preserve source choices, exclusions and per-file diagnostics. Unresolved intent,
ambiguous filenames, invalid content and source drift are input validation;
missing connections and denied access are auth/authz; incomplete listings,
transport failures and timeouts are transport/environment; failed private writes
are artifact persistence. Return blocked with an errors array when only some
files downloaded; do not silently load the successful subset. Persist safe
diagnostics through the existing project owners, with environment and artifact
refs, and keep credentials, signed links and remote response bodies out of them.
No automatic integration retry, source-to-URL fallback, load or ESS replay.

## Deactivation outcomes

Apply [deactivation](../references/deactivation.md) and the classified
SPL-DEACTIVATION diagnostics. Input/date/timezone and reason problems need a
fresh preview; missing action hints or explicit denials go to the security owner.
Existing usage/dependencies and scheduled/provider states exceed this route.
After an accepted load, retain its receipt and resume independent reads. A
pending, failed or uncorrelated change request cannot count as success and must
never trigger an automatic repeat PATCH. Date rollover invalidates unsubmitted
previews; it does not invalidate or replay an accepted receipt.

## First-use and publication outcomes

Missing historical acceptance or developer project artifacts cannot block a
supported create. Preserve current target checks and normal Core approval.
For `SPL-NUMBERING-CHOICE`, ask for an exact business number or retain automatic
numbering and pause. Do not manufacture control items or silently change intent.
Revise only the accepted Number choice, rebuild the request/linkage and refresh
explicit-number checks before approval. Invalid pagination, denied reads and
unsupported metadata remain their own errors; do not relabel them as an empty
catalog. After a submitted URL load, report publication from independent readback;
retain Pending Processing/failure/unknown outcomes without retry or recreation.

## Standalone audience load

For a captured standalone `learningItemAudiences` section, follow
[catalog visibility and audiences](../references/catalog-visibility-and-audience.md).
Validate only the exact missing Person/User Group association rows with
`self_paced_audience_load.validate_capture`; do not require parent/content rows
or apply parent-creation defaults to this dependent load. Resolve current standalone
registration, Private receipt-bound parents, exact references and scoped access.
Active groups with ORA_NEEDS_PROCESSING produce a membership-readiness warning.
Absent manual audience audits and audience-only person-profile mappings use the
bounded Fusion-enforcement assessment; explicit denials or failed reads block.
Core owns the one retained approval and submission. No direct audience REST writes.
Other captures retain the parent/content rules below.


Current session behavior follows [current-execution.md](../references/current-execution.md):
accepted proposal conversion, exact Core capture, one final Core approval and
receipt-bound recovery. Archive-byte examples apply only to historical receipts.

Current execution is bounded by [state and verification](../references/state-and-verification.md).
Rows describing standalone children, content actions or destructive lifecycle
retain source requirements for qualification; they do not enable a Direct REST
mutation exception or bypass the current SPL snapshot gate.


The task fails closed, preserves row-scoped evidence, and never turns an
uncertain mutation into an automatic write retry.

For uploaded files, apply [the attachment verification policy](../references/redwood-chunked-upload.md#completion-without-verification-downloads).
Use acknowledged transfer journals and independently read attachment metadata;
do not require a verification download before or after creation unless the
selected framework contract requires it or the user requests a byte-integrity
diagnostic. Retain local source hashes and all other completion checks.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required input or applicable dependency is missing | Return MISSING before payload construction for the affected row; retain an incomplete proposal when Proposal Readiness permits one and list the exact missing values/evidence with targeted questions |
| User approves an incomplete proposal | Acknowledge agreement with the proposed values, retain MISSING execution blockers and request the unresolved information; do not create a Fusion Draft, executable payload or load artifact, or treat that agreement as exact-artifact approval |
| User supplies missing information or corrects a preliminary proposal | Retain prior supplied/generated values and provenance, apply the correction and revalidate affected findings; prepare a new final approval preview only after existing checks pass, then obtain the existing executor's exact approval |
| Learner content URL has malformed HTTP(S) syntax | Report an input validation failure for that row; request correction without silently replacing the retained source |
| Data Loader registration, template, component, or selected operation is missing or ambiguous | Block the mutation; do not substitute the similarly named Direct REST collection or silently choose another business object |
| A Direct REST mutation is requested without a named exception or current unsupported-operation evidence | Stop before the final approval preview and return the missing route evidence; a preliminary proposal cannot authorize a fallback |
| Zero or multiple exact identity results occur | Stop the affected operation and return sanitized match evidence; do not select the first result |
| Audience lookup returns zero candidates | Report current availability unverified, not confirmed absence or missing privileges. During receipt-bound SPL planning only, validated original identity evidence permits one identical read-only contradiction check under the current verified target/principal and query contract. A second empty result stops; preserve the receipt and diagnostics. See [audience revalidation](../references/catalog-visibility-and-audience.md#empty-lookup-results-and-revalidation). |
| Audience lookup returns multiple candidates, a nonmatching reference or a changed original source ID | Distinguish ambiguity, query mismatch and identity drift. Block without selecting a candidate or repeating the query automatically; a changed ID after the bounded contradiction check still blocks. |
| A row is invalid in a multi-row request | Exclude that row, show its correction, and continue planning independently valid rows without hiding the failure |
| Preview or current-state fingerprint is stale | Invalidate row and aggregate approval, re-read state, rebuild the preview, and request new approval |
| Approval is denied, absent, stale, or does not accept a preview-only omission | Do not issue the mutation; return the denial or missing acceptance without side effects |
| A mutation returns an authentication or authorization error | Do not replay the write; refresh authentication only for a new safe read and reconcile first |
| Core loader diagnostics contain an HTTP 5xx server fault | Retain bounded item/batch status facts as SPL-LOAD-SERVER-ERROR (Fusion API failure), including the fallback Message when MessageText is only a placeholder. Read every item independently; do not settle server-error rows, index, replay the load, or qualify a staged route until the original failure is reconciled and a correction separately approved. |
| A mutation result is uncertain because of timeout, disconnect, or ambiguous response | Reconcile the affected request before retrying or writing to the same item. Independent items, including generated numbers, may proceed under continue_independent or ordinary creation. Honor a declared batch stop_on_uncertainty policy; an accepted load awaiting verification alone does not stop unrelated items. Never replay uncertain writes |
| Uploaded-file Data Loader ends Warning | Keep its raw status, counts and diagnostics. For each file row, resolve the exact item/content and matching server attachment under the file-content procedure. If present, count only that row's upload as server-verified success and continue separately approved post-processing; if absent, stop that row's processing without automatic retry. For a raw source larger than 100 MB, report file size as the most likely but unconfirmed cause unless a specific diagnostic establishes otherwise. |
| Change-request or content processing exceeds the bounded poll window | Return sanitized process identifiers, last status, elapsed time, known effects, and a safe next read |
| Readback differs from the approved preview | Report partial, failed, or indeterminate verification and preserve the mismatch without claiming success |
| Catalog processing is unverified after a successful load | Report load and persisted item/content separately from processing and search visibility; require attributable catalog_changes findings or the source-backed operation-specific not-applicable evidence in state-and-verification.md; a search-ingest success or Draft flags cannot replace this evidence |
| ESS raw state and Core classification disagree | Preserve the raw returned state and normalized classification separately; use self_paced_processing.ess_summary and do not infer a job failure or item-processing success from the conflicting flag |
| Parent write-contract checker blocks | Classify input/artifact versus metadata failure, preserve row findings, correct and revalidate before approval; never manufacture a passed result |
| Effective-Of is rejected or description does not persist | Report terminal load errors and exact parent/content readback; no retry, date alteration, automatic repair or REST fallback. A corrected artifact needs new validation and approval |
| Description verification | Compare submitted long and explicit short text exactly; report plain-description derivation separately and omitted short description against baseline. Do not equate HTML long text with its plain derivative or infer stored effective-date boundaries from success |
| Deep-insert content readback does not show status ORA_ACTIVE and its format-specific autoCommit (P for imported SCORM 1.2/2004, cmi5, uploaded AICC and AICC URL; Y for Web URL, PDF, video and presentation) | Report failed or indeterminate verification with the affected field and bounded expected/actual values. Pending ZIP is permitted only for exact-metadata upload reconciliation. Do not patch derived fields or claim final content readiness |
| Activation readback is not Active with DraftExists N and PublishedExists Y, or the content source changed | Report failed or indeterminate activation, preserve the original content evidence, and do not invoke publish as a substitute |
| Target metadata lacks a requested detail | Do not infer a field, enabled lookup value, DFF segment, opaque hash, action body, or concurrency contract |
| Applicable profile evidence is missing, wrong-scope or stale | Block the dependent operation; report the exact code, trigger, scope and missing evidence; do not invent values or prompt for already-satisfied options |
| CAP is readable but contributor authorization or learner audience is unverified | Retain the unresolved access gate; CAP identity validation does not establish contributor privileges or private learner access |
| An exact loader artifact was already approved through core.data-loader | Consume the loader approval for that unchanged artifact once; do not ask for a duplicate parent or task approval |
| An operation has only offline acceptance evidence | Report the recorded capability classification and remaining target checks; do not claim live certification |
| Title lookup is empty, ambiguous, incomplete or not queryable on the current target | Use resolve_self_paced_identity; retain candidate identities, resolve ambiguity and then re-read the selected number or ID; unsupported query escaping requires a technical identity |
| A documented title search returns multiple candidates | Request explicit selection, resolve its technical identity, and rebuild the preview; never take the first match |

For malformed learner URL syntax, return an input-validation finding. Historical
HTTP failures remain historical observations and do not require a retry or waiver.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, approval, exact reference, or applicable contract evidence is unavailable | Retain an eligible preliminary proposal and request only unresolved information; resume validation without converting proposal agreement into execution approval |
| AMBIGUOUS | More than one exact or otherwise indistinguishable required target exists | Provide a stronger identifier and rebuild the preview |
| STALE | Approved fingerprint no longer matches the target or included row manifest | Refresh evidence and approve the new preview |
| UNSUPPORTED | The requested operation, field, content behavior, association, or serialization lacks an approved contract | Select supported behavior or update the source contract |
| DENIED | Approval was denied or applicable access is unavailable | End without mutation or obtain the required authorization |
| PARTIAL | Some approved effects are verified but one or more expected effects are not | Reconcile the exact row and do not replay writes automatically |
| FAILED | Validation, execution, polling, or readback conclusively fails | Review sanitized diagnostics before a new attempt |
| INDETERMINATE | Safe readback cannot establish whether the mutation occurred | Preserve evidence, stop the batch, and investigate before any new attempt |
| ALL_GOOD | Every expected persisted effect is verified and protected state remains unchanged | Return the completed row and run records |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preliminary proposal | Label incomplete proposals, retain supplied values and generated provenance, list unresolved fields and targeted questions, and state that nothing has been created or authorized for execution |
| Before mutation | Exact target, operation, item create key or returned identity, row set and exclusions, before and after values, dependencies, lifecycle and learner effects, content reference, fingerprint, and approval state |
| Demo text disposition | Objective and Ideal Learner text, each target capability and intended persistence; show and obtain exact-text omission acceptance only for confirmed unsupported fields |
| On partial or uncertain result | Row identifier, operation, sanitized request correlation or process identifiers, verified effects, unknown effects, last safe read, and next read-only action |
| On failure | Failure category, stage, sanitized identifiers, known side effects, blocker, and one safe corrective action |

## Retry Rules

| Activity | Retry Behavior |
|---|---|
| Safe read before any mutation | A bounded read retry may occur after transient failure when it cannot create or change data |
| Empty audience lookup contradicts validated original SPL resolution | At most one identical directory re-read through the declared owner after current access and metadata checks; compare the resulting source type/ID with the original. No repeat for initial absence, ambiguity, denial or incomplete/failed reads, and no write retry. |
| Learner URL validation | Validate syntax locally; never probe or retry destination access. Revalidate changed input. Historical network failures do not block creation |
| Data Loader upload or initiation, POST, PATCH, DELETE, publish, reprocess, content upload, or content mutation | No automatic write retries; submit the approved artifact or request once |
| Authentication refresh after a write response is uncertain | Refresh may support reconciliation reads only; it must not replay the write |
| Bounded asynchronous polling | Repeat only documented status reads until terminal state or timeout; polling is not mutation retry |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval is absent, denied, stale, or scope-mismatched | Do not call POST, PATCH, DELETE, publish, reprocess, upload, or content mutation |
| A supported create or update is requested | Do not bypass core.data-loader or treat raw REST Describe as Data Loader registration evidence |
| Data Loader does not support an operation | Do not use Direct REST unless the task skill names the exact exception and the approved preview includes that route |
| UI activation is requested | Do not invoke the collection publish action; use the bounded separately approved Data Loader activation contract; no mutation fallback |
| Objective or Ideal Learner is supplied/generated | Do not invent mappings, truncate, silently drop supported text, accept unknown capability as unsupported, or map text into description, DFF, or child sections |
| Returned opaque link is absent | Do not construct an item hash, composite child URL, or guessed key |
| Target lookup or language evidence is absent | Do not infer a code from a user-facing meaning or label |
| A fingerprint exists | Do not describe it as ETag, If-Match, or atomic conditional-write protection |
| A write result is uncertain | Do not automatically retry it and do not continue the batch |
| An HCM list is resolved | Do not claim its identity proves a writable Learning Catalog association |
| Upsert metadata appears in Describe | Do not expose upsert as a user-facing operation in this release |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress. Automatically monitor every
30 seconds for at most 30 minutes unless stopped or submit-only was chosen.
Persist row checkpoints and resume the same receipt after timeout or interruption.
Stop means stop monitoring, not cancel Fusion. Never replay successful or
uncertain writes; complete independent readback and processing verification.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SPL.AUTHORIZE_EXECUTION | decision | 60 | execution_gate | approved->SPL.EVALUATE_RESULT;evidence_available->SPL.EVALUATE_RESULT;denied->SPL.HANDLE_ERROR;stale->SPL.HANDLE_ERROR;blocked->SPL.HANDLE_ERROR | SPL.ENFORCE_DESIGN | stop | A fresh validation-only result or exact immutable mutation preview reaches its final authorization gate |
| SPL.HANDLE_ERROR | step | 80 | error_handler | disclosed->SPL.RETURN_ISSUES | none | stop | Any validation, dependency, lookup, design, approval, execution, timeout, or verification condition is blocked or uncertain |
| SPL.RETURN_SUCCESS | terminal | 90 | terminal | none | SPL.EVALUATE_RESULT | stop | Every requested validation result or persisted effect is verified |
| SPL.RETURN_ISSUES | terminal | 100 | terminal | none | SPL.HANDLE_ERROR | stop | One or more blockers, failures, partial effects, or unknown outcomes require disclosure |

## Readiness evidence failures

A failed or incomplete role read, unknown custom-role inheritance, wrong principal,
wrong target or stale evidence is unverified, not proof of a missing grant. Report
missing only for an explicit denial or confirmed absent prerequisite. A successful
GET is read evidence only. Keep the exact affected scope and provider next action;
never grant security, change profiles, widen learner visibility or omit fields to
clear a blocker. See ../../references/preflight-contract.md.

Loader-access-only `assessed` is a disclosed compatibility outcome, not an error
or verified permission. It never overrides another blocker, an explicit denial,
or invalid supplied audit evidence; retain all exact-load approval gates.

For an explicitly null optional loader post-processing status, use only the original registration bound to the retained submission as described in [fixed execution](../references/fixed-execution.md#optional-loader-post-processing-stage). Unqualified absence remains pending; this exception does not qualify content or publication.

Multiple requested creates follow [batch creation](../references/batch-creation.md). Validate every item before one complete Core preview and one approval. Keep per-item import keys, generated identity recovery, content checks and results under the shared load receipt; never replay a partially successful batch.
