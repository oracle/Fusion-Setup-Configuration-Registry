# Hcm Groups Error Handling

Authoring amendment, 25 November 2026: user-directed FSCR release threshold 27B and Redwood feature gate; no external operation was performed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Mandatory Restriction Gate blocks an update, field clear or deletion | Report blocked status, the exact source file and heading plus rule or field label, requested effect, and documented supported alternatives. Retain all requested changes and identify those not prepared or executed. For unresolved permission or evidence, report the specific gap. Do not report success or retry through another route; return to the gate only after a supported revised request or the required evidence is available. |
| Input missing or malformed | Identify required Name or row fields, invalid safe-integer reference, unsupported selection, inconsistent priority or invalid refresh dates; do not prepare affected work |
| GroupId has the wrong data type or parent-child correlation fails | Block preview and upload through the ID input rules. Explain which parent/row failed numeric representation or correlation, distinguish a local create key from a persisted update ID, and correct preparation before a fresh session and approval. A provider error does not authorize an automatic resubmission |
| New-child local key is blank, alphanumeric, duplicated or outside the provider constraints | Block preview through the new-child ID input rule; apply or correct the numeric local key during preparation, then capture and validate a fresh source. Do not omit the key under the superseded server-generation policy or treat it as a persisted child identity |
| Existing child identity is absent or belongs to a different parent | Stop affected preparation; obtain the complete current snapshot through read_current_hcm_group_rows and reconcile the explicitly selected child before a fresh preview |
| Reconstructed service path or common lookup base is unresolved | Use metadata-confirmed source templates for HCM resources and the existing Manage Common Lookups provider for common lookups. A runtime mismatch or provider gap blocks the affected operation; never guess an alternative route |
| Existing shared tools cannot perform a required resolver, preparation or persistence step | Identify the exact step, expected capability and missing shared tool behavior; preserve the applicable workflow stage and return a capability blocker. Do not generate a per-request Python file, temporary coordinator, copied REST client or alternate execution route. Reusable core-tool development is a separate scoped change; normal runtime follows the authored rules through existing tools |
| Group load, lookup or paging fails | Preserve conservative read-only state; report the failed resolver and incomplete evidence. Do not treat unreadable evidence as no-match or successful dependency validation |
| Complete Summary cannot be formed solely from verified structured business values | Stop before provider-owned approval and finish the existing validation/display-resolution path; never omit a populated business value, guess a meaning, expose a raw code/ID or use unstructured text as fallback. Validation is incomplete at this point. Preserve technical diagnostics internally and use existing failure handling outside the summary; do not insert warnings, diagnostics or technical notes into Complete Summary |
| Complete Summary is ready | Always display its required business-only headings, populated selections/children and actually applied defaults in the same final user-facing response as the provider-owned approval preview: complete summary first, unchanged provider preview and its single approval question immediately afterward. A summary only in progress/commentary is insufficient. If no business defaults were actually assigned, show No defaults applied under Defaults Applied. Do not request a duplicate consuming-task approval or change captured values, pending approval binding, provider preview or execution ownership |
| Create search finds one or more candidates | Stop at the first successful exact-name, partial-name or supplied non-name phase. Show every candidate with matched business values and meaningful differences; ask the user to select one existing group or choose Create New. Even one match does not authorize silent reuse or creation |
| Create search or criterion comparison is incomplete | Block the affected create choice before preparation. Identify the missing parent page, child page, detail attribute, reference normalization or comparison contract. Do not advance to a later search phase, call incomplete results no-match or generate a per-request resolver script |
| User chooses Reuse Existing | Re-read the selected persisted GroupId and current name through load_hcm_group_context. If identity or material candidate details changed, return for a fresh decision. Return the existing identity and business details without mutation, generated IDs or claims that requested create values were applied. Cancel an active create-load session without preview/upload/initiation; do not report reuse as a newly created or updated group |
| User chooses Create New | Retain the explicit choice, then enforce unique name and every existing create/provider gate. If the chosen name conflicts, request a new unique name and run the candidate check again. Changed name, criteria or source invalidates a captured create load and requires corrected preparation and a fresh session; no silent rename or mutation of captured records |
| User wants changes to a reused group | Preserve the requested changes as an explicit update intent and enter the normal existing-group update workflow with persisted parent/child IDs, state/dependency checks and provider approval. Reuse itself never performs the update |
| Parent create or child create outcome is ambiguous | Source marks reload required. Preserve uncertain outcome, reconcile through declared safe reads and stop before replay; no automatic repeat POST |
| Entire-group delete requested | Resolve the exact persisted parent and require HXT plus current parent item DELETE and Data Loader parent-delete support. Continue through the existing provider preview and single approval; do not return the superseded parent-deletion deferral or treat deletion as a definition save or child-row removal |
| Parent deletion Time Profile lookup finds matches | Block before preparation/approval; display the selected group name and every consuming profile name with assignment start/end dates, including future assignments. Explain that references must be resolved first; never remove them automatically |
| Parent deletion Time Profile lookup is failed, incomplete or malformed | Stop unresolved before preparation/submission; persist sanitized diagnostics under the active project with stage, actual failure class, target, artifact refs and recommended action. Never interpret missing data as unused or fall back to another route |
| Parent delete rejected because the group is in use | Preserve the provider's actual error and referenced configurations when returned; explain that references in affected profiles, calendars or other groups must be resolved before another requested attempt. Do not automatically unlink dependencies, delete children, archive the group or retry through direct REST |
| Parent delete outcome is uncertain, target disappears, or a later refresh fails | Stop before replay and reconcile the exact persisted target through declared read-only context/identity lookups. A missing target before submission is not a successful deletion by this workflow. A confirmed successful delete followed by a failed list refresh is a saved change plus refresh warning. Initiation acceptance alone is not verified deletion |
| Parent succeeds and some children fail | Parent/child persistence is sequential and non-atomic, with deletes before updates/creates in the inspected UI. Preserve verified successes and remaining failures; do not claim rollback or resubmit the full request blindly |
| Missing parent/child identity or stale concurrency evidence | Stop; source retains parent identity and original child snapshots, and normal parent save uses a loaded ETag when present. No blanket concurrency guarantee exists for child/state calls |
| UI save catch suppresses a thrown error | Source catch does not notify or rethrow; absence of a toast or exception is not evidence of save success. Report verified outcome or uncertainty through the owning provider |
| State mutation succeeds but list refresh fails | Distinguish saved change from failed list refresh and report partial diagnostic outcome; do not retry the successful mutation |
| Direct loop or duplicate Group reference | Identify the exact offending reference and source policy; do not claim recursive cycle checks or duplicate Value Set checks |
| ESS submission is accepted | Report submitted status only. Source does not poll completion or automatically refresh the list; use only a separately declared monitor if the active workflow selects one |
| Authentication, authorization or transport error | Classify the failure, redact secrets and stop this task at its declared provider boundary; this resource does not create a login, refresh-token or retry route |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing/invalid scalar or row contract | Correct exact input; rerun affected checks |
| catalog mismatch | Unconfirmed resource metadata, reconstructed path or registration gap | Obtain verified task/provider metadata before preparation |
| auth/authz | Selected provider reports 401/403 or privilege denial | Follow its authentication workflow; do not invent a refresh path here |
| transport/environment | Selected host unavailable or request transport fails | Establish environment identity and reconcile uncertain outcome |
| Fusion API | Definitive backend failure or unusable response | Retain sanitized provider diagnostics and supported next action |
| process timeout | A separately selected monitor times out | Report environment, operation, external request identity, last status and next-check path |
| process failed | Selected Fusion/ESS job definitively fails | Preserve available redacted status/process log under the active project workflow |
| artifact persistence | Required provider evidence or artifact cannot be durably saved | Stop handoff; repair the approved destination |
| approval blocker | Missing applicable approval or provider contract | Complete provider preview and its own approval gate once |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Unsupported release | Display verbatim: HCM Groups can't be configured through FSCR before release 27B. Configure HCM Groups in the application's user interface. Stop before feature checks or task activity. Manual UI guidance does not authorize browser execution |
| Unresolved release | Display verbatim: HCM Groups can't continue because the target environment release could not be verified. Obtain comparable current-release evidence and retry. Stop before feature checks, capability probes or task activity; retain the actual failure class |
| Feature unavailable | Display verbatim: HCM Groups can't continue because its Redwood page isn't enabled or could not be verified. Ask your Time and Labor administrator to enable it for your user or verify its site-level value, then start a new session. This task doesn't change profile options. For provider failures also disclose the sanitized failure class; stop before task activity |
| Authoring readiness | List unresolved source contracts with owning file, field and resolver. A compiled registry does not prove readiness |
| Provider handoff | Task ORA_HWM_MANAGE_GROUPS, request scope, exact environment, operation, reviewed artifact, provider route and restrictions; no extra duplicate approval when core.data-loader owns approval |
| Partial/uncertain result | Verified successes, failed/unattempted effects, uncertainty and one safe reconciliation/resume step; never infer rollback or completed refresh |
| Diagnostics | Redact credentials, tokens, private keys and sensitive payloads. Persist only records permitted by the active workflow |

