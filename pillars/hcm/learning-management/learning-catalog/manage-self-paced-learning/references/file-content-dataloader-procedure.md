For multiple requested items, follow [batch creation](batch-creation.md) for one approval and one combined Data Loader submission.

# Self-Paced uploaded files through Data Loader

Use this procedure for a requested PDF, MP4 video, PPTX/PPSX presentation, or
SCORM 1.2/2004, cmi5 or HACP ZIP. One SPL contributes three populated DAT rows: parent,
`content`, and `contentBinaries`. The source uses only populated fields in live-template order for ordinary
creates; other qualified sections stay empty. Retain full metadata as evidence,
not as a requirement to serialize every unused field. A private DAT may
group independently numbered SPL items into one Core Data Loader interactive
load. Generated-number creates support one combined import with independently tracked
member results under one submission and the version-7 numbering contract; other items need not wait for verification. PDF and a 71 MB MP4 have passed media processing and catalog readback on
the recorded test environment; the MP4 Data Loader request ended `Warning` despite creating the
attachment. Other formats are supported by the Learning adapter's local
preparation and target-aware checks. A SCORM item was also user-confirmed in
the UI. Every new file still requires live processing/readback. For new creates, files above 20,000,000 raw bytes automatically use the
[deferred REST transfer](deferred-upload.md) before metadata-only DAT creation.
At or below 20 MB, use inline Base64 DAT. Historical large inline receipts
remain evidence for reconciliation, not the route for new large files.

## Source contract and format selection

The 26D Learning content enums
separate the content format `ORA_ONLINE_COURSE` from online content types
`ORA_SCORM_12`, `ORA_SCORM_2004` and `ORA_CMI5`. The
media worker
processes `ORA_VIDEO` as video, and `ORA_ONLINE_COURSE`, `ORA_PDF` and `ORA_PPT`
through the online-course path. The
batch selection
uses `ORA_VIDEO_CONTENT_TYPE` for video and `ORA_OTH_CONT_TYPE` for the other
formats. These are **ESS Content Type values**, not `content.type` DAT values.
Confirm each exact `content.type` against the target's current lookup and live
registration; the recorded test environment lookup advertised the codes below, but enabled
status and successful uploads for non-PDF types were not established.

