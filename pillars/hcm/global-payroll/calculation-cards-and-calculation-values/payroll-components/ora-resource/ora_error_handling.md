# Payroll Components Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return PCOMP.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
|---|---|
| A Reference Sequence Update, combined-field Update, or another unlisted lifecycle mutation is requested | Return PCOMP_HDL_ROUTE_FROZEN before DAT authoring, preview, approval, upload, or initiation. For a child context, journey, or sequence change, explain the separately approved delete-then-create option without executing either operation. |
| End Date is requested | Return NOT_APPLICABLE before DAT authoring because Payroll Components are non-date-effective. Prepare no archive or approval and never substitute Delete. |
| Translation Create or Calculation Card reference is requested | Return UNSUPPORTED before DAT authoring because the delivered native contract lacks the required action, field, or discriminator. |
| A specific tax reporting unit or reporting establishment is requested | Select assign_reporting_establishment through the published registered BO. Resolve the exact TRU and current state; do not repeat the obsolete native-only UNSUPPORTED response. Missing/incompatible live registration is CATALOG_MISMATCH with publication/remediation guidance, not permission for direct REST. |
| A supported parent Update or Delete cannot resolve exactly one current component by code or current name in the selected LDG | Return NOT_FOUND or AMBIGUOUS and ask for only the corrected business identifier or explicit selection; do not prepare a DAT. |
| Parent Name Update supplies the current name as the requested new name | Return ALREADY_SATISFIED, prepare no archive or approval, and continue any remaining compound queue. |
| Parent Component Group Update supplies the current Component Group as the requested target | Return ALREADY_SATISFIED, prepare no archive or approval, and continue any remaining compound queue. |
| A supported maintenance target or retained child source identity changed before preview | Return STALE_PLAN, discard the artifact and approval envelope, and resolve a fresh exact target snapshot. |
| A native Update packet combines fields, or a registered packet exceeds its selected assignment/removal/All/reference-display profile | Return INPUT_VALIDATION for the mixed packet; preserve each supported change as a separate operation and block unproved fields. |
| Parent Delete lacks an agreeing successful task-owned Parent Create receipt, explicit disposable declaration, complete dependency collections, or has any current dependency | Return PCOMP_HDL_ROUTE_FROZEN, INPUT_VALIDATION, CONFLICT, or CATALOG_MISMATCH as applicable and do not prepare a DELETE archive. |
| Parent Create duplicate proof is incomplete | Complete pagination and exact Deduction Code plus LDG comparison; do not treat a partial zero as READY. |
| Parent Create duplicate proof finds one or more exact matches | Return CONFLICT and ask for a different business code or offer a read of the existing row. |
| A required LDG, group, parent, context, or business value is missing | Return NEEDS_INPUT and run only the applicable declared read-only resolver. |
| A resolver returns zero required target rows outside an explicit Create duplicate preflight or ensure_reference_c current-state check | Return NOT_FOUND and preserve the supplied business value and scope; do not guess. |
| A resolver returns multiple exact target rows | Return AMBIGUOUS and show only distinguishing business attributes; never expose IDs. |
| Child duplicate proof is incomplete | Return CATALOG_MISMATCH and stop before DAT authoring. |
| An explicit Reference Child Create duplicate proof finds one or more exact business-key matches | Return CONFLICT and stop before DAT authoring. |
| ensure_reference_c finds one exact row that already has the requested Sequence and Display in Overview | Return ALREADY_SATISFIED, prepare no child archive, and continue the remaining compound queue. |
| ensure_reference_c finds one exact row whose Sequence matches but Display in Overview differs | Use update_reference_display_in_overview with an agreeing native receipt, or update_registered_reference_display with fresh scoped child identity and current registered contract. Missing native provenance alone does not block the registered route. |
| ensure_reference_c finds one exact row whose Sequence differs | Return PCOMP_HDL_ROUTE_FROZEN for the in-place child Update. Explain that the supported alternative is a separately approved Reference Delete followed, after exact absence read-back, by a separately approved Reference Create. |
| ensure_reference_c finds multiple exact business-key rows | Return CATALOG_MISMATCH for that portion and stop before selecting, updating, or creating a child. |
| Reference Display in Overview Update or Reference Delete resolves no exact child | Return NOT_FOUND and do not guess or create a replacement. |
| Reference Display in Overview Update or Reference Delete resolves multiple exact children | Return CATALOG_MISMATCH and stop before DAT authoring. |
| Reference maintenance has no agreeing native Create receipt | For display Update select update_registered_reference_display and validate its registered contract; for Reference Delete select delete_registered_reference and verify its separate current published item DELETE contract. Never invent or request source keys or create a duplicate. |
| More than one owned receipt or an owned receipt disagrees with the current exact child | Return CATALOG_MISMATCH and stop before DAT authoring. |
| A native child Create has no Source System Owner selection | Return NEEDS_INPUT and run the Fusion common-lookup resolver; never default or hardcode an owner. |
| The Source System Owner lookup has zero eligible rows | Return NOT_FOUND and stop before source-ID allocation. |
| A supplied Source System Owner code is inactive, reserved, overlength, or otherwise invalid | Return INPUT_VALIDATION and require another Fusion LOV selection. |
| A supplied Source System Owner meaning matches multiple eligible codes | Return AMBIGUOUS, show the codes only as disambiguators, and require one exact selection. |
| A Source System Owner change or loss of eligibility after artifact validation is known or reported by the user | Return STALE_PLAN and rebuild through core/data-loader; do not add an approval-time refresh lookup. |
| Data Loader rejects a lookup-valid selected source owner | Return PROCESS_FAILED with the core report and preserved sanitized diagnostics; do not select another owner or retry automatically. |
| Current metadata, template, field order, hierarchy, normal core validation evidence, or captured records/native bytes differ from the contract | Return CATALOG_MISMATCH and preserve sanitized evidence for contract review. |
| Authentication or authorization fails before dispatch | Return AUTH_AUTHZ and delegate to the current core authentication policy. If its permitted refresh is unavailable or still fails, stop and ask the authorized user to refresh the configured session or correct privileges; never inspect or expose token-cache contents. |
| Transport or service availability fails before dispatch | Return TRANSPORT_ENVIRONMENT; preserve sanitized diagnostics and resume only after recovery and fresh validation. |
| Core classifies a post-boundary failure as possibly having crossed the write boundary | Return OUTCOME_UNKNOWN, preserve known receipt/request identifiers, and reconcile the original operation read-only; never replay automatically. A definitive UCM upload rejection follows the core no-load-initiated report instead. |
| Data Loader reports terminal failure | Return PROCESS_FAILED, retrieve sanitized request detail and process log when available, and do not replay without a new plan and approval. |
| Data Loader succeeds but exact product REST read-back is absent or mismatched | Return CONTRACT_INCOMPLETE, preserve evidence, and do not replay. |
| A later operation fails after an earlier separate archive succeeded | Return PARTIAL_COMMIT and reconcile every dispatched request independently; never claim atomic rollback. |
| Secret or session material appears in persistent state | Return SECRET_EXPOSURE, stop, remove it from artifacts, and notify the authorized owner when rotation may be required. |
| The requested TRU already exists, specific-unit mode is active, and retention is resolved or no other units exist | Omit assignment and parent rows. Include only a requested missing reference if needed; otherwise return ALREADY_SATISFIED for this unit. An exclusive replacement still needs any extra-unit cleanup before its overall outcome is satisfied. |
| An existing reference needs a display change rather than Create | Omit registered POST; queue update_registered_reference_display separately and freshly validate its target and contract. Never report the entire compound request complete while that portion is pending or blocked. |
| Other TRUs exist and replacement intent is ambiguous | Return NEEDS_INPUT for assignment intent and use the retain-or-replace question under Conversational Continuation. Do not silently remove units, default to retention, or declare the TRU portion complete merely because the requested unit exists. |
| Explicit removal of one reporting-establishment association is requested | Select remove_reporting_establishment. Resolve the label and full current state; zero matches is ALREADY_SATISFIED, conflicting identities or duplicates is CATALOG_MISMATCH. Never delete the parent or establishment itself. |
| Exclusive replacement or all-TRU reversal is requested | Select the explicit staged workflow. Disclose the complete desired effect, prepare only its next required packet, and require separate core approval and full reconciliation for every load. |
| Registered removal fails resolving DednReportUseId with ORA-00942 | Classify registration user-key SQL resolution failure, not proof that product DELETE is unsupported. Review query/table columns and binds; no replay or child-ID fallback without fresh preparation and approval. |
| Full pre-change registered state is lost before readback | Report observed effects but classify full reconciliation as CONTRACT_INCOMPLETE; never reconstruct before from after or accept counts alone. |
| Registered reference update lacks current key/PATCH/payload configuration evidence | Return CATALOG_MISMATCH for that portion and ask the BO owner to provide/confirm the published registration. Where required, exclude DeductionContextUsageId from the PATCH body while retaining it as the loader key. Do not claim Fusion cannot update the reference; continue independent supported work and never ask the business user for IDs. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| NEEDS_INPUT | A user-owned business value is absent | Collect or resolve only that requirement |
| INPUT_VALIDATION | An authored value violates the declared format or safe DAT representation | Explain the field rule and collect a corrected value |
| NOT_FOUND | A required exact target lookup returns zero rows outside a declared zero-match Create path | Report the business scope and stop |
| AMBIGUOUS | Multiple exact target rows remain | Present business-facing distinctions and require selection |
| CONFLICT | A Create duplicate exists | Stop; use a new identity or read the existing row |
| STALE_PLAN | Target, lookup, template, duplicate proof, archive, or fingerprint changed | Invalidate approval and rerun core preparation plus Task Hook validation |
| CATALOG_MISMATCH | Current source behavior conflicts with the compiled contract | Stop and review the contract with sanitized evidence |
| ALREADY_SATISFIED | Current business state already equals the requested state | Prepare no write or approval; report the result and continue the compound queue |
| NOT_APPLICABLE | The requested lifecycle operation does not apply to this non-date-effective object | Prepare no write or approval, explain why, and never substitute Delete or another mutation |
| UNSUPPORTED | Neither declared task route supplies the required capability | Record future-work scope; do not substitute direct REST writes |
| PCOMP_HDL_ROUTE_FROZEN | The mutation is outside the current supported-write allowlist | Stop before mutation preparation |
| AUTH_AUTHZ | Session identity, privilege, or data security blocks a pre-dispatch read | User refreshes the session or corrects access, then all stale reads are rebuilt |
| TRANSPORT_ENVIRONMENT | Network or service failure occurs before dispatch | Resume only after recovery and fresh preflight |
| OUTCOME_UNKNOWN | A failure occurs after a write may have crossed the boundary | Reconcile the original operation only; zero automatic retries |
| PROCESS_FAILED | Fusion reports terminal loader failure | Preserve process detail/log and diagnose before any new approved operation |
| CONTRACT_INCOMPLETE | Loader success lacks the required exact business state | Preserve evidence and review the contract; do not replay |
| PARTIAL_COMMIT | Earlier requests or individual effects within a registered DAT succeeded while others failed or remain unverified | Reconcile each submitted effect, preserve successes, and require a fresh plan/approval before recovery; never replay the whole packet |
| SECRET_EXPOSURE | Sensitive material entered persistent output | Stop, redact/remove, and follow security handling |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation or lookup blocker | Business field or scope, result category, safe reason, and the next corrective action |
| Compound request classification | Each normalized business operation, its Supported, UNSUPPORTED, NOT_APPLICABLE, ALREADY_SATISFIED, or proof-required disposition, and which operation will reach approval first; show no IDs, links, source keys, or transport values |
| Approval-required result | Use the complete authoritative core/data-loader Markdown report verbatim; keep the task preview and artifact digest internal and do not add task-local output |
| Loader timeout or unavailable status | Return the complete authoritative core/data-loader helper report verbatim; add no task-local fields or restyling |
| Loader failure | Return the complete authoritative core/data-loader helper report verbatim; preserve task-specific evidence internally and add no task-local output |
| Reconciliation result | Business-facing expected versus observed values and final classification; keep IDs, source keys, links, credentials, and token data internal |
| Explicitly requested task-owned diagnostic file | Persist only the requested sanitized task-validation facts when the requester names a specific output file; never create or augment a core loader report or run artifact |

