# Event Group HDL Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return EVENT_GROUP.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| A field required for the selected operation is missing | Stop preparation and identify the exact missing field and component. A DELETE requires existing keys and scope, not creation-purpose inputs. |
| Create/amend Event Group type or Proration Period is missing or outside its allowed business values | Stop before lookup or HDL mapping; list the applicable permitted values from Input Validation. Do not request these creation fields for a key-only DELETE. |
| Delete target is absent before submission | Return not found and submit nothing. Do not claim this request deleted it. An incomplete or failed read is not absence. |
| Delete target or child key is ambiguous | Return candidate identities/scopes for selection; do not default the code or select the first match. |
| HDL rejects DELETE because of references, a protected group or unsupported component | Preserve the redacted application error and process identity; stop. Do not delete consumers, fall back to REST/browser deletion, or automatically resubmit child-first operations. |
| Whole-group deletion is requested with owned monitored events | Apply the documented parent DELETE cascade contract after component support checks; do not refuse solely because DateTrackedEvent children exist. |
| A whole-group deletion is blocked by qualifier, formula or dated-child authoring gaps that the selected operation does not use | Report a framework limitation: the current compiler aggregates all source-file blockers before operation-specific rules can run. The HDL deletion contract exists, but its execution plan cannot be produced independently. Do not describe this as missing deletion guidance, missing user input, unsupported Fusion deletion, or a defect in the selected group. Preserve the unresolved contracts and report that fixing operation-aware readiness requires a separately scoped compiler/planner integration change. |
| A deletion load is accepted or reports successful processing | Report the loader's actual status. Acceptance alone is not verified deletion; on a subsequent status/verification request confirm terminal success and absence using find_event_group_delete_target with the same target, keys and visibility. For child deletion confirm the selected child is absent and parent/unrelated children remain. |
| Target-release metadata or an authoritative lookup contract is unavailable | Stop production mapping and report the unresolved resolver and contract fields. Preserve the explicit gap in ora_reference_lookups.md. |
| Entity resolver returns not_found, selection_required, or blocked | Follow the entity resolver's corresponding correction or candidate-choice path. Show actionable validation or paging failures; do not treat failed or incomplete lookup as zero matches. |
| Other reference resolution returns zero or multiple matches | Report resolver, supplied value, and match count; do not choose a result. |
| Parent and child keys or contexts disagree | Stop before packaging and identify inconsistent records. |
| DAT or ZIP shape is invalid | Stop before upload and identify the affected file, component, and correction. |
| Target identity, loader workflow, immutable preview, or required approval is absent | Stop before upload or initiation and complete the selected workflow gate. |
| Upload or import outcome is uncertain | Preserve redacted diagnostics and reconcile the existing operation before another attempt. |
| HDL process fails or times out | Preserve status and ProcessLog when available; report process identity, last status, elapsed wait, and next-check path. |
| A load succeeds but the expected notification is absent | Check the originating transaction, consuming element setup and eligibility, monitored entity/attribute, and applicable event-action association. Do not present a successful HDL status as proof of the functional outcome. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | A required field, key, date, component, or condition is missing or invalid | Correct the source record and revalidate. |
| catalog_mismatch | Target metadata does not support a proposed technical value | Recheck the target export and design. |
| auth/authz | Metadata or loader access is denied | Verify privileges through the selected workflow. |
| transport/environment | Target cannot be reached or its identity cannot be confirmed | Stop and verify environment before retrying a read-only step. |
| Fusion API | The declared loader returns a documented application error | Preserve redacted response details and use the workflow's correction path. |
| artifact_persistence | DAT, ZIP, or diagnostic artifact cannot be safely written | Stop and repair the workspace path or artifact issue. |
| approval_blocker | Exact preview or approval is absent or stale | Complete the required gate. |
| process_failed | HDL process ends with errors | Preserve available ProcessLog; correct source and use separately approved retry path. |
| process_timeout | Process remains nonterminal after its wait window | Check the existing process; do not resubmit. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Load preview | Bind Task CUSTOM_EVENT_GROUP, target environment, LDG, operation, immutable source identity and resolved EventGroupCode/key to the loader's retained preview. For deletion include whole-group/child scope and owned-child impact. Present core.data-loader's prescribed preview verbatim and use its single approval gate; do not add a task-level approval or replace its output format. |
| Failed load | Stage, failure class, process identity, last status, redacted log reference when available, and next action. |
| Timeout | Environment, operation, ProcessId or requestId, last status, elapsed wait, and next-check path. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A guessed REST endpoint or alternate integration is proposed | Do not substitute it for the declared HDL route. |
| Entity lookup is unavailable, incomplete, empty, malformed, or ambiguous | Do not replace live resolution with Oracle documentation, a historical project mapping, a constructed name, or an automatic choice from multiple rows. |
| Metadata, lookup, business-object registration, or execution contract is TBD | Do not claim readiness or prepare a production import artifact. |
| The executing identity has event-group access but HDL file-upload or business-object review grants are unverified | Do not infer loader authorization from an OAuth login or payroll role alone. |
| Preview or approval is missing or changed | Do not upload or initiate a ZIP. |
| Upload outcome is uncertain, or process failed or timed out | Do not automatically replay the operation or report success. |
| A DAT or diagnostic contains a credential, token, cookie, or production-only sensitive value | Do not retain it in the repository or project workspace. |