## Provider Handoff Gate

| Situation | What Should Happen |
|---|---|
| REST import requested | Route exact businessObject hcmGroups in REST mode through the current core.data-loader session: selected project/task/environment binding, captured-source validation, declared Task Hook rules, immutable provider preview, provider-owned approval, then one submission. No direct parent/child POST/PATCH/DELETE from these resources |
| Exact provider operation and immutable artifact contract | Use core.data-loader's current selected-task captured-input, registration/metadata, field mapping, business validation and immutable preview contract for exact BO hcmGroups in REST mode. Confirm every requested parent/child effect before preparation. The provider generates artifacts, owns its single approval and submits once; missing support blocks the requested effect |
| Entire-group deletion handoff | Require exact persisted parent GroupId/name, HXT eligibility, current advertised parent DELETE hcmGroups/{GroupId}, supported Data Loader delete keys/action and applicable returned restrictions. The provider prepares parent-delete records without generated IDs or child operations, captures them, validates and previews them, obtains its approval, and submits once. Parent deletion and includedGroups removal are separate effects. Skip create defaults, normal-save legacy/archive guards and child-row validation for a parent-only delete. No direct REST bypass or duplicate approval |
| Reuse versus new-create handoff | Reuse ends at HGR.REUSED after current identity verification; cancel any active create session and return read-only details without a load approval question. A pending candidate choice ends at HGR.AWAIT_CREATE_CHOICE. Only complete no-match or explicit Create New plus unique-name checks proceeds to normal provider preparation/approval. The choice to create is not submission approval |
| Evaluation rule generation | Explicitly deferred by the user's scope decision. Return a scope blocker for criteria creation/editing; preserve support for an already saved rule reference. Do not introduce a missing criteria-generation dependency into the core graph |
| All rule checks pass | Return selected-task validation/handoff readiness to the active core.data-loader workflow. This does not establish a completed mutation. Return accepted-initiation output when its provider submits; follow its current no-automatic-polling rule |

