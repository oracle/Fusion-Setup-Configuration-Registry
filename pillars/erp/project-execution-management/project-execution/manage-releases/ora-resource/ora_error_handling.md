# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Unsupported or ambiguous intent | Describe the supported export and change operations and the stable saved Name required for an update |
| RELEASE_EXPORT_CONTEXT_INCOMPLETE | Identify the unresolved project, target, export mode, scope, catalog flag or access check. The project operator selects the intended project or scope. The Fusion administrator confirms task access |
| RELEASE_EXPORT_PROCESS_PENDING | Retain ProcessId and status. Report the elapsed wait and continue the original process through the documented result workflow when authorized |
| RELEASE_EXPORT_OUTCOME_UNKNOWN | Preserve the attempted target, mode, task and submission evidence. The export workflow owner reconciles the original submission before any new process |
| RELEASE_EXPORT_PROCESS_FAILED | Retain the observed Oracle status, warnings or process log and completed artifact references when available. The Fusion administrator or export workflow owner resolves failed access, service or download evidence |
| RELEASE_EXPORT_PACKAGE_INVALID | Identify the failed member, header, metadata field, receipt binding or invalid row positions. The export workflow owner checks the original download and confirmed target before any new export |
| RELEASE_EXPORT_TRANSLATION_INVALID | Identify the orphan, ambiguous parent or duplicate language pair by member and row positions. The Projects setup owner reviews the native snapshot before it can be verified |
| Invalid or conflicting change | Report the missing or invalid field, conflicting Name or Number, or unresolved current selector. Correct or clarify the request before creating an import candidate |
| Invalid batch | Identify the affected position in the requested list and any conflicting row or saved key. Ask for distinct Names. A case-only difference is accepted when the surrounding spaces are identical. Correct and revalidate the batch before preparing one import package |
| Unqualified language change | Hold the Description change and report the first applicable reason in this order. A source-language row is missing, the release uses multiple source languages, or a localized Description differs from the base Description. Review the affected translations before a new preflight |
| Import pending, failed or indeterminate | Preserve the existing Data Loader request and available process log. Reconcile actual saved state through the owning workflows before considering another submission |
| Field length exceeds the limit | Identify the field, limit and batch row when applicable. Hold before requesting a baseline or continuing candidate validation. If Fusion rejects a submitted value, use the process log to identify the field and reconcile saved state before preparing a corrected request |
| Zero-row export lacks coverage evidence | Report the observed zero row counts and which receipt, account, task access or scope evidence is missing or contradictory. Hold the create at baseline or before upload. Resolve the missing evidence through the owning workflow and the Projects setup owner |
| Approved Fusion profile unavailable or changed | Hold the dependent action and resolve the profile through the owning workflow. A changed approved binding requires a fresh baseline, preflight and approval. If a callback, expired write window or uncertain cancellation may have let the owning process continue, disclose the uncertain outcome and reconcile before another attempt. Keep credentials and authorization URLs out of diagnostics |
| Submission recheck blocked | Hold before upload if the approved archive, write window, fresh export or row comparison cannot be verified. On a mismatch invalidate the approval and restart preflight if the change is still needed |
| Readback differs | Report the observed field or language mismatch and withhold a verified change result. Preserve the receipt and both snapshots for reconciliation |
| Batch readback is incomplete | Keep the result pending. Report saved, missing and conflicting rows in request order. Retain the original import identifiers and readback digest for reconciliation |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation or catalog mismatch | Request, task identity, flag or native package is invalid | Correct the request or verify the original package source |
| Auth or authz, transport or environment, Fusion API, or approval blocker | The owning workflow reports a prerequisite or API failure | Follow the owning workflow's classified recovery |
| Process timeout or process failed | The original process is pending, failed or returned warnings | Resume the bound result or reconcile the recorded status and log |
| Artifact persistence | The export or result cannot be saved at the selected project destination | Retain the process binding and recover the original result at a valid new destination |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Incomplete or failed export | Task, target, mode, stage, observed status, ProcessId when available, elapsed wait on timeout, safe artifact references and next action |
| Package or translation validation failure | The check and affected member or row positions. Keep setup values in the export artifact and report only the required location and status |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.RELEASES.READY_FOR_HANDOFF | terminal | 70 | terminal | none | PJT.RELEASES.CHECK_READINESS | stop | Return verified local prerequisites to the owning export workflow for its creation or result path |
| PJT.RELEASES.VERIFIED | terminal | 75 | terminal | none | PJT.RELEASES.VERIFY_TRANSLATIONS | stop | Return verified package counts and the bound artifact reference |
| PJT.RELEASES.NEED_BASELINE | terminal | 140 | terminal | none | PJT.RELEASES.RESOLVE_BASELINE | stop | Return the eligible request and populated-export handoff to Task Level Export |
| PJT.RELEASES.ALREADY_MATCHES | terminal | 145 | terminal | none | PJT.RELEASES.PLAN_CHANGE | stop | Report the matching saved release and end the change |
| PJT.RELEASES.CONFIRM_UPDATE_TARGET | terminal | 146 | terminal | none | PJT.RELEASES.PLAN_CHANGE | stop | Present suggested saved Name and Number pairs and wait for explicit selection before preparing a candidate. When none are available request exact saved identifiers |
| PJT.RELEASES.CHANGE_READY | terminal | 150 | terminal | none | PJT.RELEASES.CHECK_CANDIDATE | stop | Return the verified local candidate or Task Hook findings to the owning Data Loader workflow |
| PJT.RELEASES.SUBMISSION_READY | terminal | 157 | terminal | none | PJT.RELEASES.CHECK_SUBMISSION | stop | Return the verified submission recheck for the unchanged approved archive to the owning Data Loader workflow |
| PJT.RELEASES.CHANGE_VERIFIED | terminal | 170 | terminal | none | PJT.RELEASES.CHECK_READBACK | stop | Return the verified saved release results and bound readback reference |
| PJT.RELEASES.BATCH_RECONCILIATION | terminal | 175 | terminal | none | PJT.RELEASES.CHECK_READBACK | stop | Return the pending batch with the saved, missing and conflicting rows in request order |
| RETURN_ISSUES | terminal | 180 | terminal | none | none | stop | Return the established causes and next actions. Mark checks that depend on missing evidence as not assessed |