## Deletion Validation Scenarios

| Situation | What Should Happen |
|---|---|
| Delete a synthetic Retroactive group with Insert, Update on SALARY_AMOUNT and Delete monitored events | Resolve its existing scoped key; validate one parent EventGroup DELETE and owned-child impact. Do not require three child DELETEs or creation-purpose inputs. |
| Delete a parent-only group | Use the same supported parent DELETE contract with zero owned children. |
| Remove only the monitored source Delete event | Select the DateTrackedEvent whose UpdateType is DT_DELETE; validate child-only DELETE. Preserve the parent and Insert/Update events. |
| Name differs from existing code, or the same name exists in two LDGs | Use the resolved existing code; when scope remains ambiguous request selection before preparation. Never default name to code for deletion. |
| Delete support is missing or a consuming object prevents removal | Block unsupported metadata before submission, or preserve the loader's reference error after submission. Do not delete the consumer or substitute an executor. |
| Dated child is selected using user keys with only an as-of date | Require the full supported key and effective range; do not delete a single date-effective slice. |
| Target is already absent, or the lookup failed | A complete authorized read can establish not found with no load; failed/incomplete lookup remains blocked. Neither claims this request deleted the group. |
| Deletion planning is rejected because unrelated qualifier/formula rows remain unresolved | Identify the framework readiness limitation and the unrelated source rows. Do not ask the user for creation-purpose inputs, remove legitimate unresolved contracts, or claim that deletion guidance is absent. A resource-only change cannot establish a passing operation-specific execution plan. |
| Approval is declined, source/target changes, or initiation times out | No upload after declined/stale approval; changed context requires a fresh loader session. An uncertain submission is not replayed. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVENT_GROUP.RELEASE_BLOCKED | terminal | 20 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| EVENT_GROUP.EXECUTION_GATE | decision | 8 | execution_gate | ready->EVENT_GROUP.READY_FOR_LOADER;blocked->EVENT_GROUP.RETURN_ISSUES | EVENT_GROUP.DESIGN_GATE | stop | Confirm core.data-loader as selected executor, HCM EventGroup, exact target/LDG, active Run Book, immutable validated captured input and passed CUSTOM_EVENT_GROUP Task Hook checks. For deletion require the validated DELETE scope, key set, component support and child impact. Native ZIPs require EventGroup.dat at root; workbook input follows the loader's post-approval conversion contract. Return rules for its single preview/approval gate without uploading. |
| EVENT_GROUP.READY_FOR_LOADER | terminal | 9 | terminal | none | EVENT_GROUP.EXECUTION_GATE | continue | Return the exact artifact identity, target, task context and passed checks to core.data-loader. The loader retains its preflight/preview, obtains its required approval once, verifies the approved artifact and context, then owns UCM upload and initiation. Any artifact or target change invalidates this handoff and requires fresh validation. |
| EVENT_GROUP.RETURN_ISSUES | terminal | 10 | terminal | none | none | continue | Return missing or blocked authoring and validation details without a Fusion write. |

## Source

- User request to handle deletion cases using HDL.
- Oracle current HCM Data Loader guide: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/data-deletion-using-hcm-data-loader.html (reviewed 2026-11-20); generic deletion semantics do not establish target-specific component support.

- Developer-supplied EventGroups-HDL.md: HDL operation and payload structure; Setup and validation; Security, authorization, and release behavior; Limitations; Unresolved Items.
- Developer-supplied EventGroups-HDL.md: Troubleshooting decision path, HDL access-guide reference, and the distinction between import status and functional validation.
- core/data-loader/SKILL.md: Mandatory import routing and authorization; Execute a data-loading request; Task Hook routing. Task validation precedes its approval feedback; no duplicate task-level approval is required.
