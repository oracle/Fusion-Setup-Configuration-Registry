# Qualified Event details and media

Use this Events-owned route for accepted Publisher, Instruction Language,
Training Supplier and Cover Art/Trailer answers. Core continues to own OAuth,
HTTP transport and the Event/activity Data Loader. No Core code is changed.

## Business references

`event_detail_references.qualify` checks current Event Describe and UCM loader
registration. Publisher values come from the consuming field's lookup route,
intersected with enabled/effective owner definitions. Instruction languages use
`naturalLanguagesLOV` with `EnabledLanguageFinder`, matching the Event layout.
The Event UI serializes selected language codes using a comma. Supplier choices
use the Learning Resources supplier reader and Active identities; the existing
Events resource preflight re-resolves the exact supplier number before load.

`event_workbook.qualify_policy_template` supplies these choices and mappings for
Excel. `event_intake.apply_policies` consumes the same mappings for a normalized
Event proposal. Unknown, inactive, ambiguous or changed selections remain
blockers. Omission leaves a field unspecified. Multiple language names/codes
are accepted; duplicate selections are rejected. Other reference fields are
single selections. Never submit display labels as identifiers.

For retained guided intake, call `event_detail_readiness.collect` with the live
schema, Describe, active reader and the intake directory. It checks previously
selected identities, maps accepted text/references, and prepares attachment
plans without uploading anything. Qualification is not load approval.

## Attachment intake and Draft sequencing

Ask for an **image attachment** for Cover Art and an **MP4 attachment** for Trailer,
or offer to leave either optional field unspecified. Retain the original file
inside the event intake directory. Do not generate a rendition link or put a
local path in a Fusion field. PNG, JPEG and GIF cover images and MP4 trailers
are accepted by this adapter; file signatures must match the extension. Its
25 MiB unchunked-upload limit is a local implementation limit, not a Fusion product limit.

Call `event_media.qualify_attachments` for guided or workbook rows with the
retained workspace and current Describe. Merge its result into
`qualified['event_media']` before validating rows or applying policies. The
result is keyed by field and reference, supporting distinct files in bulk rows.
`apply_policies` retains resulting `media_intent` outside `inputs.event` and
outside loader columns. A qualified plan permits Draft preparation, not a claim
that the image has been uploaded. Preserve media intent across Draft readback,
audience association and the activation request.

Sequence: approved Draft load with all activities → verified Draft/activity
readback → approved asset addition(s) → verified attachment bytes → private
audience association/readback → separately approved activation. Existing load
and audience gates remain in force. An asset failure leaves the Draft in place;
do not recreate the Event or replace a primary asset automatically.

## Explicit asset addition workflow

This is a declared separate stage, never a fallback for a failed Data Loader.
The UI uses these standard-scope, same-host attachment services:

- GET `/fscmRestApi/applcoreApi/v1/attachDocTracker/describe` and
  `/fscmRestApi/applcoreApi/v1/attachUpload/describe` qualify the live operations.
  Both require `Accept: application/vnd.oracle.openapi3+json`; the Events-only
  REST adapter supplies it for these two GETs. Ordinary ADF requests retain
  their existing headers. Generic `application/json` returns HTTP 406 here.
- POST `/fscmRestApi/applcoreApi/v1/attachDocTracker` with the raw JSON array
  `[{filename, size, mimetype}]` creates a tracker. This follows the inspected
  VBCS wire shape already used by Learning Common's `attachment_upload.py`.
  The OpenAPI `items` wrapper differs from that wire shape; never silently try
  both forms. Preview and dispatch use the same `tracker_payload` builder.
  Require one matching
  filename, a valid tracker ID and the current operator as returned username.
- POST `/fscmRestApi/applcoreApi/v1/attachUpload` sends multipart fields `file`,
  `filename`, `size`, `mimetype`, `tracker`, `user`. No chunking is implemented;
  a tracker requiring multiple chunks blocks file upload.
- GET `/fscmRestApi/applcoreApi/v1/attachUpload/{returnedTrackerId}` verifies
  the uploaded bytes against the approved size and SHA-256 before association.

