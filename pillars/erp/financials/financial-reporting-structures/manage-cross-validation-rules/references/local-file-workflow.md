# Cross-validation rule local files

Run [cvr_local.py](../scripts/cvr_local.py) with Python 3.10 or later. Provide input on standard input and read the JSON result. Pass customer bytes through a local stream or an approved existing file handle. Keep them out of command arguments and terminal transcripts. This helper performs local I/O and has no Fusion connection.

## Native file preparation

| Operation | Standard input | Destination |
| --- | --- | --- |
| `generate --project-id <id>` | JSON array of headerless 14-string rows constructed by the task | Existing selected project's artifacts folder |
| `wrap --project-id <id>` | Original bytes of the supplied native CSV | Existing selected project's artifacts folder |

Both operations return the canonical task filenames inside a new run directory under the task's artifact path. The ZIP has one root member with the exact CSV bytes. The structural input check for generated records leaves Fusion data validation to FBDI. For a requested import, use the returned ZIP for file-based Data Loader preflight.

### File creation boundary

Use the active project's ID from project context, or use the host-provided absolute delivery directory for a standalone workbook request. Choose a user-managed directory with permissions appropriate for its contents. Standalone delivery roots must be outside the checkout. Project roots must already exist, and the helper derives the task path from the repository. Paths embedded in input, filenames from download headers and arbitrary output filenames are ignored.

The helper checks directory components, pins each Windows directory without delete sharing, and uses no-follow directory descriptors and identity checks on POSIX. It claims a fresh run folder, then creates each fixed name exclusively. A collision, link, reparse point, unsupported filesystem or I/O failure stops publication. Existing files are preserved. If a write fails midway, the helper returns no artifact paths. Keep an interrupted run isolated and use a fresh run for any retry. Register completed project artifacts using the existing project workflow.

## File-based Data Loader handoff

Use the [Data Loader contract](../../../../../../core/data-loader/SKILL.md#task-hook-routing) and the [Task Hook preview lifecycle](../../../../../../core/data-loader/task-hook/SKILL.md#data-loader-preview-lifecycle) from `26.10.main`. Both supplied-file and natural-language imports follow this sequence.

1. Retain the selected project, active Run Book, environment, task context and sequence. Pass the native ZIP to Data Loader with `--task-routed --preflight-envelope-output <new-internal-preflight-path>` and the selected environment and Run Book settings. Create a fresh private run directory under the approved project artifacts root. Verify containment and reject linked directories or existing envelope files. The preflight invocation has no upload authorization flag. Its approval-required exit can be nonzero. Continue only when Data Loader produced a usable preflight envelope for the current run with `sourceType: FBDI`, an immutable archive path and `archiveSha256`. Let Data Loader resolve the registered object and adapter instead of hardcoding either.
2. In the governed Data Loader workflow, invoke Task Hook `data-load` with the selected context, exact task name and sequence. Confirm the plan is ready for `GL_MANAGE_CROSS-VALIDATION_RULES`. Execute its handoff gate for the preflight artifact and the selected context. Confirm that the resolved Run Book server and any configured preflight Run Book ID agree with the selected project binding. A failed check blocks preview. Retain one ordered result per planned resource and record that FBDI owns business-data validation.
3. Use Task Hook `build-data-load-preview --input-stdin` with `taskContextPath`, `taskName`, `sequence`, the ordered `ruleResults`, and `finalData.archiveSha256` from the preflight. Retain the preview internally. Present the release Data Loader approval report only after Task Hook validation. Apply the release's same-request auto-approval rules only for the exact load when explicitly requested. Otherwise wait for a later contextual approval.
4. Once authorized, use `approve-data-load-preview`, then `verify-approved-data-load-archive --archive <retained-zip>`, with the retained preview and approval through standard input as defined by Task Hook. Persist the returned `taskValidationEnvelope` unchanged at a fresh private path. Pass both envelopes to the release Data Loader CLI as `--approved-preflight-envelope <preflight-path> --task-validation-envelope <verified-task-envelope> --approve-upload` with the same environment and Run Book settings. The approved invocation takes its source and route from the preflight envelope.
5. Preserve the exact approved ZIP. A missing or changed artifact, changed environment or Run Book binding, or invalid envelope stops submission and requires fresh preflight and approval. Use Data Loader's initiation report and subsequent on-request status procedure.

## Workbook retrieval and fallback

1. Discover official links using the [template guidance](../ora-resource/ora_input_validation.md#find-and-deliver-the-official-xlsm). Call `workbook-next` with a JSON object whose optional keys are `latest`, `fallback`, and `attempted`. The first two are the exact discovered workbook URLs or null. The third is the list of unsuccessful candidate URLs. Pass only links verified from the official topic. Record rejected links separately and leave that candidate null.
2. When the result is `retrieve`, use the public retrieval tool to obtain the bytes. At every redirect, require HTTPS on an official Oracle documentation or download host. Use a tool that enforces this boundary, or return the official link with the retrieval limitation. Do not forward Fusion credentials. Keep the discovered release, topic and retrieval outcome for disclosure.
3. Pass a retrieved file's bytes to `save-workbook --workbook-url <verified-final-url>` with either `--project-id <id>` or `--delivery-root <host-approved-directory>`. This checks the bounded archive, required sheet and workbook type without running macros. The command publishes an unchanged copy using the fixed XLSM name and returns its path. Report the copy as delivered only after successful publication.
4. For HTTP failure, timeout, unavailable bytes or an invalid workbook (`input_validation`), add that candidate URL to `attempted` and call `workbook-next` again with the verified fallback link if available. Include any failed final URL that qualifies as an official workbook URL so an identical fallback is skipped. For `artifact_persistence`, resolve the destination before trying to save the already verified bytes in a fresh run.
5. When the result is `unavailable`, report which stage failed and use the [workbook-unavailable preparation options](../ora-resource/ora_input_validation.md#when-the-official-workbook-is-unavailable). Native CSV and ZIP preparation remains available.

## Failed-import report diagnosis

Pass the exact selected application-job report bytes to `diagnose-csv`, regardless of its filename. The helper locates a CSV header with one explicit diagnostic column and a recognized business or request field. It reports unique diagnostic texts and their one-based **report record** numbers. It uses a CSV reader to preserve quoting and multiline fields, groups repeats, and counts each affected record once. It does not output business columns.

Use the result as private working evidence. Redact sensitive diagnostic values before sharing and present the task's required error table and corrective guidance. If the helper reports `needs_review`, including when column alignment is ambiguous, follow [output report error analysis](../ora-resource/ora_error_handling.md#output-report-error-analysis). Preserve uncertain counts as unknown. Do not use the helper to decide import success or infer the live state from a local attachment.
