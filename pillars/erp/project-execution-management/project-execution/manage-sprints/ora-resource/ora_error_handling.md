# Sprint Outcomes and Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| SPRINT_INPUT_REQUIRED | Return VALIDATION_FAILED. Name the missing operation, Sprint Name, identity, date or proposed field. Ask for the missing business value. |
| SPRINT_INPUT_INVALID | Return VALIDATION_FAILED. Identify each malformed or oversized supplied field and state its accepted shape or length. |
| SPRINT_DATE_ORDER | Return VALIDATION_FAILED. Show the proposed date pair and which date was retained, when applicable. Use the message Start Date must be before End Date. |
| SPRINT_LOOKUP_UNAVAILABLE | Return BLOCKED when target access, authentication, privilege or transport prevents a reliable read. The implementation owner restores the authorized read route. Mark dependent comparisons not assessed. |
| SPRINT_LOOKUP_INCOMPLETE | Return BLOCKED when paging, response fields, ID precision, snapshot consistency or native name and saved baseline reconciliation cannot be verified. State which REST or export evidence is missing or inconsistent. |
| SPRINT_NOT_FOUND | Return BLOCKED for an existing-record operation after a complete authorized no-match or a verified item 404. State the verified target and visibility scope. Confirm the requested identity with the requester. |
| SPRINT_AMBIGUOUS | Return BLOCKED when multiple IDs or name variants are possible. Show the visible names, IDs and dates permitted by the selected context. Request the intended ID for an existing-record operation. |
| SPRINT_IDENTITY_MISMATCH | Return BLOCKED when the independent item read returns a different ID or the supplied name disagrees with that ID. Reconcile the identity before evaluating values. |
| SPRINT_NAME_CONFLICT | Return BLOCKED for duplicate request rows or an unresolved possible native name conflict. Identify the affected names and row positions and request a distinct name or identity reconciliation as applicable. Preserve a returned Fusion conflict message and code, such as PJT-2250073, when available. |
| SPRINT_OPERATION_UNSUPPORTED | Return UNSUPPORTED for a request outside the supported operation or field scope. Report the affected fields or operation and any independent input findings. The Project Execution implementation owner qualifies any additional route. |
| SPRINT_EXPORT_UNVERIFIED | Return BLOCKED when the delegated export fails or its terminal result, task identity or package members cannot be verified. Retain the process reference and let the export workflow reconcile that same process. |
| SPRINT_IMPORT_CONTEXT_UNVERIFIED | Return BLOCKED when the active project, selected Manage Sprints task, Fusion profile or retained Data Loader preflight does not agree. Identify the missing or mismatched context and return it to the owning workflow before proceeding. |
| SPRINT_IMPORT_ARCHIVE_UNVERIFIED | Return BLOCKED when the target template, final FSM archive, saved update baseline or owner preflight binding cannot be verified. Record the failing check and return to the applicable preflight before any approval. |
| SPRINT_INSERT_ONLY_UNAVAILABLE | Return UNSUPPORTED if the request specifically requires an atomic insert-only guarantee. The native FSM package can update a same-name sprint. |
| SPRINT_STRICT_RUN_BOOK_UNAVAILABLE | Return UNSUPPORTED before submission approval if the request requires the load to execute only under the exact Run Book and task and Data Loader cannot guarantee that requirement. A configured Run Book ID or a preview binding does not provide this guarantee. |
| SPRINT_READBACK_MISMATCH | Return BLOCKED when the completed load cannot be reconciled with the expected saved identity or approved values. Retain request and comparison evidence. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| VALIDATION_FAILED | Required, invalid or inconsistent business input | Collect independent field issues in one result and request correction. |
| BLOCKED | Unresolved identity, access, metadata, comparison, archive, export or submission gate | Identify the owner and the precise evidence needed. Mark dependent checks not assessed. |
| UNSUPPORTED | Operation or requested field is outside the qualified task scope | Return the affected scope before invoking any execution workflow. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| RETURN_LIST | Return READ_VERIFIED with the scoped list, including a verified empty list when applicable. Include the target and connection scope. |
| RETURN_READ | Return READ_VERIFIED with the independently read item, exact SprintId and verified scope. |
| RETURN_CREATE_PLAN | Return VALIDATED_PLAN with the proposed name, both dates, optional Description and scoped absence or exact saved match evidence. Leave SprintId unassigned for a new sprint. For an existing sprint, show the verified ID, changes and preserved values. |
| RETURN_UPDATE_PLAN | Return VALIDATED_PLAN with the verified SprintId, exact changed fields, preserved values and effective date pair. |
| ALREADY_MATCHES | Return the saved sprint and the requested values that match. Record that no import was submitted. |
| READY_FOR_LOADER | Report each effective row and its intended action in request order with the checked archive. Leave SprintId unassigned for new sprints. For existing sprints, show the saved ID, import name, requested changes and preserved values. Retain the verified populated export reference and native identity check. Continue to the owning Data Loader preview and approval only after the task graph passes. |
| RETURN_ISSUES | Report the established issue codes, affected fields or operation, observed evidence, dependent checks not assessed, owner and next action. |
| Delegated export | Retain the target, task, requested export mode, ProcessId when available, terminal status, elapsed time on timeout and safe package or log reference. Keep sensitive export values in the authorized project artifacts. |
| Delegated import approval | Explain that Data Loader can omit the task field if Fusion does not advertise it and can retry without both Run Book fields after Fusion rejects them. Report the proposed context from preflight and include that possibility in the owner's approval for this load. |
| Delegated import attribution | Report Run Book or task association only when established by the owning workflow. Record association as unverified when the owner cannot confirm it. Business readback and Run Book attribution are separate evidence. |
| Delegated import verification | Report accepted initiation as in progress. On a results request use the Data Loader status workflow to correlate the original RequestId and native FSM task result. Preserve returned Fusion validation messages, including Description length errors. Return VERIFIED only after terminal success without unresolved row errors and an independent matching SprintId read for every approved row. Each existing sprint must keep its original SprintId and all approved values. On a failed or partial batch report confirmed saved rows, failures and unresolved rows from the original request. Do not retry the batch automatically. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown or failed lookup | Do not report absence, a duplicate, eligibility or an already-matching record based on an incomplete, denied or inconsistent read. |
| Invalid configuration change | Return the applicable issue before approval. An update with no verified match cannot proceed to import. |
| Unknown export outcome | Do not create another export process as a substitute for reconciling a known ProcessId. |
| Unknown import outcome | Stop and reconcile the original request through the Data Loader status workflow using retained identifiers. Keep the outcome unresolved while terminal evidence or matching saved values are unavailable. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJT.SPRINT.RETURN_LIST | terminal | 70 | terminal | none | PJT.SPRINT.COLLECTION | stop | Return READ_VERIFIED after the complete list read. |
| PJT.SPRINT.RETURN_READ | terminal | 80 | terminal | none | PJT.SPRINT.ITEM | stop | Return READ_VERIFIED after item verification. |
| PJT.SPRINT.RETURN_CREATE_PLAN | terminal | 90 | terminal | none | PJT.SPRINT.DESIGN | stop | Return VALIDATED_PLAN for a proposed new sprint or a proposed change to an exact saved match. |
| PJT.SPRINT.RETURN_UPDATE_PLAN | terminal | 100 | terminal | none | PJT.SPRINT.DESIGN | stop | Return VALIDATED_PLAN for a proposed change to a verified sprint. |
| PJT.SPRINT.ALREADY_MATCHES | terminal | 110 | terminal | none | PJT.SPRINT.DESIGN | stop | Return ALREADY_MATCHES after all supplied values match the verified sprint. |
| PJT.SPRINT.READY_FOR_LOADER | terminal | 115 | terminal | none | PJT.SPRINT.VALIDATE_CREATE_ARCHIVE | stop | Return READY_FOR_LOADER after successful create preflight and continue to the owning preview. |
| PJT.SPRINT.UPDATE_READY_FOR_LOADER | terminal | 116 | terminal | none | PJT.SPRINT.VALIDATE_UPDATE_ARCHIVE | stop | Return READY_FOR_LOADER after successful update preflight and continue to the owning preview. |
| PJT.SPRINT.RETURN_ISSUES | terminal | 120 | terminal | none | none | stop | Return VALIDATION_FAILED, BLOCKED or UNSUPPORTED using the established failure and observations. |