## Conversational Continuation

| Situation | What Happens Next |
|---|---|
| The request supplies LDG, component, new name, reference context, journey, and Display in Overview | Reuse every supplied business value, normalize the compound request, run all permitted read-only preflights, and disclose unsupported portions without asking the user to repeat values or say "continue." |
| One user-owned business choice remains unresolved | Ask only for that next meaningful business choice. After the answer, resume the queued read-only work automatically. Never request a surrogate ID, child ID, generated source key, link, or transport value. |
| Reporting-establishment retention is unresolved and other units exist | Show their resolved business labels and ask one choice: Keep the other units and include the requested unit, or use only the requested unit? If it is already assigned, describe the first option as keeping the current set. Disclose any All-to-Specific mode change. Refer to the requested label already supplied; do not ask for it again or offer a default selection. |
| The user answers the retain-or-replace question | Apply the intent mapping in ora_input_validation.md, retain the original business inputs and other queued operations, refresh affected reads, and resume preparation without asking to continue. Keep that explicit intent across later stages while resolving fresh keys. Only a changed or ambiguous user intent needs another choice; unexpected state changes follow STALE_PLAN handling. The answer is not load approval. |
| Fresh current-state classification shows an individual requested change is already satisfied | Report that business outcome as already satisfied and omit its rows and approval. Skip a satisfied rename; after resolved retention intent, skip an existing TRU association and an exact reference. Continue only remaining deltas. A satisfied assignment packet does not complete pending reference maintenance or replacement cleanup; if every outcome is satisfied, finish with no load or approval. |
| assign_reporting_establishment is selected with an optional missing Calculation Factor Reference | Reuse supplied labels and prepare only missing deltas in that registered packet. Do not ask for a native source owner. Replacement keeps reference work separate instead. A required rename remains first and separately approved; if no mutation is needed, report ALREADY_SATISFIED. |
| Parent maintenance and reference maintenance are both required | Prepare one parent operation first. Stop at its separate core approval gate and identify that a fresh child preflight and separate child approval remain queued after authoritative parent success and exact read-back. |
| An existing reference needs only Display in Overview changed and no native receipt is available | Automatically continue registered reference-update preflight using supplied labels and fresh current identity. Explain the Yes/No change and retained context/journey/sequence before core's separate approval; no source-owner question or duplicate Create. A blocked TRU portion does not erase this independent reference intent, or vice versa. |
| Removal accompanies other independent changes | Keep removal in its own destructive approval unit. Reuse supplied labels and continue read-only preparation; never fold rename, reference work or another deletion into it. |
| A child identity change is requested | Explain that it is not an in-place Update. Offer one exact Reference Delete approval first; only after authoritative success and absence reconciliation may a fresh Reference Create reach its own approval. |
| A supported operation reaches Task Hook readiness | Return the authoritative core/data-loader approval report exactly as required. The approval applies only to that session's captured source and validated packet; do not imply approval of another queued operation. |
| Core reports accepted initiation | Preserve the remaining queue but do not poll automatically. Where task-owned wording is permitted, identify the immediate next action as requesting status for that loader request; never append text to a core report that must be returned verbatim. |
| Authoritative status and separately requested business verification prove success | Reconcile that operation, then automatically refresh and prepare the next supported queued operation unless another user-owned choice or approval is required. |
| A write fails or its outcome is unknown | Stop later mutation, report PROCESS_FAILED or OUTCOME_UNKNOWN through the authoritative core flow, and identify reconciliation or diagnosis as the immediate next safe action. |

