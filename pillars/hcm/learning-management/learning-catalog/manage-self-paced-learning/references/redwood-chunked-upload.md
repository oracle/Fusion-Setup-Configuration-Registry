# Redwood chunked-upload completion

The SPL chunked-upload route completes after the tracker, every chunk and
reassembly have been acknowledged. Do not download the complete tracker file
or require a remote SHA-256 comparison before preparing the Learning item.
Keep local source length/SHA-256 checks, exact target/principal/file binding,
server-selected chunk geometry, the complete journal and no automatic write
replay. This transfer result does not establish publication, processing,
playback or the later item/attachment metadata readback.

## Source trace

Claw source inspection on 2026-11-17 (America/Los_Angeles) captured
`learning-administration-ui` commit
`d177e5f8903a535d41351d108363d7da09239b8f`, plus the main comparison commit
`a3ac19e4037e8e1be54fc948f3fbc7cdda515c88`. The create-page template selects
`oj-sp-attachments`, `BACKGROUND_DEFERRED`, chunk upload/reassembly and an
attachment-completion listener. Its JSON imports `oj-sp/attachments/loader`;
`settings/base-application-config.json` supplies the `oj-sp` CDN prefix.

The referenced [Oracle attachment component, 2510.0.3](https://static.oracle.com/cdn/spectra-ui/oj-sp/2510.0.3/attachments/loader.js)
was read and statically parsed without executing downloaded code:

- `BackgroundUploadManager.handleChunkReassemble` emits `uploadComplete` after
  a successful reassembly response. The completion path does not fetch the
  complete file or calculate SHA-256.
- `AttachmentWorker.txt` posts reassembly and emits its result. Its deferred
  virus-scan comment explicitly says the attachment cannot be downloaded at
  that point and the download link appears after a subsequent refresh.
- The attachment view model updates upload progress and writes `AsyncTrackerId`,
  `UploadedFileName` and `ContentRepositoryFileShared` into the deferred payload.
  `downloadAttachment` is a separate download action.
- Learning's `onContentAttachmentUploadCompletionChain.js` enables creation.
  `constructPostPayload` includes the deferred attachment payload, and
  `createDigitalLearningChain.js` submits the Learning item without an
  intervening complete-file download/hash gate.

These are version-qualified source observations. Exact correspondence to the
target's deployed client build was not established; no live UI upload was
performed for this review. A deferred scan is not evidence of a completed scan,
and this trace does not identify the cause of a particular HTTP 500.

## Plan, receipt and recovery

For a new SPL attachment transfer, prepare the Common helper plan with
`--completion-policy server_acknowledgement`. The policy is part of the immutable approved
plan. It returns `status: upload_complete`,
`completion_basis: accepted_upload_journal`, and
`download_verification: {required: false, verified: false}`. Never manufacture
`verified_download` or call this a successful downloaded-byte comparison.
Other callers and retained download-verification plans keep their existing
`download_sha256` behavior. New SPL whole-file plans also use server acknowledgement.

An old chunked receipt blocked only on tracker download may continue without
re-uploading. After this source-backed policy is selected, run Common's local
`--reconcile-upload --plan ORIGINAL_PLAN --checkpoint ORIGINAL_RECEIPT
--output-checkpoint NEW_RECEIPT`. It requires unchanged local bytes and the exact
accepted tracker/chunk/reassembly journal. It preserves the original receipt
and failed GET history and writes a new, attributable completion receipt; it
performs no network operation. An incomplete, uncertain or failed write cannot
use this recovery. Bind the new receipt through the ordinary SPL adapter,
refresh request-bound readiness and obtain the normal exact Data Loader/ESS
approval before creating the item.

## Completion without verification downloads

The active Core Data Loader workflow requires captured-input validation, an exact
load preview/approval and receipt-bound status/diagnostics. It does not require
downloading a Learning attachment to compare its bytes. Do not introduce a
Learning-only verification download before or after creation unless the selected
framework contract explicitly requires it or the user requests a byte-integrity
diagnostic. Required framework template and diagnostic-log retrieval remains
separate from attachment verification.

Ordinary final and Warning reconciliation reads select attachment metadata:
independent parent/content/attachment identity, filename, MIME, category, datatype
and reported raw length. Keep final content subtype, Active state, publication,
processing and indexing checks. [Video playback is optional](customer-execution-and-results.md#optional-video-playback)
and does not gate completion. A pending ZIP can qualify
for processing from exact metadata in its narrowly allowed transient state;
final verification still requires its imported subtype and commit mode.
Record `download_verification: {required: false, verified: false}` and do not
claim a remote digest comparison. The reader's explicit `verify_download=True`
is available for a requested diagnostic; it is never an automatic prerequisite.
