# Self-Paced Learning binary content readiness

Use this contract for a PDF, MP4, PPTX/PPSX, SCORM, cmi5 or AICC ZIP source.
URL content follows its separate source validation. A working URL path does not
establish binary attachment readiness.

## Required evidence

Before presenting a binary row as execution-ready, require:

1. The current target's exact `learningSelfPacedItems` registration, template
   and content component.
2. A private staged-file reference, content length and declared media type.
   Resolve support from current target metadata and the selected content type;
   do not maintain a guessed portable MIME allowlist.
3. A generated immutable artifact whose content row is bound to the intended
   parent and whose bytes match the approved fingerprint.
4. Accepted Data Loader initiation followed by bounded content-processing
   reconciliation.
5. Parent and content readback showing the intended content identity and final
   processing state.

Never persist binary bytes, Base64 bodies, credentials or signed download URLs
in the project. Stage the source and generated DAT in a private directory beneath the system temporary directory (`tempfile.gettempdir()`; `/tmp` is also supported), then
let Core Data Loader's live session capture the DAT in memory for approval.

## Failure isolation

Classify failures by stage: metadata/template mapping, artifact validation,
upload/initiation, asynchronous processing, or readback mismatch. Preserve the
row and safe process identifiers. Do not retry an upload, load or uncertain
processing request automatically, and do not silently replace the attachment
with a URL.

Digital Learning Migration or an endpoint HTTP 400 can explain runtime content
failure, but does not block Business Object registration, template generation,
read-only inspection or artifact planning. For a new format or target, label
remote processing `Unverified` until a representative row passes that format's
processing and readback. The Learning adapter now accepts the three-section
create and checks its local format, file, metadata and correlation contract.
New creates automatically use [deferred REST transfer](deferred-upload.md)
above 20,000,000 raw bytes; smaller files retain inline Base64. The transfer
helper has a 2 GB local guard, not a certified server limit. Target limits and approved
transfer geometry still apply. Historical large inline acceptance does not
permit bypassing the current size route.