## Dispatch and Later Status Verification

The task hands its immutable unapproved plan to `core/data-loader` and adds no
task-local transport, upload, initiation, retry, polling, or output behavior.
Core owns approval rendering, retained in-memory source/plan verification, Task Hook
results, upload, initiation, and the accepted-initiation report. Do not retry
upload or initiation automatically, including after authentication or Run Book
rejection; follow core's failure and fresh-approval contract. Do not automatically poll after accepted
initiation. A later status request uses the core status workflow against the
original request and returns its helper report verbatim. After authoritative
loader success, a separate explicit business-verification request may apply
this task's exact read-back and return only the task reconciliation result; do
not prepend or append it to a core helper report. An uncertain write is never
replayed.

Task-owned responses always state whether a write is unprepared, awaiting
input, ready for a separate approval, initiated but unverified, reconciled, or
blocked, followed by the immediate permissible next action. This continuation
rule never overrides the core requirement to return authoritative approval,
initiation, status, timeout, or failure reports verbatim and never authorizes
automatic polling.

## Reconciliation Rules

| Operation | Authoritative Read-Back |
|---|---|
| create_parent | Require one intended loader row loaded and zero failed, then completely discover the exact Deduction Code plus LDG and issue the exact parent item GET. Compare component code, name, LDG, Component Group, Display Sequence, and all-tax-units behavior. |
| create_reference_t | Require one intended child row loaded and zero failed, then completely paginate the fresh child collection and require exactly one row matching parent, LDG, context, UsageType T, Sequence, and Display in Overview. Retain the generated identity and operation source key internally. |
| create_reference_c | Require one intended child row loaded and zero failed, then completely paginate the fresh child collection and require exactly one row matching parent, LDG, context, UsageType C, Sequence, and Display in Overview. Retain the generated identity and operation source key internally. |
| update_parent_name | Require one intended parent row loaded and zero failed, then completely discover the immutable Deduction Code plus LDG and issue the exact parent item GET. Require the requested new Component Name and confirm code, LDG, Component Group, Display Sequence, and all-tax-units behavior still match the approved pre-update snapshot. |
| update_parent_display_sequence | Require one intended parent row loaded and zero failed, then completely discover the immutable Deduction Code plus LDG and issue the exact parent item GET. Require the requested normalized Display Sequence and confirm code, name, LDG, Component Group, and all-tax-units behavior still match the approved snapshot. |
| update_parent_component_group | Require one intended parent row loaded and zero failed, then completely discover the immutable Deduction Code plus LDG and issue the exact parent item GET. Require the requested target Component Group and confirm code, name, LDG, Display Sequence, all-tax-units behavior, references, reporting-unit assignments, and related elements still match the approved snapshot. |
| update_reference_display_in_overview | Require one intended child row loaded and zero failed, then completely paginate the fresh child collection and require exactly one row with the same parent, LDG, context, journey, and Sequence and the requested Display in Overview value. |
| update_registered_reference_display | Require terminal loader success, exactly one loaded line, zero failed lines and complete zero-error diagnostics. Freshly resolve the parent by immutable code plus LDG and read complete preservation state. Require the same child surrogate and parent/LDG/context/journey/sequence with only NavigationUse changed to the requested value; no delete/recreate or extra child. Preserve every other parent field, sibling reference, reporting assignment, element and current group. Only fixed audit fields, target child version and parent version may change; corroborate joined parent versions. Missing evidence is CONTRACT_INCOMPLETE. |
| delete_reference | Require one intended child row loaded and zero failed, then completely paginate the fresh child collection and require zero rows for the deleted parent, LDG, context, and journey business key while the exact parent still resolves. |
| assign_reporting_establishment | Require terminal loader success, loaded-line count equal to the planned nonempty deltas, zero line/object errors, and all core diagnostic collections checked. Freshly discover the same parent by immutable code plus LDG and read complete references, assignments, elements and current group. Require UseAllTaxUnits=false, exactly one requested TRU assignment, and any requested reference with exact context, C journey, sequence and display choice. Verify only planned new child identities were added, every existing child and other assignment is unchanged, and all unrelated parent business fields are retained. |
| remove_reporting_establishment | Require terminal loader success, one loaded line, zero failed lines and complete zero-error diagnostics. Resolve parent and TRU afresh; require absence of both target business key and old DednReportUseId. Compare complete before/after parent, current group, references, elements and remaining assignments including identities; retain mode and all unrelated business fields. Missing evidence is CONTRACT_INCOMPLETE, never PASS. |
| delete_parent | Require one intended parent row loaded and zero failed, then completely paginate scoped component discovery and require zero exact Deduction Code plus LDG matches while the LDG collection remains readable. |