It then associates one asset with the selected persisted **Draft** using:

`POST /hcmRestApi/resources/11.13.18.05/learningEvents/{owner-key}/child/assets`

The collection URI must be the exact `assets` child link returned by the parent
finder. previously observed target returns the Event number in that URI; do not substitute the
numeric learning item ID. `event_media.prepare` verifies fresh Event update
access using the existing Catalog access owner, CAP scope where needed, the
Draft identity, current nested asset/binary create metadata and file digest.
It refuses to replace an existing primary asset of the same type.

1. Build `req = event_media.request(context, event_number, plan)`. Bind the
   current principal, host, environment and Run Book; include CAP number for
   scoped access. Collect fresh identity/access evidence bound to this request
   through the existing Catalog identity owner, plus CAP evidence if required.
2. Use `event_media_reads.EventMediaReads` for Events reads plus the two exact service
   Describe routes above. Construct `EventMediaClient` and authenticate via
   unchanged Core **standard** OAuth before preparing the preview. Verify the
   same principal through the existing identity owner. No login occurs inside
   the asset POST.
3. `session = event_media.prepare(reads, req, workspace, evidence, cap=cap)`.
   Present `session.preview` with environment, Event number/title, operation,
   exact payload structure and file name, size, MIME type and SHA-256. Obtain
   explicit approval for this asset addition. Earlier “Create and activate”
   intent or Draft-load approval is not approval for this separate POST.
4. After that exact approval, call
   `event_media.approve(session, fingerprint(session.preview))`, then
   `execute(session, reads, client, journal=journal, save=atomic_save)` using
   the same in-memory session and an empty journal. Never reconstruct approval
   from persisted JSON. Persist the submission journal under the event workspace.
5. The preview includes tracker creation, multipart upload, download check and
   final association. Approval covers those exact stages for one file. Each
   POST is attempted once and its stage is journaled before sending.
   The final nested asset/binary POST contains `type`, `primary`
   and one `assetBinaries` object with `DatatypeCode=FILE`, `FileName`, `Title`,
   `UploadedFileContentType` and the returned `AsyncTrackerId`. Never send
   `FileContents` to a Learning Event asset, even if generic REST Describe or
   public attachment examples advertise it. No upsert, replacement or signed
   URL is used. Core owns OAuth and origin/TLS/redirect/proxy transport; Events
   owns the fixed routes and multipart encoding without changing Core.
6. It records tracker/file/association progress, then the returned asset ID. Readback
   follows owner links, locates the exact binary and downloads only its same-host
   `FileContents` enclosure. Both byte length and SHA-256 must match the approved
   file. Journals never contain file bytes, tokens or approval state.

Transport/HTTP/response uncertainty records `unknown` and prohibits replay.
Reconcile through GETs. A known asset ID with failed readback remains `uploaded`;
resume `event_media.verify(reads, req, journal)` and persist the verified receipt.
Use `event_media.reconcile` for a `submitting`/`unknown` journal without an asset
ID; it requires one matching primary asset and exact downloaded bytes. Missing
or ambiguous data never authorizes replay. A tracker or upload failure does not
authorize another tracker or upload. Preserve the tracker ID and stage for
read-only reconciliation; any revised attempt needs a new exact approval after
the earlier effects have been established.
Never issue another POST to repair an uncertain upload. An existing primary
asset needs a separate replacement workflow; this addition route does not
delete, deactivate or overwrite it.

Carry all plans and receipts onto activation. `event_activation.collect` calls
`event_media.require_verified` for retained media, requiring fresh exact byte
readback before status activation. Pending media cannot be silently dropped.

## Source and verification

The current Oracle HCM REST guide landing page was checked on 9 November 2026;
it identifies itself as last updated October 2026. The versionless current guide
documents [Create an asset](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningevents-learningeventsuniqid-child-assets-post.html),
including nested `assetBinaries`. Its generic `FileContents` example does not
prove that the Learning Event business validator accepts inline contents.
The [FileContents endpoint](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-learning-events-learning-content-assets-content-binaries-large-object-lob-attributes-filecontents.html)
documents attachment download. Live previously observed target Describe confirms writable fields
and collection creates, including `UploadedFileContentType`; retain the target
metadata when public prose and deployed metadata differ.

