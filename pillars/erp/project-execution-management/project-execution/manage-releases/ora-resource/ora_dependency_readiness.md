# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and target | Resolve the project export destination and the intended Fusion target |
| 2 | Task-level export | Carry the exact task, mode and approved target into the owning workflow |
| 3 | Package verification | Use FileContent from the same cleanly completed process |
| 4 | Change baseline | Obtain a fresh, populated task export using the selected target and approved profile |
| 5 | Import context | Bind the selected Run Book task and the immutable FSM candidate to Data Loader |
| 6 | Submission recheck | After approval, confirm the reserved write window and recheck against a fresh, complete export before upload |
| 7 | Change readback | Once the import stops writing, verify the planned rows in a fresh export from the same target and approved profile |

## Authorized connection

1. Resolve the selected project, approved target and its Fusion profile before the handoff. Hold when the project or profile cannot be confirmed.
2. Use the owning workflows' managed authentication for export creation and retrieval, Loader preflight, submission, status and readback. Use the same approved profile throughout. If its properties path must be supplied explicitly, pass the same approved path through the owning workflows' `--properties` option. Record the non-secret profile reference with the task, target, receipts and approval evidence.
3. Follow the owning authentication workflow if sign-in is required. For approved submission, complete authorization only while the recheck evidence still applies and the reserved window still covers import completion. Cancel the waiting process if either condition ceases to hold. If the target or profile has changed, hold and obtain a fresh baseline, preflight and approval before submitting. If the outcome is uncertain, apply the [reconciliation rules](ora_error_handling.md#error-situations) before another attempt.

## Project evidence for a change

1. Use the selected project's [Project State Manager](../../../../../../core/project-mgmt/project-state-manager/SKILL.md) context and [Artifact Registry](../../../../../../core/project-mgmt/artifact-registry-manager/SKILL.md) references to locate the retained request, reserved write window, and export authorization. On a continuation, re-evaluate any previous pre-submission hold against these current rules.
2. Run `resolve_release_write_window` using the recorded write-window rules below. Reuse the applicable confirmation from before the baseline through import completion, including the approval wait and final recheck. Revalidate the record before the final export and again before upload.
3. Ask for one missing item at a time and wait for the reply. Ask for the reserved write window if needed, then for any outstanding export authorization. Skip each item already supported by applicable project evidence. On reply, retain applicable evidence and resume at the first unresolved item. Hold before starting the baseline until the window and export authorization are established. Hold before upload if the window ceases to apply.
4. Reuse explicit authorization for the exports when it covers this change request, project, target, task, approved profile and the applicable export phases. Otherwise obtain the remaining authorization under the owning Task Level Export workflow. Retain the approved phases and evidence references with the run through the owning project workflows. Authorization for the baseline and final recheck covers those two pre-submission data exports. The Data Loader import and post-import readback follow their owning workflows.

### Recorded write window

1. Match the recorded task-owner confirmation to the selected project, exact Manage Releases request and authorized target. A confirmation in a diagnostic referenced by the same request's retained run is usable when its `write_window.status` is `confirmed` and its recorded scope covers this load from baseline export through import completion. Resolve the request and target from the same record and run references. The diagnostic's overall status describes its original stage.
2. Reuse a confirmation expressed through import completion for the same continuing load. Apply any recorded dates or expiry. Check newer evidence for withdrawal, expiration, a completed or superseded load, a change to the approved request or target, or another event that ends the reservation. Hold on conflicting confirmation records. Revalidation means checking the retained scope and current evidence. A continuation, approval wait or `revalidate_before_submission` marker alone does not require a fresh confirmation.
3. When the window still applies, proceed to the first unresolved gate using the recorded confirmation. Ask the task owner only if the window is missing or no longer applies, and identify the reason before requesting a replacement.

### Change export scope

1. Use each fresh, unfiltered populated `PJT_MANAGE_RELEASES` export as the evidence for the release records visible in the selected enterprise. Verify the owning workflow's request and clean completion, project, task, target, approved profile, FileContent receipt and ZIP digest. Inspect the native package and its translation links before using it. Apply the zero-row rules below when inspection reports zero base rows.
2. Use the verified base Names and Numbers and relevant translated Names for the duplicate checks. A no-match result applies only within the verified export scope. Hold a dependent change for a filtered, template-only, incomplete, invalid or mismatched export. If the target, profile or other scope binding changes, re-establish the context and re-run preflight.
3. Apply the same checks to the distinct fresh export for the final recheck. Keep both receipts and digests bound to this request. The original export remains the before-state for comparison.

### Zero-row populated exports

1. Use a zero-row export for a create only when the owning Task Level Export receipt confirms an unfiltered populated request and clean completion for the same ProcessId as the downloaded FileContent. Verify the bound ZIP digest, native COMPLETED metadata, both CSV headers, and zero base and translation rows. Apply the Verified baseline reuse rule if the original receipt has no StatusCode. Hold for a template, warning, failed or incomplete process, missing FileContent, or a receipt or ZIP that cannot be verified.
2. Resolve the authenticated account from evidence provided by the owning workflows. Retain its non-secret identity and the task owner's confirmation, linked through the project's run evidence, that this account has Manage Releases task access and that the export covers the release records FSM can match for the requested create. Bind the confirmation to the project, Fusion target, task, approved profile and account. A fresh environment, configured username or profile path alone provides insufficient coverage evidence.
3. Hold before candidate preparation when the export account, access or coverage is unknown. Apply the same gate before upload if either the baseline or final recheck has zero rows. Require the same authenticated account for both exports and the authorized Loader submission, including after a sign-in or refresh. Hold before upload if the owning workflows cannot establish that identity. If a previously verified export for the same scope contained rows, resolve the discrepancy through the owning export workflow and retain evidence explaining the change before treating the empty result as a usable before-state.
4. A qualified zero-row export can support single or batch create. For update or assisted rename, report that the selected saved release could not be found in the verified export scope and stop before preparing a change.

### Verified baseline reuse

| When | Evidence required | Action |
| --- | --- | --- |
| The original baseline has a blank StatusCode or the owner reports (unknown) because no result status was returned | The owning Task Level Export invocation succeeded, recorded ProcessCompletedFlag as true and retrieved FileContent for the same ProcessId. The retained receipt matches the project, target, approved profile, task and unfiltered populated mode. The baseline still applies to this request under Change export scope. The local inspect command verifies the ZIP against the retained SHA-256, including native ProcessStatus COMPLETED and valid CSV and translation data. There is no warning, error or contradictory process evidence | Reuse the verified baseline without another status check or sign-in. Keep the observed completion flag and inspection result as evidence. Leave the unavailable export StatusCode unset |
| Completion evidence is missing or contradictory, the owner reports a warning or error, or the download, scope or inspection fails | The baseline is unresolved | Hold the dependent change and use the existing Task Level Export result or error workflow. Resolve the original process before considering a replacement |

This rule applies only to reuse of the original baseline. Obtain the distinct fresh submission recheck and the post-import readback through their existing workflows.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| RELEASE_EXPORT_CONTEXT | Project, target and approved profile | Yes | Every export | Verify | Selected project and its authorized Fusion target and profile | | Export content is scoped to the selected enterprise. The destination must resolve within the project's exports directory | Confirm the intended project, target, approved profile and export scope | Project, target, approved profile and export destination |
| RELEASE_EXPORT_HANDOFF | Task-level export workflow | Yes | Creating or resuming an export | Verify | Approved task context or matching existing process receipt | | The owning workflow performs export authorization and tracks the Fusion process | Confirm task access and the intended export operation with the owning workflow | Task, target, mode and ProcessId when assigned |
| RELEASE_EXPORT_RESULT | Completed task export | Yes | Checking a download | Verify | Result of the owning workflow for the bound project, target, task, mode and ProcessId | | The retained ZIP is the source for package and row-link checks | Confirm the original FileContent reference and recorded SHA-256. Continue the original process if pending. Resolve warnings or failed retrieval before verification | FileContent reference, ZIP SHA-256 and exact process status |
| RELEASE_WRITE_WINDOW | Reserved write window | Yes | Before the baseline and during continuation and submission recheck for an FSM create or update | Verify | Task-owner confirmation retained in the selected project's request and run evidence | resolve_release_write_window | The reservation protects the load through import completion | Reuse a current confirmation for this request. Request a replacement only when the applicable window cannot be established | Bound confirmation reference and applicable window |
| RELEASE_CHANGE_BASELINE | Completed populated export | Yes | Every candidate preparation and Task Hook validation | Verify | Task Level Export receipt, ZIP and SHA-256 for the unfiltered request in the same project, target, approved profile and task | | A recent verified snapshot establishes the native format and visible before-state | Verify the export scope and bind the receipt to the request | Verified scope, baseline ZIP and digest |
| RELEASE_ZERO_ROW_COVERAGE | Account, task access and FSM match scope | Yes | Before preparing a create from a zero-row populated baseline or submitting a create when either export has zero rows | Verify | Owning workflow evidence for the authenticated account and task-owner confirmation retained with the project run | | A valid header-only package proves its shape and observed row counts | Apply Zero-row populated exports and hold if any required evidence is missing or contradictory | Account, task access and coverage evidence references |
| RELEASE_CHANGE_CONTEXT | Active Run Book and selected task | Yes | Task-routed Loader preflight | Verify | Active project Run Book and persisted Manage Releases task context | | Data Loader and Task Hook identify the selected setup task and target | Resolve the existing task by PJT_MANAGE_RELEASES before the Loader handoff | Task context and sequence |
| RELEASE_SUBMISSION_CONTEXT | Reserved write window and fresh export | Yes | After import approval, before Data Loader submission | Verify | Reserved write window and authorization plus a distinct completed populated export receipt and SHA-256 for the same unfiltered task, project, target and approved profile | | The approved ZIP preserves an earlier state and FSM uses the release Name as its match key | Revalidate the window and hold submission if the window, verified export, current state or approved profile cannot be established | Approved archive digest, original baseline and distinct recheck export references, verified scope and write-window confirmation |
| RELEASE_CHANGE_READBACK | Import outcome and later populated export | Yes | Saved-state verification or batch reconciliation | Verify | Data Loader status and Task Level Export readback tied to the original change | | The import's acceptance marks submission, while the export captures persisted values | Resolve the existing request and obtain the fresh after-state ZIP once the import stops writing | Loader outcome, baseline and readback ZIPs with digests |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready for handoff | The request has valid local context and asks to create or resume an export | The owning export workflow performs its documented checks |
| Download ready | A cleanly completed process returned FileContent at the bound destination | Apply task-specific local package checks |
| Blocked | A required context, process binding or clean completed result is missing | Return the observed issue and safe next action |
| Baseline required | Valid change request needs a fresh populated export | Once the write window and authorization are established, hand off to the documented Task Level Export data workflow |
| Baseline ready | The fresh populated export is verified for the selected project, task, target and approved profile | Compare identities and prepare or validate the candidate |
| Recheck ready | Approved archive, original and fresh verified exports, current authorization and reserved window agree | Compare the approved rows before handing off for submission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.RELEASES.CHECK_READINESS | decision | 40 | resolve_dependency | handoff->PJT.RELEASES.READY_FOR_HANDOFF;download->PJT.RELEASES.VERIFY_PACKAGE;blocked->RETURN_ISSUES | PJT.RELEASES.VALIDATE_REQUEST | stop | Resolve readiness for the requested export stage using the dependency rules |
| PJT.RELEASES.RESOLVE_BASELINE | decision | 110 | resolve_dependency | ready->PJT.RELEASES.PLAN_CHANGE;required->PJT.RELEASES.NEED_BASELINE;blocked->RETURN_ISSUES | PJT.RELEASES.VALIDATE_CHANGE | stop | Resolve the fresh, cleanly completed unfiltered populated baseline in the verified context. Apply Verified baseline reuse before requesting status. Request the baseline when needed. For zero base rows apply Zero-row populated exports. Block an incomplete, mismatched or unqualified result |