A mismatch after authoritative loader success is `CONTRACT_INCOMPLETE`. An
exact read-back moves the task reconciliation to `succeeded` and returns only
business-facing results. This is a separate read-only result, not an addition
to any core/data-loader helper report. No reconciliation read authorizes
another mutation.

### Registered preservation and partial results

Compare full before/after business records, not only counts. Do not require
zero existing siblings or a fixture-specific element count. Ignore only
server-owned audit fields and parent ObjectVersionNumber; retain immutable
identity and every business field. In related-element rows, ObjectVersionNumber
is the element's own version and must be unchanged. ObjectVersionNumberEO is a
read-only joined parent version (source DeductionElementTypeRestDVO); its change
is acceptable only when it agrees with the corresponding parent version before
and after. Never accept caller-defined field exclusions.

If parent mode or one child succeeded while another failed, report per-effect
outcomes as PARTIAL_COMMIT and stop. If loader success conflicts with expected
business state, return CONTRACT_INCOMPLETE. A matching count alone cannot prove
success. Do not promote a registered child's receipt into native source-key
provenance, and do not automatically replay POST rows.

## Offline Helper Contract

Run these local-only commands from the repository root:

```text
python -B pillars/hcm/global-payroll/calculation-cards-and-calculation-values/payroll-components/scripts/payroll_components_contract.py --help
python -B -X utf8 -m unittest discover -s pillars/hcm/global-payroll/calculation-cards-and-calculation-values/payroll-components/tests -v
```

