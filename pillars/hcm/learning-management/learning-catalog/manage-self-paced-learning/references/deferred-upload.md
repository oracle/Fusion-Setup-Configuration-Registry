# Attachment transfer before large-file or Draft SPL creation

## Automatic routing

For every supported file create, retain publication intent first, then use the
raw byte count (decimal MB):

| Intent / source size | Route |
| --- | --- |
| Explicit final Draft, any supported size | Learning Common attachment transfer, completed receipt and route-specific Draft lifecycle evidence, then metadata-only DAT |
| Publish; at most 20,000,000 bytes | Inline Base64 `FileContents` in the normal DAT |
| Publish; more than 20,000,000 bytes | Learning Common chunked REST transfer, then metadata-only DAT |

This applies to PDF, MP4, PPTX/PPSX and SCORM 1.2/2004, cmi5 or HACP/AICC ZIP.
AICC, SCORM and cmi5 use the same ZIP transfer; their content types and subsequent
rich-media processing remain format-specific. Web links are unaffected.
Do not ask the user to choose a transfer route. Routing is automatic; external
transfer and Core load approval still follow their declared workflows.
Never fall back to embedding a large file or an explicit Draft file after a transfer failure.
Inline processing publishes the parent. See [file lifecycle](file-lifecycle.md).

`self_paced_deferred_upload.py` reports the preparation route using publication
intent and verified local size. Its receipt binder also accepts small files.
`self_paced_binary_contract.intent` retains its size/receipt-based representation
so independent readback of older accepted loads is unchanged. Before preparing
a new explicit Draft load, `require_file_creation_route` requires the completed
deferred receipt; a claimed `retains_draft` finding cannot authorize inline bytes.
Before a large transfer it returns `upload_required`; current child metadata
collection can qualify the fields with that status. `assess`, the DAT builder
and capture validation prevent creating the DAT until a completed receipt is bound.
Inspect a resolved, initialized request locally:

```sh
python3 pillars/hcm/learning-management/learning-catalog/scripts/self_paced_deferred_upload.py --request REQUEST.json
```

## Preparation and transfer

1. Retain normal project, Run Book, accepted defaults, Fusion-generated numbering,
   identity, privilege, CAP, language, source digest and package checks. Stage
   the file privately. Complete current parent readiness and child metadata
   checks; `upload_required` alone is expected before transfer, other failures
   block writes. Package validation reads ZIP directory/manifest information
   without loading the whole file into memory.
2. Through Core REST read current `/fscmRestApi/applcoreApi/v1/attachDocTracker/describe`
   and `/fscmRestApi/applcoreApi/v1/attachUpload/describe`; save as
   `tracker-describe.json` and `upload-describe.json` in a private metadata folder.
   Use `Accept: */*` for these Describe reads and validate the returned JSON.
   The deployed endpoints can reject `Accept: application/json` with HTTP 406.
   Refresh Core's SPL registration/template and REST Describe. Require registered,
   create-writable `contentBinaries.AsyncTrackerId`, `UploadedFileName`,
   `ContentRepositoryFileShared`, and `Title`. Missing target capability is a
   catalog mismatch, not permission to substitute another upload API.
3. Prepare the immutable transfer plan through the Learning Common helper:

   ```sh
   python3 pillars/hcm/learning-management/learning-management-common/scripts/attachment_upload.py --dry-run --file /private/tmp/STAGED_FILE --metadata-dir METADATA_DIR --completion-policy server_acknowledgement --plan NEW_PLAN.json
   ```

   Use `server_acknowledgement` for SPL attachment transfers under [the Redwood source trace](redwood-chunked-upload.md). This also applies to the qualified small whole-file route.
   The helper supports the listed extensions/MIME signatures; Learning owns the
   detailed PDF/presentation/SCORM/cmi5/AICC contract. Its local ceiling is
   2,000,000,000 bytes, not a certified server limit; target limits still apply.
   It streams source hashing and chunks. Retained download-verification plans also
   stream their verification downloads. Normal Learning item readback selects
   attachment metadata and does not download the file.
   For files at most 2 MiB, also qualify the current `POST /attachUpload`
   `uploadFile` multipart contract. The plan explicitly permits a whole-file
   transfer when the tracker returns both chunk fields as null. Its fields are
   `file` (binary), `filename`, `size`, `mimetype`, `tracker`, and `user`.
   The last two values come from the accepted tracker response. This route
   sends one file upload and completes on its acknowledgement, without chunk reassembly or a verification download.
   Do not infer this route from a partially populated or invalid chunk geometry.
