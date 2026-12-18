# Uploaded-file lifecycle by transfer route

## Creation contract

| Route | Requested outcome | Preparation and verification |
| --- | --- | --- |
| Web URL or AICC URL | Draft or Active | Existing URL contract; verify requested status and content. |
| Inline `FileContents` | Active | Processing can transition through Pending upload and Pending processing to Active. Require Active/N/Y and usable content. |
| Inline `FileContents` | Explicit final Draft | Unsupported by this route. Block before creating load rows or accepting a new session. Owner assertions cannot override the source-defined transition. |
| Verified deferred `AsyncTrackerId` | Draft or Active | Require exact receipt, target metadata, privileges and the ordinary load checks. Draft also needs current request-bound lifecycle evidence; verify the requested parent state and usable content after processing. |

For explicit Draft files, use the declared [deferred transfer](deferred-upload.md)
workflow even below the size threshold. The separate transfer approval and Core
load approval remain authoritative. No direct REST parent creation, automatic
activation, deactivation or replay is introduced. If deferred capability cannot
be qualified, report a blocker and retain Draft intent. A change to publication
requires the user's changed business choice and a new exact load preview.

Initial Draft is not necessarily final Draft. Retained requests without a final
status promise keep their earlier contract. Retained requests with an explicit
Draft promise must still fail lifecycle verification when the actual parent is
Active. Do not alter accepted requests, receipts, proof or historical results.

## Application source basis

Read on 2026-10-27 through ADEHub at the exact label
`FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64_261018.0630.S`. Paths below are relative to
`fusionapps/hcm/components/hcmLearn/common/model/src/oracle/apps/hcm/learn/common/model/`.
Revision names are on branch `st_fusionapps_pt-v2mibhcmbronze`.

| Source | Revision / lines | Behavior |
| --- | --- | --- |
| `items/simplecourse/rules/process/DLAttachmentPostCreateRule.java` | 17 / 78–104 | Completed document tracker or attachment UI upload uses the handler. Otherwise, without a request tracker and change request, calls `moveContentToNewAndDLToPendingUpload`. |
| `util/LearningContentAttachmentsUtil.java` | 21 / 204–234 | Moves content to New; changes a non-Inactive parent, including Draft, to Pending upload. |
| `items/simplecourse/content/processing/util/LearningContentProcessingUtil.java` | 15 / 377–402 | Changes Pending upload to Pending processing. |
| `items/simplecourse/content/processing/util/LearningContentStatusesUpdateUtil.java` | 11 / 174–219 | Changes a Pending processing digital-learning parent to Active. Does not change a parent that remains Draft in this branch. |
| `items/simplecourse/rules/handlers/DLAttachmentPostCreateHandler.java` | 3 / 15–39 | Calls `moveContentToNew`, without the parent Pending upload transition. |

These branches explain why inline PDF/SCORM processing became Active and why a
previous deferred video could retain Draft. They do not certify all formats,
providers, tenant configurations or future releases. Current target qualification
and independent readback remain required. This is source alignment, not a change
to Fusion code or a claim that playback/SCORM completion testing has passed.