## Synthetic Review Scenarios

| Situation | What Should Happen |
|---|---|
| Create Team Alpha with omitted Status | Require Name and authority; apply Draft only after authoritative-input contract is established |
| Create Active Team Alpha without saved rule or applied row | Block the Active design policy |
| Add first Group row without Condition/Priority | Default Include and priority 1; resolve the selected Group; validate all row fields |
| Create uses an alphanumeric local GroupId such as LOCAL_PARENT | Reject before preview even if the loader transports the attribute as String; validate the numeric format and precision |
| Provider confirms the numeric local parent/child create-key contract | Generate a unique numeric local parent GroupId and a distinct numeric local GroupIncludedGroupId for each new child; repeat the parent GroupId on its child rows and retain the independently resolved IncludedGroupId |
| Two new parents share one local GroupId, or a child uses a different parent correlation | Reject the duplicate or mismatch before preview; keep each new parent and its own children correlated |
| Update adds a child to an existing parent | Use the verified persisted parent GroupId and allocate a unique numeric local GroupIncludedGroupId only for the explicitly new child; never regenerate the existing parent ID |
| Update changes an existing child row | Retain the verified persisted GroupIncludedGroupId and its GroupId association from the current snapshot; no generated replacement keys |
| Delete an entire selected HXT group | Require one verified persisted parent GroupId, fresh parent DELETE/loader support and deletion-specific checks; skip definition defaults and child mutations, then request the provider's one preview approval |
| Create finds one or many exact-name candidates | Stop before partial/equivalence search, show all exact matches and wait for explicit reuse-or-create choice; do not block with the old create uniqueness gate before presenting the choice |
| Create has no exact match but has partial-name candidates | Show every partial candidate and meaningful differences; do not run non-name fallback or silently reuse a partial match |
| Neither name phase matches and supplied membership criteria match | Compare verified reference type/ID, condition and priority with complete same-row/collection evidence, ignoring generated row identities; present all equivalents for explicit choice |
| Neither name phase matches and no non-name business criteria were supplied | Return complete no-match; derived defaults and generated IDs cannot manufacture an equivalent candidate |
| Reuse Existing is selected during a captured create session | Verify the selected persisted identity, cancel the create session and return unchanged existing details; no preview or write |
| Create New is selected with a conflicting name | Require a new unique name, fresh search and corrected capture; explicit choice does not waive uniqueness |
| Delete a non-HXT group, an ambiguous name or an unverified local key | Block with the specific eligibility or identity issue before preview; do not choose a closest group or generate a replacement ID |
| Delete an HXT group with legacy EvalSourceCode=null or archived status | Evaluate parent deletion's HXT/provider/usage rules; normal definition-save read-only guards alone do not prohibit this separate action |
| Remove an included group from its parent | Use the persisted GroupIncludedGroupId and GroupId for the selected child removal; do not delete the referenced parent group |
| New child IDs are repeated across rows or copied from a generated parent key | Reject before preview and correct preparation using distinct numeric local keys; do not silently renumber a pending captured load |
| IncludedGroupId is replaced by the parent correlation or a generated row key | Reject before preview; restore only the verified selected reference identity, never an invented substitute |
| Switch a row from Group to Value Set | Clear old selection only for explicit Type change and require the matching Value Set provider |
| Group 101 includes itself, or Group 202 directly includes 101 while 101 references 202 | Block self-reference/direct loop; longer-cycle coverage is not claimed |
| Edit legacy HXT or archived definition | Block normal edit; evaluate distinct restore/delete permissions under their own rules |
| Explicitly clear Description or remove a saved ListId | Preserve explicit intent; check the selected operation and reviewed current provider field eligibility. Accept only a verified editable nullable field with a provider-supported clear representation; otherwise block the exact request without treating omission as clearing |
| Parent creation accepted; child request outcome unknown | Report partial/uncertain result and reconcile; no blind replay |
| Refresh accepted by ESS | Report submitted, not completed |

