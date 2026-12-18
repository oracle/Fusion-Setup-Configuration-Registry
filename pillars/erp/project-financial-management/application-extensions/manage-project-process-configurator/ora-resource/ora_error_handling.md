# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| PPC_INPUT_MISSING / PPC_INPUT_INVALID | Identify record, field, expected constraint and correction; business owner corrects input. Collect independent causes |
| PPC_REFERENCE_UNAVAILABLE | Disclose failed resolver/access/pagination/contract; implementation owner resolves it. Preserve inputs; dependent checks Not assessed |
| PPC_REFERENCE_NO_MATCH / PPC_REFERENCE_AMBIGUOUS | Only complete successful scoped reads establish zero/multiple matches; correct or disambiguate input |
| PPC_IDENTITY_CONFLICT / PPC_ACTIVE_CONFLICT | Explain proven identity/process/name or same-process peer conflict; preserve saved state. For a new grouping definition conflicting with an active peer, offer inactive creation and await the user's choice. Do not silently default to inactive, deactivate a peer or dispatch while unresolved; revalidate and refresh the bound preview after a choice |
| PPC_NATIVE_CONTRACT_UNQUALIFIED | Verify task CSV export/import support, exact task-bound runtime template, native headers/relationships and supported Data Loader FSM route. For a fresh-name create with explicit required values, continue through normal source review, preview, approval and independent readback. Qualify preservation/matching or explicit blank/null/clear semantics only when the requested update uses them; unrelated update scenarios do not block a simple create. Unsupported CSV or an unqualified update is a native contract limitation, not invalid customer input; hold the dependent operation without substituting REST mutation |
| PPC_ROUTE_UNSUPPORTED | Identify the exact native FSM field/operation limitation and next owner/action. Never silently drop Description/language, alias changes or removals, or substitute Process Configurator REST POST/PATCH |
| Batch effective-state conflict | Report pending record identities/processes after defaults; do not submit a conflicting combined archive, pick a winner, rely on import order or silently change Active. Retain independent plans; revalidate any revised choice |
| Native preservation evidence missing | Hold only the dependent Update until the declared populated native evidence and matching are established; do not infer language preservation from a template or REST-only readback |
| Create field encoding or translation behavior unresolved | Identify the affected field, process and template/release. Use task-native evidence or a separately authorized qualification preview. A populated existing-row export is not a create prerequisite. When testing an explicit source-translation fallback after a prior submission, reconcile the outcome and any saved state before fresh validation and approval. Never automatically retry the load |
| Export artifact safety | Before any delegated export, receipt/log persistence or result download, the invoking assisted workflow must bind the selected project and canonical project root, then verify that every proposed export/receipt/log destination remains under that project exports directory after canonical resolution. Reject parent traversal, escaping directory/file symlinks or reparse points, unsafe filename components and any existing destination file; inspect existing path ancestors and do not infer safety from a lexical project/ prefix. Select a fresh uniquely named run directory under project/{project_id}/exports/ and verify it is empty, with no overwrite requested. Use the existing public export owner and its supported explicit output options; validate the actual resulting destination before the write step, and recheck directory identity and destination absence immediately before handoff. Keep the directory under the workflow user's control and serialize other writes into it. After download, recheck canonical containment, regular-file identity, expected task/environment/process ownership, ZIP integrity and the final hash before accepting the artifact. Keep the sanitized canonical destination, preflight result, run/process binding and artifact hash as evidence. A failed preflight is input_validation before an export job; failed storage safety after job creation is artifact_persistence. Preserve any existing artifact and the original ProcessId, stop the affected persistence/download handoff and select a new approved location through the same public owner; never resubmit the export job merely to avoid a local path conflict. If the owner cannot honor the selected safe destination or required checks cannot be established, stop that affected handoff without a task-local writer, private helper, direct REST download or alternate importer. These are assisted-workflow preflight and readback duties, like the other billing skills; no task-local Python implementation or atomic/race-proof guarantee is claimed, and checks after download cannot undo an unsafe write |
| Native validation error | Retain actual message separately from interpreted rule. Grouping alias error wording conflicts with accepted 0 and 9 boundaries |
| Runtime arithmetic/value error | Zero divide, invalid number and value errors belong to later business processing; setup syntax success is insufficient |
| Timeout, partial or uncertain outcome | Delegate status/readback/diagnostics to owning workflow; preserve confirmed state, never replay dispatched writes to repair evidence |

## Native Messages

| Condition | Native message | Business Process |
|---|---|---|
| Duplicate Name | You must use a unique name for each configurator. | Applicable for all Business Process |
| Duplicate Alias | You must use an unique alias for a configurator. | Applicable for all Business Process |
| More than ten sources | You can use 10 sources in a process configurator. | Applicable for all Business Process |
| Wrong process source or unassigned formula reference | You must use a source that belongs to this business process. | Applicable for all Business Process |
| Invalid main formula syntax | Use a valid syntax to define the configurator. | PJB_BILLING, PJB_REVENUE |
| Invalid filter syntax | Use a valid syntax to define the filter condition. | PJB_BILLING, PJB_REVENUE |
| Ineligible filter field | Select or enter a filter that belongs to this source. | PJB_BILLING, PJB_REVENUE |
| Invalid filter value | Enter a valid value for the filter. | PJB_BILLING, PJB_REVENUE |
| Second active grouping | You can't have more than one active {BUSINESS_PROCESS} configurator. | PJC_BURDEN_GROUPING, PJC_CAP_LINE_GROUPING |
| Grouping alias error text | You must enter a positive integer value greater than 0 and less than {MAX_LIMIT_NUM} for the alias. | PJC_BURDEN_GROUPING, PJC_CAP_LINE_GROUPING |

The last message contradicts the accepted 0 through 9 boundaries. Preserve its
returned substitutions and wording; do not change the input rule to match it.

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation | Deduplicated causes, affected records/fields, evidence, owner, next action; dependent checks Not assessed |
| Import handoff | Exact target, task, operation, requested delta and preserved state through current Data Loader preview/approval; show defaulted Create Active=Yes for all four business processes and any user-chosen inactive alternative for grouping |
| Completion | Changed, already matching, no effect, partial, failed or not run; verify same parent/children through supported reads; no downstream inference |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.EXECUTION_GATE | decision | 60 | execution_gate | ready->PPC.VALIDATION_DONE;blocked->PPC.ISSUES | PPC.DESIGN | stop | Check readiness for preview only: applicable business checks, Export artifact safety, and, for create/update, native artifact/update semantics. Do not require an existing preview or approval; return evaluated results first. Task Hook owns later preview, approval and archive verification. Validate/export-only scope has no import-artifact or write-approval prerequisite |
| PPC.VALIDATION_DONE | terminal | 70 | terminal | none | PPC.EXECUTION_GATE | stop | Return validated inputs/evidence to SKILL.md caller; this validation graph does not dispatch a write. Caller follows the owning FSM Data Loader workflow |
| PPC.ISSUES | terminal | 90 | terminal | none | none | stop | Return consolidated business or implementation-owned blockers |
