# Error Handling

## Error Situations

Search and reuse failures stop before creation defaults, package preparation and Data Loader handoff. Persist the stage, failure class, environment, criteria, selected identity when available, redacted evidence references, status and recommended action in the existing project blueprint and skill-run outputs. Preserve known candidates and choices for focused continuation; do not create a parallel workflow store or store sensitive payloads.

| Search or Reuse Situation | Failure Class and Next Action |
|---|---|
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Insufficient meaningful search input or unresolved suitability detail | Input validation: ask one focused question and retain the current evidence; no create-only intake |
| Reuse/create choice or candidate selection is pending | Input validation: show candidates, differences and unknowns; await a specific choice |
| Selected saved behavior conflicts with a requirement | Input validation: disclose the conflict and offer another candidate or creation; never modify the selected set to make it fit |
| Export evidence is incomplete, stale, unjoinable, unreadable or identity is ambiguous | Input validation or artifact persistence as applicable: stop and obtain complete current evidence through the declared export workflow; never report no candidates |
| Read-only export fails or its route is unavailable | Preserve the actual catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout, process failed, artifact persistence or approval blocker from the owning workflow. Follow its retry and timeout policy; do not duplicate a pending export, substitute direct REST/browser calls, or turn failure into no match. On timeout retain environment, task, ProcessId, last status, elapsed wait and next-check path; persist ProcessLog when available |
| Create new uses an existing saved name | Input validation: preserve Create new and require a distinct confirmed name before preparation; do not silently reuse, edit or overwrite |
| Delete or another unsupported operation is requested | Approval blocker: no declared execution route; stop without substituting the create/edit import workflow |