4. Present target, file length/hash, tracker array, chunk fields, byte offsets,
   reassembly, and the plan's **server-selected chunk geometry** before approval.
   The initial request uses chunks of up to 2 MiB. A smaller file uses one
   chunk equal to its byte length. As VBCS does, execution uses returned
   `chunksize`/`chunkcount`, requiring positive integers, exact coverage and a
   maximum chunk size of 256 MiB. This bounded substitution is part of the
   approved plan, so valid server geometry does not need a second approval.
   Invalid geometry stops before sending chunks and retains the tracker.
   A small-file plan with the qualified whole-file contract also accepts both
   chunk fields being null. The preview must disclose this alternative operation.
   Historical plans without that contract still stop; they never silently switch
   upload endpoints under their original approval.
   Tracker creation uses the inspected UI raw array shape; preserve its
   discrepancy with the OpenAPI items wrapper and never silently try both.
5. Immediately after explicit approval of the separate REST transfer, execute
   once with the returned plan digest and a **new** durable checkpoint:

   ```sh
   python3 pillars/hcm/learning-management/learning-management-common/scripts/attachment_upload.py --plan PLAN.json --checkpoint NEW_RECEIPT.json --execute-approved-sha256 APPROVED_DIGEST
   ```

   Core owns OAuth, origin checks and transport. Journal every attempted write
   before dispatch. Never replay an existing checkpoint or retry an uncertain
   tracker/chunk/reassembly POST. No credentials, signed URLs or bytes belong
   in project records. Deferred creation uses tracker creation, chunk uploads,
   and reassembly; it does not need a separate `chunkify` operation.
6. Complete the transfer from the exact accepted tracker and upload journal,
   including every chunk and reassembly for a chunked transfer. The `server_acknowledgement` plan policy returns `upload_complete`
   with downloaded-byte verification explicitly not performed. Retain local
   file length/hash checks; do not issue the full-file tracker GET as a new
   pre-create gate. Deferred virus scanning may make that download unavailable.
   Existing immutable `download_sha256` plans retain their
   original execution behavior or may use local reconciliation; `--verify-only` never replays writes.

### Resume an accepted chunked transfer blocked on download

Use the local recovery in [Redwood completion](redwood-chunked-upload.md) to
produce a new receipt from an unchanged original plan/source and a complete
accepted journal:

```sh
python3 pillars/hcm/learning-management/learning-management-common/scripts/attachment_upload.py --plan ORIGINAL_PLAN.json --checkpoint ORIGINAL_RECEIPT.json --reconcile-upload --output-checkpoint NEW_RECEIPT.json
```

This performs no network call, preserves the original receipt and failed GET
history, and never treats uncertain chunk/reassembly writes as complete. Bind
the new receipt normally and refresh readiness before the exact load preview.

### Confirmed tracker-only small-file recovery

Live PDF and SCORM tests in the recorded test environment on 27 October 2026 returned both chunk
fields as null. Their original chunk-only plans stopped after tracker creation,
before any file bytes were sent. Current Describe declares the whole-file
multipart operation above. To continue a confirmed tracker-only receipt, prepare
a new immutable plan using `--prepare-continuation-from RECEIPT.json`,
`--original-plan ORIGINAL_PLAN.json`, `--metadata-dir CURRENT_METADATA_DIR`,
and a new `--plan` path. Obtain explicit approval for the changed operation.
Execute with a new checkpoint. This reuses the accepted tracker; it does not
repeat tracker creation, replay an attempted file upload, or reassemble chunks.
The original receipt is reserved for that continuation before the upload.
An uncertain file-upload result cannot use tracker-only recovery.