Deployed source: `oracle_hcm_learningadministrationUI` build
`2704.0.0-261030122906065-Integration-2704`, bundle SHA-256
`7be487bfa2c1f9130dbec50f7bb7baff07b48c25182e0ac81af88620ba67285c`.
Claw module `ui/self/applications/learning-catalog/flows/main/pages/edit-learning-event-page`,
method `updateFormPayloadWithAssets`, uses `ORA_COVERART`, `primary=Y` and nested
`assetBinaries`; `processDefinitionDetailsFormPayload` joins language codes with
commas. Cached deployment evidence is not proof that a live POST has succeeded.
Distinguish offline tests, live metadata/read qualification and live upload/readback.

previously observed target live finding, 9 November 2026: an approved inline asset request on
OLC579085 returned HTTP 400, `FileContents not allowed in payload`. Exact asset
readback returned zero rows; no replay occurred. The deployed service catalog
binds `attachDocTracker/createTracker` and `attachUpload/uploadFile` to the
paths above. Both live OpenAPI descriptions returned HTTP 200 and advertise
the tracker request/response, multipart fields and tracked download. This is
the basis for the corrected adapter; live success still requires an approved
tracked upload and both byte readbacks.

The subsequent approved tracked attempt on this fixture failed during tracker
registration with HTTP 400, `FND:::FND_ATT_ASYNC_REGISTRATION_ERR` / FND-2418.
No tracker ID was returned, and neither multipart upload nor asset association
was attempted. Keep the fixture's failure/journal and log correlation under
its project workspace. This is a live blocker, not a certified upload success;
do not infer the underlying cause or automatically repeat tracker creation.
Failure journals retain safe response ECID/request-ID headers and message codes
while excluding authorization, cookies, response bodies and attachment contents.

The approved raw-array attempt on 9 November 2026 succeeded in creating the
tracker, uploading and verifying staged bytes, and associating asset OLC579096.
GET-only reconciliation verified the original PNG length and SHA-256. Fusion
returned `primary=N` despite the requested Y; this is not full Cover Art success.
The readback adapter now accepts returned composite keys containing literal or
percent-encoded commas, while rejecting encoded separators/traversal and other
origins. `inspect_saved` reports content verification separately from primary
selection. `verify` and activation remain blocked unless primary is Y.

## Select the already-uploaded asset as primary

When bytes are verified but primary is N, use `prepare_primary` with a derived
`media_operation=select_primary` request and `media_selection_receipt` containing
the exact uploaded identity/digest. Collect fresh request-bound Event update
access/CAP evidence first. Preparation verifies the Draft, existing bytes,
current asset primary PATCH metadata and YES_NO owner value. It refuses a
competing primary; replacing one remains outside this route.

Present the exact returned asset-item URI, old N, new Y, Event/asset identifiers
and file digest. After separate approval of that preview, call `approve` and
`execute_primary` once with a new durable journal. It revalidates, PATCHes only
`{"primary":"Y"}` through Core transport, and verifies current metadata and
downloaded bytes. The exact preview includes `Effective-Of: RangeMode=UPDATE`
and `REST-Framework-Version: 9`. previously observed target rejected the first PATCH without the
date-effective header with HTTP 400 before any successful selection. Preserve
that rejection and reconcile the current asset before a new approved attempt.
The adapter never retries a rejected/uncertain PATCH automatically. It creates
no tracker, upload, asset, enrollment or activation.
On an uncertain PATCH, retain the journal and use GET-only `verify`; never replay.
Keep original creation/upload journals unchanged. Carry the final verified
receipt into the derived activation request.

previously observed target acceptance on 9 November 2026: the separately approved primary PATCH
with `Effective-Of: RangeMode=UPDATE` succeeded on OLC579096. Fresh independent
readback confirmed `primary=Y` and the exact original PNG length/SHA-256 on
Draft OLC579085. This qualifies this Cover Art fixture; it does not certify
MP4 Trailer processing, renditions, learner visibility or notifications.