| Situation | What Should Happen |
|---|---|
| Time Profile usage request fails or evidence is incomplete, malformed or identity-mismatched | Stop the update before approval and import. Classify input validation, auth/authz, transport/environment or Fusion API according to the actual cause. Retain sanitized diagnostics and next action; never report no usage from missing or partial results. |
| Current date or review binding changed | Invalidate previous approval; refresh the current-effective-date usage lookup and disclose the changed review before fresh provider confirmation. |
| Current usage or impact review is missing before provider approval | Stop provider handoff as approval blocker; complete the usage check and combined review. |
| Explicit provider confirmation is absent, refused or pending | Do not upload or import. Retain the review in the existing Core Data Loader approval process; do not introduce a second task-local confirmation. |
| User omitted Processing Sequence | Do not treat this as missing user input. Compute the required package values under ora_defaulting_rules.md before final validation; never ask the user to calculate them. |
| Processing Sequence remains missing, nonnumeric, duplicated or inconsistent after computation | Stop before package validation and Core Data Loader handoff as input validation failure. Recompute from verified row order while preserving unchanged exported rows; if order is ambiguous, ask which row order is intended, not for numeric sequence values. |
| Questionnaire is missing or invalid | Stop before package preparation and retain the request. After a complete zero-match lookup, offer WTM-owned existing-reference suggestions first. Route only requested creation/correction to hcm.hcm-tool.questionnaire with its own gates. Resume only under the WTM-owned resolve_questionnaire_lov after verified target resolution. |
| Questionnaire evidence is ambiguous, unavailable, failed, stale, or lacks required eligibility or CSV mapping fields | Stop before package preparation and Core Data Loader handoff. Report input validation for ambiguous or incomplete evidence, auth/authz for access failures, or transport/environment or Fusion API for the actual lookup failure. Do not convert a failed/incomplete WTM lookup into a missing Questionnaire or bypass the shared core client. |
| Fresh same-task export cannot be obtained or validated | Stop before package preparation and preserve the redacted validation evidence. |
| FSM evidence does not prove the import route | Stop and rebuild only after the route is documented by a fresh export. |
| An update ZIP includes another set, omits an existing child row without an approved removal, or changes an existing child outside scope | Stop before Core Data Loader handoff and rebuild the ZIP with the selected parent and complete reconciled child collection. |
| Core Data Loader reports a missing or stale preview or approval | Return the exact validated ZIP to Core Data Loader; do not create a task-local preview or approval prompt. |
| A populated attestation row has a blank or invalid Display Level | Stop before Core Data Loader handoff; require Day, Detail, or Time Card after the authored input normalization. Explicit Day, Detail and Time Card/TimeCard selections map to DAY, DETAIL and TIMECARD respectively even without export examples; do not treat absent corroboration as invalid input. Reject multiple choices and preserve unrelated saved rows. |
| Complete Business Summary is missing, incomplete, or includes technical or unverified content | Stop before Core Data Loader handoff and regenerate the business-only summary from verified structured values. |
| Validated ZIP link is missing or displayed before the summary and defaults | Stop before Core Data Loader handoff; show the Complete Business Summary, Defaults Applied, then the direct validated ZIP link. |
| Import fails, partially succeeds, times out, or is uncertain | Preserve redacted diagnostics, reconcile current state through the documented read or fresh-export path, and stop. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required export, ZIP shape, keys, or approved row scope is absent or invalid | Correct the source evidence or rebuild; do not submit. |
| Catalog mismatch | The effective catalog remains UNKNOWN or conflicts with package evidence | Record the mismatch and stop pending confirmed routing guidance. |
| Approval blocker | Core Data Loader reports that its preview or approval is missing, stale, or does not identify the current package | Return to the Core Data Loader workflow. |
| Summary disclosure | The business-only summary or validated ZIP ordering is incomplete | Regenerate the required disclosure before Core Data Loader handoff. |
| Process failed | Import reports failure, partial success, timeout, or uncertain completion | Preserve diagnostics, reconcile, and stop without automatic retry. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Core Data Loader handoff | The exact validated FSM ZIP and the completed task-local validation result. |
| Before Core Data Loader approval | The Complete Business Summary and Defaults Applied, followed immediately by a direct link to the exact validated ZIP. |
| Import outcome | Result status, elapsed wait, available process identifiers, redacted diagnostics, and reconciliation result. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Questionnaire work is required | Existing reference reads belong to the WTM resolver. Do not perform Questionnaire creation/correction, execute its child mutation tasks from an attestation node, generate Questionnaire HDL here, edit its offering, or treat attestation approval as approval for a Questionnaire mutation. |
| Route is not proven | Do not substitute REST, HCM Data Loader, or another import mechanism. |
| Import outcome is failed, partial, timed out, or uncertain | Do not automatically retry or submit another package. |
| A Complete Business Summary is presented | Do not expose IDs, codes, keys, internal identifiers, opaque links, request IDs, fingerprints, REST fields, API paths, methods, payload fields, DAT columns, directives, discriminators, database columns, resolver names, rule IDs, task-node names, internal statuses, technical file names, raw Boolean values, warnings, diagnostics, or technical notes. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TAS_CORE_DATA_LOADER_HANDOFF | step | 50 | execution_gate | handed_off->TAS_INPUT_READY;blocked->RETURN_ISSUES | TAS_ENFORCE_FIELDS | stop | The exact validated FSM ZIP is handed to Core Data Loader, which owns immutable preview, approval, and submission. For Update require current usage and its completed review ready to display with the final provider preview; handed_off is not approval, and submission requires the later explicit affirmative for the displayed package and impact |
| TAS_REUSE_READY | terminal | 4 | terminal | none | TAS_VERIFY_REUSE | stop | Selected saved set and complete business configuration satisfy confirmed intent; return read-only reuse without modification, package, Data Loader or downstream association |
| TAS_CHOICE_REQUIRED | terminal | 5 | terminal | none | none | stop | Reuse/create choice or specific selection is pending, or selected reuse is incompatible; retain evidence and offer selection or creation |
| TAS_SEARCH_INPUT_REQUIRED | terminal | 6 | terminal | none | none | stop | Search lacks meaningful input or reuse needs suitability details; ask one focused question and retain evidence |
| TAS_SEARCH_ERROR | terminal | 7 | terminal | none | none | stop | Candidate search or selected-reuse evidence failed, is stale, incomplete or ambiguous; preserve actual diagnostics and stop without package preparation |
| TAS_INPUT_READY | terminal | 60 | terminal | none | TAS_CORE_DATA_LOADER_HANDOFF | stop | Task-local validation completed; Core Data Loader owns the remaining import lifecycle |
| RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | Validation, lookup, defaulting, package enforcement, or Core Data Loader handoff cannot proceed |
| TAS_USAGE_BLOCKED | terminal | 75 | terminal | none | TAS_VALIDATE_FIELDS | stop | Update Time Profile usage cannot be verified completely for the current persisted set and date; retain sanitized diagnostics and stop before provider approval or import. |
| TAS_USAGE_REVIEW_BLOCKED | terminal | 76 | terminal | none | TAS_ENFORCE_FIELDS | stop | Update usage and current-versus-proposed impact disclosure is incomplete; complete review before provider approval. |