The file-based CLI examples below are for offline fixtures and regression
checks, not live Task Hook source access. In a live core session use captured
native DAT text with the helper's in-memory validation function, or validate
captured structured records directly under **Core-Captured Validation Inputs**
in `ora_input_validation.md`. Do not write captured data or expected plans to
files, reread an original source, or serialize structured records merely to
invoke a DAT validator. Missing generated DAT/ZIP is not a readiness blocker.

`validate-dat --profile <profile> --dat <supplied-dat> --expected
<expected-row-json>` requires an exact ordered header, instruction, single row,
and values. The expected JSON object must be independently derived from the
governed plan rather than parsed from the DAT under test.

For the registered profile, `plan_registered_assignment(state, request)` takes
the full parent and `references`, `reporting_units`, `related_elements`, and
`groups` arrays, with an explicit `complete` flag for each and for `parent`.
These are current scoped resolver results, never partial projections. The
resolved request supplies `tax_unit_id`, additive intent when needed, and an
optional reference with `ContextId`, `Sequence`, and `NavigationUse`.
Do not derive this independent expected plan from the DAT being validated.
`validate-registered-dat --dat <fixture-dat> --expected <fixture-plan-json>`
checks exactly the required one-to-three rows and preserves separate native
validation. `reconcile-registered-assignment --evidence <normalized-json>` takes
complete `before`, `after`, and `request` plus the authoritative `loader`
receipt (`success`, `diagnostics_complete`, `loaded_lines`, `failed_lines`,
`error_count`). It verifies the selected deltas and all preserved collections.
Carry any `reference_followup` back into the compound queue; PASS describes
this packet only, not pending reference maintenance.