The resulting receipt records `transfer_method=single_file`, the qualified
multipart contract, null chunk geometry and exactly the accepted tracker-create
and file-upload steps. SPL receipt binding requires the same target, principal,
file identity and complete accepted journal. New SPL plans do not require downloaded bytes. Whole-file
support is locally qualified only up to 2 MiB; larger files keep chunked transfer.

## Metadata-only Data Loader handoff

Bind an `upload_complete` chunked receipt (or a retained `verified_upload`
receipt) to a new request file with:

```sh
python3 pillars/hcm/learning-management/learning-catalog/scripts/self_paced_deferred_upload.py --request REQUEST.json --bind-receipt RECEIPT.json --output-request NEW_REQUEST.json
```

The adapter checks target/principal, local file identity, tracker, geometry
and the complete accepted transfer journal. Chunked completion uses the explicit
Redwood policy; legacy verified-download evidence keeps its original meaning. It writes
`deferred_upload` technical evidence, preserving business values/import keys.
Refresh request-bound evidence after binding. Receipt changes invalidate capture
qualification. The legacy `experimental_deferred_upload` field, receipt source
label and `attachment_upload_poc.py` entry point remain compatible for recovery;
new runs use the ordinary names above. Both attachment entry points now live
in Learning Management Common; retained receipt source labels are unchanged.

Build the usual parent, content and contentBinaries MERGE/POST rows. The binary
row contains `AsyncTrackerId`, `DatatypeCode=FILE`, `FileName`, MIME,
**raw** `UploadedFileLength`, `CategoryName=MISC`, `UploadedFileName`, `Title`,
`ContentRepositoryFileShared=false` and the content import key. Omit
`FileContents` and `AttachedDocumentId`. Fusion creates the latter; the UI's
`BACKGROUND_DEFERRED_...` display key is not a server attachment ID. Describe
states that FileContents, if supplied, takes precedence over the tracker.

Keep Fusion numbering and parent/child custom keys, deployed template order,
normal private batch preparation, live Core capture/preview and separate load
approval. Include conditional media and OSCS jobs in the combined load preview.
A failed DAT never triggers another file upload automatically. Reconcile the
accepted transfer and load receipts before preparing any explicitly approved retry.

## Completion and recovery

Poll Data Loader and each required ESS request every 30 seconds, up to 30 minutes
per request. Tell the user they can stop. Preserve terminal Warning and use the
existing exact-attachment reconciliation before continuing. Verify the exact
parent/content/attachment metadata and reported raw length after media processing,
and check actual status and specialist catalog visibility. Do not request `FileContents` or follow an enclosure solely
for upload verification. Byte comparison is an explicit diagnostic only.

Use Learning Common `scripts/learning_ess_recent.py` with Core ESS transport for duplicate checks. A matching existing OSCS job may satisfy indexing:
confirm `submit.argument1=fa-hcm-learningitem`, that it runs after processing,
terminal success, and exact item search visibility. Individual status GET may
omit parameters; use Common's `recent_requests` with the Core ESS client and a bounded window with
`fields=requestId,state,requestParameters,submissionTime,completedTime` when
needed. Keep attribution: an existing job is not a submission by this run.
Do not treat an unknown index parameter as proven equivalence or overlap an
active ambiguous ingest. See [OSCS handling](oscs-learningitem-ingest.md).

Finish with `self_paced_session_runner.settle_attempt` under the accepted receipt,
so the attempt and generated-title guard settle normally.
[Video playback](customer-execution-and-results.md#optional-video-playback) is
optional and runs only on explicit user request. New creates default to
Active/published and require Active/N/Y plus usable content before completion.
Explicit Draft requires a completed deferred receipt
and current request-bound lifecycle evidence with `retains_draft` or
`not_required`; verify Draft/Y/N and usable content after processing.
