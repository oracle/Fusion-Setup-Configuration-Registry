# Process Learning Catalog Items after a file import

This is the post-upload processing route for an approved Self-Paced file
archive. Submit once per represented video/non-video class, regardless of the
number of items in that archive. A mixed archive needs two requests because
the worker filters video and non-video separately. It does not change
background-processing settings or create a recurring ESS schedule.

## Source contract

In the 26D Fusion code index, the ESS
`DigitalLearningRichMediaJob.xml`
defines job `DigitalLearningRichMediaJob`, package
`/oracle/apps/ess/hcm/engagement/videoshare`, effective application
`EarHcmEss`, and product `PER`. Its display-name key resolves to Process
Learning Catalog Items in
`HcmEngmtCoreEssBundle.xlf`.
The `job program`
maps Execution Type to string parameter `submit.argument1` and Content Type
to string parameter `submit.argument2`.

For a non-UI/Data Loader attachment, the
`attachment create rule`
defaults UploadSource to `ORA_BULK`. The
`parameter VO`
uses the upload-source and content-type lookup codes. The
`batch worker`
selects `ORA_VIDEO_CONTENT_TYPE` for video and `ORA_OTH_CONT_TYPE` for
non-video. The upload-status selection
includes `ORA_VIDEO`, `ORA_ONLINE_COURSE`, `ORA_PDF`, and `ORA_PPT`; the
content enums
classify SCORM 1.2 and 2004 as online content types.
The rich-media VO
selects upload-success or reprocess records across the matching source and
content type. The child worker
processes video separately; online courses, PDFs and presentations use
`importFromAttachments`.

For an MP4 video use `submit.argument2=ORA_VIDEO_CONTENT_TYPE`. For a PDF,
presentation, cmi5 or SCORM package use `submit.argument2=ORA_OTH_CONT_TYPE`.
`submit.argument1=ORA_BULK` identifies the non-UI/Data Loader upload in both
cases. These ESS values are not `content.type` DAT values. The one-time Core
ESS payload for the **tested PDF** was:

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/DigitalLearningRichMediaJob",
  "application": "EarHcmEss",
  "requestParameters": [
    {"name": "submit.argument1", "paramType": "STRING", "value": "ORA_BULK"},
    {"name": "submit.argument2", "paramType": "STRING", "value": "ORA_OTH_CONT_TYPE"}
  ]
}
```

## Preflight and execution

Confirm the exact target, active project and Run Book, an accepted import or
server-verified uploaded-file `Warning` under the
[file-content procedure](file-content-dataloader-procedure.md#terminal-warning-and-attachment-reconciliation),
current parent/content state and attachment, authorized ESS identity, and no
known active duplicate request. Treat the source contract as a candidate for
the target until its deployed job metadata is confirmed; record any unresolved
version difference. A one-time request needs no recurring schedule. If current
background settings cannot be read through a declared route, mark them
unverified; the user's explicit one-time processing request can still proceed.

Build the exact per-archive plan with `self_paced_post_import.plan`, show the
environment, both parameters and global scan scope for each represented
class in the combined load preview under the [Learning approval policy](../../../learning-management-common/references/ess-follow-up-approval.md). Reuse that exact consent automatically after verified upload; ask only if the job was omitted or changed. The job
is not item-specific: it can process all eligible pending `ORA_BULK` rich media
of that video/non-video class on the target. Submit each represented class once
through `core.fusion-api.ess-job-submitter` with a validated
`approved_submission` envelope. Do not retry an uncertain submission. Poll the
returned request ID, retain status and ProcessLog when available, and read back
the particular Self-Paced parent, content and attachment before declaring completion.
An ESS `SUCCEEDED` state alone does not prove that this item was processed.
After both class requests finish for a mixed archive (one for a homogeneous
archive), automatically submit the previously approved
[OSCS Learning item ingest](oscs-learningitem-ingest.md) for the archive.