## Source Basis

Sources: HCM Groups Technical Design Document for FSCR, version 3, updated 18 November 2026; static time-ui baseline 9a641bcef237c879bc03ca245c2c4e73972e4378. Hand-Authored-HCM-Groups.txt is the developer-supplied field/section brief. UI observations are source facts, not tenant-tested API contracts. The original design-source baseline supplied no current-release public Oracle documentation or live Fusion metadata; runtime must verify reconstructed paths and the operation-specific provider contract. Later authoring amendments are identified below.

Existing error disclosure is preserved. New task-specific diagnostics follow sections 10-11 and 14 of the technical design. FSCR classifications and provider gates follow repository workflow requirements.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HGR.HANDOFF | step | 150 | execution_gate | ready->HGR.VALIDATED;delete_ready->HGR.DELETE_VALIDATED;blocked->HGR.ERROR | HGR.COMPLETE_SUMMARY | stop | Require the rendered business-only Complete Summary, selected scope, operation-specific hcmGroups provider contract and unchanged single provider approval boundary; use delete_ready only for entire-group deletion, ready for other operations; do not recursively start a new session |
| HGR.VALIDATED | terminal | 160 | terminal | none | HGR.HANDOFF | continue | Rule validation/handoff checks passed; return to invoking workflow, not a claim of completed mutation |
| HGR.DELETE_VALIDATED | terminal | 161 | terminal | none | HGR.HANDOFF | continue | Entire-group deletion preflight and handoff checks passed; return to the invoking Data Loader preview/approval workflow, not a claim of completed deletion |
| HGR.AWAIT_CREATE_CHOICE | terminal | 162 | terminal | none | HGR.CREATE_SEARCH | stop | Create candidate phase found matches; return every candidate and wait for explicit selected reuse or Create New. No create payload preparation, preview or submission; resume with current request/choice evidence |
| HGR.REUSED | terminal | 163 | terminal | none | HGR.REUSE_SUMMARY | continue | Selected existing group was reverified and its business-only Complete Summary rendered; retain persisted GroupId internally, cancel any active create-load session and return unchanged business details. No new group, update, generated IDs or provider approval/submission |
| HGR.RETURN_UNSUPPORTED_RELEASE | terminal | 3 | terminal | none | HGR.CHECK_RELEASE_SUPPORT | stop | Current target release is before 27B; display the exact Unsupported release disclosure and stop |
| HGR.ERROR | step | 900 | error_handler | disclosed->HGR.RETURN_ISSUES | none | stop | Any failed rule, blocked contract or uncertain/partial result; preserve exact cause and one safe next action |
| HGR.RETURN_ISSUES | terminal | 910 | terminal | none | none | continue | Return blocked/failed task details and safe resume context without hidden workarounds |