For `update_registered_reference_display`, use `plan_registered_reference_update`
with full current state and the resolved ContextId, UsageType, requested
NavigationUse and optional explicit Sequence. Use
`validate_registered_reference_contract` for independently normalized current
metadata/configuration facts and `validate_registered_dat` for captured native
DAT; validate captured structured records directly without serializing them.
`reconcile-registered-reference-update --evidence <offline-fixture-json>` calls
`reconcile_registered_reference_update` with complete before/after, request and
the same loader-diagnostic receipt shape above. The completed live proofs and
preservation guarantees are recorded in
[Registered Reference Display Update Design Rules](ora_design_enforcement.md#registered-reference-display-update-design-rules).
Offline PASS or graph readiness does not replace current registration validation,
execution approval, or the new operation's loader and REST reconciliation.

`reconcile-registered-removal --evidence <normalized-json>` uses complete
before/after snapshots and authoritative loader evidence plus an explicit
removal request with the freshly resolved tax_unit_id. Use
`plan_registered_removal` for the independent one-row plan and
`validate-registered-dat` for its exact DELETE representation. It rejects
missing snapshots, wrong-target deletion, changed parents/siblings, extra
children and incomplete diagnostics; it cannot upgrade the historical partial
preservation evidence to a full PASS. Reference rows must retain a resolved
identity with agreeing aliases; related elements must retain ElementTypeId
and their own ObjectVersionNumber. Equal partial snapshots are not proof.

`reconcile-reference-update --evidence <normalized-json>` requires one exact
business-key target, unchanged sequence and siblings, and the requested Display
in Overview value. `reconcile-reference-delete --evidence <normalized-json>`
requires one unambiguous before target, its complete absence afterward, a
retained parent, and unchanged siblings. The helper reads only caller-supplied
files, returns stable codes without echoing business values, and performs no
authentication, Fusion request, archive write, approval, initiation, or
polling. Its pass result never authorizes a live action.

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Target or reference is unresolved | Do not author a DAT, fabricate an ID, or ask the user for a surrogate ID. |
| The live core session, captured-source/plan integrity, internal preview, or required approval is absent, changed, or stale | Do not upload or initiate Data Loader. Cancel or replace the session under core policy and obtain fresh validation and approval; never recover a persisted approval. |
| A write response is uncertain | Do not replay upload or initiation automatically. |
| Product REST or historical HAR shows a write shape | Do not use it as a mutation fallback for this task. |
| Current metadata includes additional fields or actions | Do not broaden the supported-write allowlist automatically. |
| An unexpected field is supplied | Do not silently strip it; classify and disclose the blocker. |
| A compound request contains more than one approval unit | Do not combine native rename or unrelated operations with the registered packet. Only assign_reporting_establishment may combine its explicitly declared mode/association/optional-reference deltas; never claim atomic rollback. |
| One compound portion is unsupported or already satisfied | Do not discard, re-ask, or silently ignore the independent supported portions. |
| A token, credential, cookie, CSRF value, or session file is encountered | Do not print, inspect, copy, or persist its contents. |

## Replacement and All-Mode Verification

| Situation | What Should Happen |
|---|---|
| Complete replacement or All request | Continue permitted discovery and prepare only the next pending packet. Do not wait for "continue" between read-only steps; stop at a missing choice, blocker, core approval or core status boundary. |
| A stage loaded successfully | Success of that load is not completion of the whole request. On requested verification reconcile exact effects and full preserved state, then freshly plan the next stage. Never automatically poll after initiation. |
| Stage failed or outcome is unknown | Stop subsequent writes. Report verified completed stages, the actual intermediate mode/set and remaining work. Reconcile before any separately approved recovery; do not replay the whole workflow or automatically undo successes. |
| Full before-state or preceding after-state is missing | CONTRACT_INCOMPLETE; do not reconstruct history from current counts or proceed to the next removal. |
| Fresh state differs from preceding verified state | STALE_PLAN; disclose the difference, invalidate the next plan and require a fresh scoped plan/approval. Do not silently delete a newly appeared assignment. |
| set_all_tax_reporting_units readback | Require terminal success, one loaded line, zero failed/error lines and complete core diagnostics. Fresh exact parent and complete collections must show only UseAllTaxUnits changing to true, zero assignments before/after, retained parent identity and all unrelated business fields/references/elements/current group unchanged. Use fixed audit exclusions and corroborate joined parent version fields, never caller-selected exclusions. |
| Final high-level readback | Require exact final set/mode and per-stage preservation. Do not report replacement complete after add, or All complete after final removal while the mode is still Specific ones. |

Use plan_reporting_transition to select only the next packet;
reconcile_reporting_transition_step selects its actual reconciler and reports
whether the overall intent is complete. advance_reporting_transition requires
the previous full evidence, fresh complete state and re-resolved intent before
planning another load. set_all_tax_reporting_units uses
reconcile_registered_all. These are offline comparisons, not external clients
or approval services; live metadata, identities, diagnostics and pagination
remain workflow responsibilities. Ordinary task routes need no fixture waiver.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCOMP.EXECUTION_GATE | decision | 11 | execution_gate | read_only_ready->PCOMP.DONE_READ_ONLY;already_satisfied->PCOMP.DONE_ALREADY_SATISFIED;controlled_create_plan_ready->PCOMP.READY_FOR_CONFIRMATION;controlled_update_plan_ready->PCOMP.READY_FOR_UPDATE_CONFIRMATION;controlled_delete_plan_ready->PCOMP.READY_FOR_DELETE_CONFIRMATION;registered_plan_ready->PCOMP.READY_FOR_REGISTERED_CONFIRMATION;registered_removal_ready->PCOMP.READY_FOR_REMOVAL_CONFIRMATION;registered_all_ready->PCOMP.READY_FOR_ALL_CONFIRMATION;registered_reference_update_ready->PCOMP.READY_FOR_REFERENCE_UPDATE_CONFIRMATION;registered_reference_delete_ready->PCOMP.READY_FOR_REFERENCE_DELETE_CONFIRMATION;blocked->PCOMP.HANDLE_ERROR | none | stop | Read-only/no-op validation completed, or the selected native/registered contract and its design checks completed; never let the native terminal authorize registered rows |
| PCOMP.HANDLE_ERROR | step | 12 | error_handler | disclosed->PCOMP.RETURN_ISSUES | none | continue | A prior node reports a blocking or failed outcome |
| PCOMP.READY_FOR_CONFIRMATION | terminal | 13 | terminal | none | PCOMP.EXECUTION_GATE | continue | A supported Create packet's captured source passed Task Hook validation and is returned to core/data-loader for its approval lifecycle |
| PCOMP.DONE_READ_ONLY | terminal | 14 | terminal | none | PCOMP.EXECUTION_GATE | continue | A requested read or reconciliation is complete |
| PCOMP.RETURN_ISSUES | terminal | 15 | terminal | none | none | continue | Blocking or failure details are safely disclosed |
| PCOMP.READY_FOR_UPDATE_CONFIRMATION | terminal | 16 | terminal | none | PCOMP.EXECUTION_GATE | continue | A supported parent-field or reference Display in Overview Update/Correct packet's captured source passed Task Hook validation and is returned to core/data-loader for its approval lifecycle |
| PCOMP.READY_FOR_DELETE_CONFIRMATION | terminal | 17 | terminal | none | PCOMP.EXECUTION_GATE | continue | A supported guarded Reference Delete or Parent Delete packet's captured source passed Task Hook validation and is returned to core/data-loader for its destructive approval lifecycle |
| PCOMP.RELEASE_BLOCKED | terminal | 23 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| PCOMP.READY_FOR_REGISTERED_CONFIRMATION | terminal | 18 | terminal | none | PCOMP.EXECUTION_GATE | continue | Only the nonempty assign_reporting_establishment packet passed registered Task Hook checks; return to core/data-loader for its separate approval lifecycle |
| PCOMP.READY_FOR_REMOVAL_CONFIRMATION | terminal | 20 | terminal | none | PCOMP.EXECUTION_GATE | continue | One remove_reporting_establishment row passed removal-specific Task Hook checks; return to core for separate destructive approval, not execution |
| PCOMP.DONE_ALREADY_SATISFIED | terminal | 19 | terminal | none | PCOMP.EXECUTION_GATE | continue | Current reads prove no delta for this approval unit; prepare no archive or approval and keep separately queued work pending |
| PCOMP.READY_FOR_ALL_CONFIRMATION | terminal | 21 | terminal | none | PCOMP.EXECUTION_GATE | continue | Only the final parent-only set_all_tax_reporting_units packet passed its registered contract and zero-assignment preservation gates; return to core for separate approval, not execution |
| PCOMP.READY_FOR_REFERENCE_UPDATE_CONFIRMATION | terminal | 22 | terminal | none | PCOMP.EXECUTION_GATE | continue | Only update_registered_reference_display passed its current registered key/PATCH/payload contract and full-state preservation gates; return its captured child-only packet to core for separate approval, not execution |

## Registered Reference Delete Failures and Reconciliation

Missing native Create provenance selects delete_registered_reference; it is not
PCOMP_HDL_ROUTE_FROZEN. Missing or incompatible current registered DELETE
configuration is CATALOG_MISMATCH. Zero targets is NOT_FOUND, multiple targets
or incomplete/wrong-scope reads is CATALOG_MISMATCH, and freshness disagreement
is STALE_PLAN. Stop before approval for these blockers. Never substitute direct
REST, generate source keys, replay a previous request or automatically recreate.

reconcile-registered-reference-delete --evidence <normalized-json> checks
complete before/after, request and terminal loader diagnostics using
reconcile_registered_reference_delete. Require exactly one loaded line, zero
failures/errors, absence of both current identity and business key, unchanged
parent business values/mode, reporting assignments, sibling references, elements
and group. Missing evidence is CONTRACT_INCOMPLETE, not success based on counts.

## Registered Reference Delete Handoff

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCOMP.READY_FOR_REFERENCE_DELETE_CONFIRMATION | terminal | 24 | terminal | none | PCOMP.EXECUTION_GATE | continue | Only delete_registered_reference passed its current published child-item DELETE contract, fresh exact target and full preservation gates; return one captured child-only packet to core/data-loader for separate destructive approval, not execution |