| Source file | Candidate `content.type` | ESS `submit.argument2` | Extra qualification |
| --- | --- | --- | --- |
| `.pdf` | `ORA_PDF` | `ORA_OTH_CONT_TYPE` | Observed complete in the recorded test environment. |
| `.mp4` | `ORA_VIDEO` | `ORA_VIDEO_CONTENT_TYPE` | Verify video MIME, codec and processing status on target. [Playback is optional](customer-execution-and-results.md#optional-video-playback). |
| `.pptx` or `.ppsx` | `ORA_PPT` | `ORA_OTH_CONT_TYPE` | Verify target accepts the exact presentation MIME and renders it. |
| SCORM 1.2 `.zip` | `ORA_SCORM_12` | `ORA_OTH_CONT_TYPE` | Validate package standard/manifest and learner progress/completion. |
| SCORM 2004 `.zip` | `ORA_SCORM_2004` | `ORA_OTH_CONT_TYPE` | Validate package edition/manifest and learner progress/completion. |
| HACP/AICC `.zip` | `ORA_HACP` | `ORA_OTH_CONT_TYPE` | Validate the AICC course files and launch resource. The upload uses the same ZIP attachment route; verify HACP processing and learner progress after ESS. |
| cmi5 `.zip` | `ORA_CMI5` | `ORA_OTH_CONT_TYPE` | Validate one `cmi5.xml`, its course/AU structure and launch references using [the cmi5 contract](cmi5-content.md). Preserve ZIP bytes; verify the final subtype, Active/P, publication and search after processing. |
| Legacy `.ppt` | `ORA_PPT` is a candidate only | `ORA_OTH_CONT_TYPE` if accepted | **Unverified upload support.** Do not submit until the target's source and a controlled import establish acceptance. |

The server's attachment size rule
recognizes video MIME, ZIP MIME, legacy PowerPoint MIME and OpenXML
presentation MIME. It gives video, ZIP and presentation files a configurable
upload limit (2 GiB if unset, capped at 10 GiB); other rich media, including
PDF, defaults to 1 GiB. This is a server maximum, not proof that a large
Base64 DAT can be prepared or transported through the registered Data Loader.
The upload message resource
lists PDF, PPTX, PPSX, MP4 and a ZIP of SCORM/AICC/CMI5 as supported file
types; it does not list legacy PPT. The size rule's PPT MIME branch does not
override that accepted-file list. File extensions, MIME, size, package
structure and enabled lookup codes must be confirmed on the target before a
final load preview. Do not infer MIME from the filename alone.

## Complete live-template headers and three-row import

### SCORM manifest detection compatibility

Use the same archive discovery in intake and explicit-format preparation.
Accept one `imsmanifest.xml` at ZIP root or in a nested content folder, matching
the filename without case sensitivity and reading its actual archive path.
Ignore `__MACOSX` trees, AppleDouble `._` entries and `.DS_Store` for format
discovery only. Preserve the original ZIP bytes, relative content paths, length
and SHA-256; do not extract, strip folders or repackage a supported nested course.
Case-distinct asset filenames remain distinct. Reject duplicate exact paths,
absolute/drive/traversal paths, symlinks and multiple real SCORM manifests before
reading a candidate. Never pick the first manifest or assume all candidates
describe the same course. This deliberately fails closed on ambiguous archives.

Absence of a SCORM manifest does not establish AICC. Only attempt that existing
route when AICC course files are present at root or in one uniquely identified
course folder, then enforce [AICC package validation](#aicc-package-validation).
One unambiguous `cmi5.xml` selects [cmi5 validation](cmi5-content.md), including
when nested or case-varied. Mixed cmi5/SCORM or cmi5/AICC packages block as
ambiguous regardless of ZIP order. Other ZIPs return `SPL-PACKAGE-FORMAT`, not an AICC
missing-file diagnosis. Malformed/missing manifests, ambiguous packages and unsafe
members return `SPL-PACKAGE-MANIFEST`, `SPL-PACKAGE-AMBIGUOUS` and
`SPL-PACKAGE-PATH`, respectively, all classified as input validation failures.

After private local staging, before transferring an upload or preparing DAT, run the shared file adapter's
`inspect_source` / package validation. SCORM 2004 needs the literal
`xsi:schemaLocation` attribute on the XML root `manifest` element (regardless
of the manifest's folder inside the ZIP), with `xsi` bound to
`http://www.w3.org/2001/XMLSchema-instance` and a value identifying `adlcp_v1p3`.
The declared `schemaversion` and detection hint must agree. Conflicting 1.2/2004
hints are ambiguous and block. SCORM 1.2 without a recognized hint remains
compatible with the inspected server's default parser. A recognized hint must
agree with the declared edition; `imscp_rootv1p1p2` identifies SCORM 1.2.

The inspected Fusion importer starts with a 1.2 parser and switches based on
this literal attribute, rather than the `schemaversion` text alone. Another
prefix for the same XML namespace does not satisfy that server check. This
upload-compatibility guard is not a full SCORM/XSD conformance validator and
does not fetch schema URLs. Fail before upload with `SPL-SCORM-DETECTION`, retain
the original file and any existing receipt, and ask for a corrected, validated
copy. Never silently edit a package, change its selected edition, or replay an
existing creation. A changed package needs fresh preparation and exact approval.
Keep post-processing subtype, exact-byte and publication verification unchanged.

Source: authenticated HCM Bronze CodeSearch review, 4 November 2026:
SAXContentImporter.handleManifestTag, lines 47–110
and ImportAMImpl.parseScormXML, lines 1484–1496.
Exact indexed-source/deployed-pod build correspondence remains unverified.
Nested-manifest handling is source-aligned with
ImportAMImpl.uploadToObjectStoreAndProcess, lines 935–991
and its content-directory adjustment. This source review and local validation
do not replace target upload, media-processing, publication or search readback.

### AICC package validation

Use the same `inspect_source` / `_check_package` adapter for intake and explicit
HACP preparation. Discover exactly one `.au` file, at ZIP root or in a nested
course folder, ignoring desktop metadata. Require the matching `.crs`, `.cst`
and `.des` beside it with the same basename, matching those definition filenames
without case sensitivity. Multiple AU files or case-colliding companion files
are ambiguous and block; never select the first course. Existing archive path,
duplicate-member and symlink checks still run before inspection.

The AU is a CSV table, not an INI section. Normalize header names without case
sensitivity and trim header whitespace. Require `System_ID`, `Command_Line`,
`File_Name` and `Core_Vendor` columns, at least one consistent-width record,
nonempty unique AU identifiers and nonempty launch references. Blank optional
field values remain permitted. Reject duplicate normalized headers and malformed
CSV as `SPL-PACKAGE-MANIFEST`, with an AU-specific diagnostic.

For an absolute HTTP(S) `File_Name`, validate URL syntax locally and retain the
original field and `Web_Launch` parameters unchanged. Do not require the remote
lesson in the ZIP, fetch its address or convert the request to an AICC URL create.
Reject unsupported schemes, credentials in the URL and malformed hosts/ports.
For a relative launch, resolve the decoded path from the actual AU folder and
require an exact, case-sensitive archive member. Query/fragment suffixes do not
identify the member. Absolute local paths, backslashes and parent traversal
(including percent-encoded traversal) block with `SPL-PACKAGE-PATH`.

Preserve the original ZIP bytes, length and SHA-256 throughout staging, DAT
preparation and readback; never flatten folders or rewrite definitions. These
are bounded package and launch checks, not a full CMI001 certification or a
runtime HACP test. They do not validate all CRS/DES/CST semantics. Malformed
packages must be corrected separately, not accepted by weakening validation.

Source basis: [AICC CMI012 packaging specification, sections 2–3](https://lms.technology/for/aicc/standards/cmi012v1.pdf)
permits a course root folder and remotely hosted content referenced by absolute
paths. [Oracle's AICC AU reference](https://docs.oracle.com/cd/B31104_02/books/Training/Training_AICCSiebAdm3.html)
documents the CSV fields and an external `File_Name`. These describe AICC
packaging, not proof of this Fusion target's acceptance of a particular package.
Current registration, lookup, approval, exact attachment, processing,
publication and specialist-search checks remain mandatory. Report live upload
and learner launch/progress/completion as unverified until independently tested;
do not count a local pass or historical AICC URL success as ZIP acceptance.

### Preparation steps

1. Resolve project/Run Book, environment, identity and privilege, one exact
   `learningSelfPacedItems` registration/template, all three included sections,
   the requested parent item type, CAP, instruction language and child
   correlation. Omit `learningItemNumber` on both parent and content when the
   user has not supplied or explicitly requested local generation of a number.
   Fusion generates it; `SelfPacedImportKey` correlates the parent/content rows.
   Verify the current deployed registration and import-key mapping. Omission does
   not require a source review or deployed/source build comparison.
   Historical numberless failures do not require a locally generated number
   or a separate successful test upload.
   Resolve the parent `learningItemType` independently of `content.type`; the
   source permits video, online-course, document and presentation parent types,
   but this test does not establish their mapping for every file.
2. Stage the original file privately in a private directory beneath the system temporary directory (`tempfile.gettempdir()`; `/tmp` is also supported), with no symlink or
   project/repository copy. For **every** file format supply `binary_reference`,
   `binary_length` (raw bytes), `binary_sha256`, exact `binary_mime`, a unique
   title, compatible parent `learningItemType`, and
   `learningItemSupportedLanguages` such as `en`. The adapter validates
   extension and file signature/package structure and rechecks SHA-256 just
   before preparation. Route by exact raw size: at most 20,000,000 bytes uses
   inline Base64; larger files require the [Core deferred transfer](deferred-upload.md)
   and a completed transfer receipt. The local transfer guard is 2,000,000,000 bytes;
   target limits and available readback memory still apply. For chunked transfer
   use [Redwood completion](redwood-chunked-upload.md): accepted reassembly,
   local source checks and an exact journal, without a full-file tracker GET
   before creation. No large inline
   fallback is allowed. `UploadedFileLength` is always the **raw byte count**.
   After a deferred receipt is bound, refresh request-bound readiness before
   DAT preparation. This technical handoff does not change accepted business values.

3. Build root `learningSelfPacedItems`, child `content`, and grandchild
   `contentBinaries` MERGE/POST rows in the target template's exact column
   order. The root carries the initialized `SelfPacedImportKey` and may omit
   `learningItemNumber`; it also carries title, parent type, requested
   status, visibility, CAP, instruction language and `RestAction`. The content
   row carries parent `learningItemNumber`, or the initialized shared
   `SelfPacedImportKey` when the request uses that qualified create mode, plus unique
   `SelfPacedContentImportKey`, the target-qualified `content.type`, applicable
   display/launch/provider values and `RestAction`. The binary row carries the
   **same** content import key, `DatatypeCode=FILE`, `FileName`,
   `UploadedFileContentType`, `UploadedFileLength`, applicable category and
   `RestAction`. Inline rows include Base64 `FileContents`. Deferred rows include
   `AsyncTrackerId`, `UploadedFileName`, `Title`, and
   `ContentRepositoryFileShared=false`; omit `FileContents` and `AttachedDocumentId`. Do not copy PDF display/provider
   choices into video, presentation, SCORM, cmi5 or HACP without their own source/target
   checks. The proven PDF field order and values are in the PDF diagnostic.
   Preserve every other registered section, including
   `relatedMaterialsBinaries` beneath `relatedMaterials`, as an empty METADATA
   header. Neither DAT shape uses `BlobFiles/` or `ClobFiles/` member.
4. For one or many approved item candidates, collect fresh request-bound
   Learning parent/child evidence for **each** row and run
   `../scripts/self_paced_binary_batch.py --project-root <project> --manifest <project manifest> --output-dir <new private temporary directory>`.
   The manifest is a JSON list of `requestPath`/`evidencePath` pairs. The
   builder groups root rows, content rows and binary rows in one private DAT,
   checks unique supplied item numbers or parent import keys and content import keys, and reports only the
   source path/count/classes. Keep the DAT out of `project/` and version control.
   Open it in Core Data Loader's **persistent** `--interactive-session` with the
   selected task context/name/sequence; follow its returned task rules and
   display its exact Markdown preview. Send `approve` to that same process only
   after the user's contextual approval. Core captures source rows and builds
   DAT/ZIP in memory; retired file-based preflight/preview is not an executor.
   Retain the accepted request ID and reconcile row counts/errors as requested.

## Common completion checks

### Pending ZIP subtype

The ZIP MIME mapping (`LearningContentAttachmentsUtil.java:391`)
initializes ZIP content as `ORA_UNKNOWN`. The
non-UI attachment rule (`DLAttachmentPostCreateRule.java:96`)
and pending-upload transition (`LearningContentAttachmentsUtil.java:204`)
leave a new bulk upload pending until the
online-course worker (`DigitalLearningRichMediaWorker.java:186`)
imports the package. This transient subtype is not a final SCORM result.

For upload reconciliation only, the declared reader may accept an approved
SCORM 1.2/2004, cmi5 or HACP ZIP when its exact online-course parent is Pending Upload
with draft N/published N, and its single content child is Unknown/New with
autoCommit Y. Exact parent/content/attachment identity, filename, MIME, category,
reported raw length must match the approved source before
the approved media job can proceed. Another state/type or mismatched metadata
remains blocked. No verification download is required. Final readback still requires the requested
SCORM/cmi5/HACP type, Active content with its format-specific commit mode and the requested parent publication state;
the transient ZIP allowance cannot settle an item or authorize indexing.

For the completed-tracker Draft route, the same temporary Unknown/New/Y child
is also accepted when the parent is Draft with draft Y/published N. This requires
the original accepted request and facts to remain submission-bound, an exact
target/principal/file-bound completed deferred-upload receipt whose tracker and
receipt fingerprint remain bound to the accepted file request, and reviewed lifecycle
evidence for `retains_draft` valid at the original submission validation time.
Recovery does not refresh that historical evidence. Independent attachment
metadata must match before any media job; no download/hash gate is added. This
allowance applies only to upload reconciliation; final subtype, Active content,
format-specific commit mode and requested Draft parent checks are unchanged.

### Final SCORM and AICC commit mode

For imported SCORM 1.2, SCORM 2004, cmi5 and AICC/HACP files, final verification requires
`status=ORA_ACTIVE` and `autoCommit=P`. The
attachment importer (`ImportAMImpl.java:258`)
sets `isContentV2=true` at line 271; its shared `saveRepositoryToDB` identifies
the SCORM subtype at lines 1455–1458 and sets `isAutoCommit=P` at line 1477.
The recorded test environment independently returned SCORM 2004/Active/P after job 137080 succeeded.
A November 2026 target run independently observed uploaded HACP content as
Active/P after the media job succeeded. This is an observed readback expectation,
not a submitted field or a guarantee of learner runtime tracking.
For cmi5, the inspected importer selects `ORA_CMI5` and the same `P` commit
mode; see [source provenance and target limits](cmi5-content.md#source-provenance-and-verification-limits).
PDF, MP4 and presentation verification retains Active/Y. This is a readback
expectation only: never patch these derived fields. Exact attachment metadata,
parent publication, successful processing and specialist search remain required.

### Terminal Warning and attachment reconciliation

For an uploaded source, especially at least 5 MB (5,000,000 raw bytes), a terminal Data Loader `Warning`
does not by itself prove that the file failed to upload. In the 71 MB MP4 case,
the loader reported 0/1 loaded, while the exact Self-Paced item, content and
71,753,110-byte attachment existed on the server. The reported 4,000-character
data-line truncation was for error reporting and stated that all data was
transferred; it was not evidence that the Base64 was cut off in transit.

After a terminal `Warning`, reconcile **each selected file row** using the
declared read-only Self-Paced reader. Resolve the exact item by its supplied
number or another qualified unique identity, follow the returned `content`
and `contentBinaries` links, and confirm the expected content type (or the exact
[pending ZIP subtype](#pending-zip-subtype) state) plus an
attachment with the source filename, MIME type and raw `UploadedFileLength`.
Retain its attached-document or UCM ID. A title match, another row's attachment,
or a loader aggregate count is insufficient. If the exact matching attachment
exists, record that row as **server-verified upload success** and continue to
the rich-media and OSCS steps covered by the combined load approval. Keep the Data Loader's raw
`Warning`, counts and diagnostics in the run record; neither ESS success nor
attachment existence alone proves playable content or catalog visibility.

If the matching attachment is absent, report upload unverified or failed,
preserve any partial parent/content state and server diagnostics, and stop that
row's item-specific post-processing. Exclude that row from the post-import
plan; a global job for other verified rows may still encounter eligible content
on the target. Do not replay the import automatically.
When the raw source file exceeds 100 MB (100,000,000 bytes), tell the user that
file size is the most likely cause of the missing upload. State that this is a
size hypothesis unless a specific server diagnostic establishes the cause;
include other concrete errors if present. Use the raw source size, not the
larger Base64 DAT length, for this threshold. A nonterminal or timed-out load
does not qualify for this Warning reconciliation.

Use the executable reconciliation path for any file size, including small PPTs:

1. Obtain fresh complete Core status and diagnostics for the accepted receipt.
   `self_paced_load_result.warning_candidate` permits reconciliation only for
   a terminal Warning on a single file create with successful transfer. It does
   not assert upload success or change the reported counts.
2. Call `self_paced_readback.collect(..., upload_only=True)` with fresh read
   authorization and, for generated numbering, current registration/query
   controls. It follows the exact parent/content/attachment links and retains
   attachment metadata without requiring Active content or downloading bytes.
3. `self_paced_readback.verify_warning_upload` validates that receipt-bound
   observation. Pass the observation as `upload_observation` to
   `self_paced_post_import.plan_submission` (CLI: `--upload-observation`). This
   enables the existing approved processing workflow even when counts are 0/1;
   it does not approve jobs or certify processing, playback or catalog search.
4. After required processing, refresh status and run normal full readback
   (`upload_only=False`), including exact attachment metadata and independent
   processing evidence. The final assessor can return VERIFIED while retaining
   `load: Warning` and `upload_reconciliation: server_verified_upload`.
5. Call `self_paced_session_runner.settle_attempt` with that exact receipt and
   verification inputs. It updates the monitor, attempt and generated-title
   claim for this item. Independent creates do not wait for this settlement.
   Do not leave only a separate completion summary, synthesize a Succeeded
   status, or manually clear the same-title replay guard.

Missing/mismatched attachments, stale or incomplete reads, ambiguous identities,
failed/nonterminal loads and unverified processing remain blocked. The Warning
exception applies to uploaded-file creation, not URL creation or updates.

5. Resolve the exact item by number, follow returned content and attachment
   links, verify the requested instruction language and type, and compare the
   attachment's reported raw byte count and metadata with the source. Do not
   download its bytes solely for verification unless the selected framework
   requires it or the user requests a byte-integrity diagnostic. Loader
   success alone does not prove playable content. For SCORM, validate the
   package's playable resources and completion tracking; for presentation,
   validate rendering after processing. Video playback is
   [optional and runs only on explicit request](customer-execution-and-results.md#optional-video-playback).
   Check the intended final item status instead of assuming `ORA_DRAFT` survives media
   processing: the PDF diagnostic became `ORA_ACTIVE` after ESS.
6. For the requested post-upload processing, run
   `../scripts/self_paced_post_import.py` with the current request, facts, accepted
   submission receipt, completed load, format and reviewed processing evidence.
   The plan binds the captured-input fingerprint. New creates request Active in
   the initial load and require Active/N/Y plus usable content after processing.
   Before a new load, preserve an explicitly requested Draft by selecting the
   verified deferred route and qualifying its lifecycle evidence. Reject inline
   Draft promises: the source-defined processing chain publishes the parent.
   Report a lifecycle mismatch if an already accepted Draft request became Active;
   never rewrite that request to make its result pass. See [file lifecycle](file-lifecycle.md).
   Retained older submissions keep their originally approved lifecycle rules. The archive-SHA interface is
   historical only (`--historical-archive`). It returns one
   [Process Learning Catalog Items](catalog-processing-ess.md) payload for each
   represented class: one for all video rows, one for all non-video rows. A
   mixed archive needs **two**, not one per item. Each uses
   `submit.argument1=ORA_BULK` and the class-specific `submit.argument2`.
   Under the retained combined-preview approval, automatically submit each through Core ESS once and verify its raw
   status and each item's parent/content/attachment. The job is a global scan;
   its success alone does not prove every item processed.
7. Then submit one [OSCS Learning item ingest](oscs-learningitem-ingest.md)
   for the archive with `submit.argument1=fa-hcm-learningitem` through Core
   ESS using the same retained approval. Ask only if omitted or changed. Poll its request ID, then verify every item in
   specialist catalog search with current filters/security. This reingests
   the index globally; it is not one request per item. The PDF observation
   followed a separate user-submitted ingest with incomplete attribution.

The source URLs above are from the 26D Code Search index. The target Bronze
index listed the ESS file path but did not expose its file view during the PDF
test. Reconfirm source/lookup and live registration on the target release
before submitting a new format or pod. The local binary gate is lifted, while
Fusion processing and search outcomes remain independently checked.