## Reviewed Authoring Sources

- User-approved reuse-or-create authoring prompt, 20 November 2026, following the Time Device Event Mapping Sets candidate-choice pattern. Reuse returns unchanged persisted identity; new creation retains unique-name and single Data Loader approval checks. No per-request Python scripts or Fusion operations are introduced by authoring.

- User-directed shared-tool execution amendment, 20 November 2026: use existing shared clients, Data Loader and project services; report capability gaps instead of generating per-request Python files.

- HCM Groups technical design, version 3, static source baseline 9a641bcef237c879bc03ca245c2c4e73972e4378; source limitations are preserved.
- Hand-Authored-HCM-Groups.txt supplied in this chat.
- User-requested Time Profiles review: pillars/hcm/workforce-time-management/time-and-labor-foundation/time-profiles/ora-resource/ora_input_validation.md (explicit clear/omission and metadata preflight), ora_reference_lookups.md (runtime host, Common Lookup delegation and Group LOV), and ora_error_handling.md (provider ownership and uncertain results).
- Current core/data-loader/SKILL.md and references/task-rule-registry-execution.md are authoritative for captured-source Task Hook input, provider preparation, approval, submission and status boundaries.
- User's updated scope decision: core group create/update/delete, membership rows and existing saved-rule references; defer archive/restore, criteria generation and ESS refresh. Time Profiles' profile-specific field, effective-date, history and assignment contracts are not copied.
- User-authorized parent-deletion amendment, 20 November 2026: support entire HXT group deletion through core.data-loader after exact persisted identity and current DELETE/provider checks. User supplied hcmGroups/{GroupId}; existing technical design R6 and state-action evidence describe HXT delete, no body, no explicit concurrency header, and dependency-specific backend rejection. Captured deployed OpenAPI advertises parent item DELETE; runtime must recheck live metadata. This authoring change performs no Fusion operation.
