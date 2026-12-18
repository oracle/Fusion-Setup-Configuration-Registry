# Assignment design enforcement

For `update`, select [Data Loader profile edits](../references/data-loader-edit.md); for `cancel`, select [Data Loader profile cancellation](../references/data-loader-cancel.md). Both use the task-local `profile_edit_loader.evaluate` branch before the creation checks below. It evaluates current operation-specific lifecycle rules and exact Core-captured rows without calling or waiving the sibling create-only scope guard. Explicitly requested direct REST lifecycle operations retain their separate declared route and approval. Creation and other selected legacy operations retain their existing rules.

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Keep full requested operation/audience and classify gaps |
| 2 | Readiness | Require complete task contract, current identities, native mapping and privileges |
| 3 | Preview | Delegate source capture and the immutable approval boundary to Core |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any prepared load | Blocking | resolve_assignment_loader_schema | Target, exact registration/template, task mapping, payload shape or current evidence is unqualified | Resolve the declared contract before preview; keep unsupported rows visible | No |
| Per-profile input scope | Blocking |  | A selected create lacks finished per-profile answers, reused values without explicit field/target confirmation, or the original live ProfileIntake review no longer matches | Follow ../../references/friendly-intake.md; ask for that profile or confirm the concrete shared values and exact profiles, then rebuild its proposal. Carry the same ledger across split proposals/loads and preserve separate audience drafts | No |
| Processing rule supplied | Blocking | resolve_assignment_processing_mapping | The source external REST code and current loader/Describe metadata disagree | Obtain qualified serialization evidence; never truncate or substitute an internal flag | No |
| Mutation dispatch only | Blocking |  | No current immutable Core preview and required approval at dispatch | Task-rule validation and local Test precede preview and require no approval. After rules pass, use the exact Core preview/session and obtain authenticated human approval before dispatch; no write from validation and no source reread after approval | No |
| Multiple profile creates | Blocking | resolve_assignment_loader_schema | A captured group repeats a resolved learning item, recipient type/ID or native LOCAL source keys, differs from its planned complete population, or silently omits requested profiles | Apply ../../references/profile-batch-contract.md; retain the full proposal, capture disjoint groups separately and obtain approval for each exact live preview. Submit sequentially and reconcile original receipts before advancing. At live preview and dispatch, shared-item processing_dependencies also require validate_processing_barrier with current qualified Core job and business evidence; a loader receipt or fabricated completion flag cannot release a later same-item group. Missing active-item coverage blocks it; no automatic replay. For local preparation/Test, call local_preparation_requirements and record this processing gate as deferred to execution while fully validating every group; do not claim processing success or waive the live gate. | No |
| Person-list attachment | Blocking | resolve_assignment_person_list | Any unresolved entry, changed bytes, numeric FILE staging key, supplied AttachedDocumentId, unsupported current text LOCAL/PARENT mapping/type/length, contradictory exposed payload flag, invalid optional mapping evidence, or unverified tenant file policy | Apply validate_file_staging_key before preparation and on exact Core capture. Require ORA_VARCHAR links of at least 17 characters and a retained nonnumeric token, repeated exactly for the attachment parent. Omit generated attachment IDs. Missing public payload flags, local history or deployment confirmation do not block ordinary creation; if a deployment includes the token in a numeric ID field the import must fail rather than save it. Keep Data Loader capture/preview/approval and full result checks; no numeric or direct REST fallback | No |
| Existing Worker filtered list | Blocking | resolve_assignment_filtered_list | Missing, stale, wrong-kind or changed list/access evidence; wrong native type/ID or parent; missing retained context or altered whole Core capture | Follow the selected worker-filtered-list-contract.md or learning-filtered-list-contract.md. Keep exact action/category evidence and native dynamic criteria; strict population does not replace reference checks. Require complete post-processing union readback; no replay on drift | No |
| Existing Learning filtered list | Blocking | resolve_assignment_learning_filtered_list | Missing, stale, wrong-kind or changed list/access evidence; wrong native type/ID or parent; missing retained context or altered whole Core capture | Follow the selected worker-filtered-list-contract.md or learning-filtered-list-contract.md. Keep exact action/category evidence and native dynamic criteria; strict population does not replace reference checks. Require complete post-processing union readback; no replay on drift | No |
| Existing Analysis report criteria | Blocking | resolve_assignment_analysis_report | Missing or changed exact report/folder/catalog metadata, stale/denied reference, caller destination ID/number, incompatible name-only loader mapping, missing retained context or changed whole Core capture | Follow ../../references/analysis-report-qualification.md even for one report. Retain the native dynamic name; disclose unverified execution/advance population on the released route. Explicit strict preview requires secured complete PersonID evidence and never falls back after failure. Require receipt-bound terminal processing, complete saved names/generated IDs and learner union readback; no future-cycle claim | No |
| Existing User Group | Blocking | resolve_assignment_user_group | Missing/ambiguous/inaccessible group, an empty overall audience or unsettled membership, stale/changed evidence, wrong group ID/number or parent mapping, missing retained capture, or an attempted group-to-people conversion | Follow ../../references/user-group-contract.md; show title/number/count, retain native group criteria for Continuous, refresh current group evidence before capture and check complete learner union afterward. Route missing dependency CUSTOM_MANAGE_USER_GROUPS to its Learning Audience owner; do not create or silently replace the group | No |
| Hierarchy generated identity | Blocking | resolve_assignment_loader_schema | A new manager-hierarchy source supplies assignmentProfileCriteriaId, changes the selected audience into a file/group, or lacks current manager and parent import-key mapping | Use the hierarchy adapter; omit the generated criterion ID for this no-attachment create and keep the exact manager hierarchy. Correct and recapture before Core preview | No |
| Catalog family | Blocking | resolve_assignment_learning_item | Independent item identity, eligible owner state or profile-family mapping disagrees with captured fields | Keep the selected course/path/self-paced/Event family under the Event-specific Once and Required-deadline contract and correct exact identity; omit derived/read-only profile type | No |
| Required due rules | Blocking | resolve_assignment_due_lookups | Initial or applicable subsequent-run due group is absent, mixed, invalid or unsupported by current LOVs | Capture explicit dates or positive relative quantity/units; do not infer defaults | No |
| Population evidence | Blocking |  | The selected route lacks its evidence: strict/explicit advance-count request without complete secured population, released native hierarchy without fresh exact scoped manager, a mixed profile lacking retained CapturedMixedAudience/current per-source observations/exact whole Core capture, or a duplicate/changed criterion. A failed/empty/stale preview cannot be discarded | Follow ../../references/released-create-compatibility.md and ../../references/profile-audience-preparation.md. Ordinary single or mixed Directs/Org retains Fusion expansion with a partial-requirements warning, unknown advance count and mandatory full after-processing readback. Mixed Person/FILE/Directs/Org follows ../../references/mixed-audience-contract.md: keep one root and every attachment/criterion, preserve cross-method overlap and check the combined native union rather than adding criterion counts. No Core waiver or approval bypass; other missing providers stay blocked | No |
| Renewal/validity/prior configuration | Blocking | resolve_assignment_configuration_choices | Missing structured models/current writable schema/fresh exact choices, invalid UI timeline, explicit native conflict, changed context or configuration mismatch in actual Core capture | Follow ../../references/profile-renewal-business-rules.md; retain preparation privately, bind exact source roots, validate age/integrity and compare the exact selected batch before Core preview. Historical expectations are readback-only, not approval. Missing target evidence cannot be replaced by source snapshots | No |
| Unknown executable behavior | Blocking |  | The selected operation/audience is not released by validate_execution_scope or lacks its required current contract | Return the named scope/provider blocker. Unselected inline-list gaps do not block a qualified file create; source presence does not qualify an unsupported operation | No |
| Current target incident | Blocking when applicable and unresolved |  | Current attributable incident evidence matches the selected target and demonstrated affected scope, with neither verified recovery nor eligibility for one post-fix verification under the canonical policy | Follow [target incident and requalification](../../references/target-incident-requalification.md). Historical ORA_ERROR placeholders alone are not a family-wide create ban. Verified matching deployment permits one isolated current request through all normal checks and Core approval with the limitation disclosed. Preserve unidentified outcomes as UNVERIFIED; release only the scope supported by complete successful learner reconciliation. Hold other affected submissions while that verification is unresolved; never replay an earlier load | No |
| Cancellation/processing | Blocking | resolve_assignment_profile | Ordinary edit, cancellation, process action and resulting job/outcome are conflated | Use separate lifecycle contracts and do not substitute profile DELETE or another ESS submission | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_assignment_filtered_list | Single or mixed Worker list | Fresh kind-matched list and selection access, retained context, exact native capture and complete post-processing union | ora_reference_lookups.md |
| resolve_assignment_learning_filtered_list | Single or mixed Learning list | Fresh kind-matched list and selection access, retained context, exact native capture and complete post-processing union | ora_reference_lookups.md |
| resolve_assignment_loader_schema | Any load | Current exact native object/section/operation mapping | ora_reference_lookups.md |
| resolve_assignment_analysis_report | Single or mixed report audience | Fresh exact folder/name/metadata, native name-only mapping and selected population-policy evidence; complete post-processing readback | ora_reference_lookups.md |
| resolve_assignment_user_group | Single or mixed User Group audience | Current exact group, title/number/count, complete processed membership, nonempty overall audience and private-manager rights; missing dependency owner | ora_reference_lookups.md |
| resolve_assignment_processing_mapping | Create/update | Qualified external rule serialization and exact loader identity/criteria mapping | ora_reference_lookups.md |
| resolve_assignment_learning_item | Catalog create | Exact eligible owner-resource identity and profile family | ora_reference_lookups.md |
| resolve_assignment_due_lookups | Required create or supplied due fields | Current exact mode/unit codes and complete date groups | ora_reference_lookups.md |
| resolve_assignment_configuration_choices | Renewal/validity/prior configuration | Current writable Describe, complete scoped applicable code sets and observation times for every selected configuration group | ora_reference_lookups.md |
| resolve_assignment_configuration_readback | Post-load configuration or target acceptance review | Original captured expectation, exact saved profile and complete current requested settings; retain separate criterion/learner verification and any unresolved target hold | ora_reference_lookups.md |
| resolve_assignment_profile | Non-create and processing | One current profile, item link and state | ora_reference_lookups.md |
| resolve_assignment_person_list | Person-file audience create | Fully resolved captured file, exact attachment fields, current native linkage and expected learner set | ora_reference_lookups.md |

For Continuous creates, apply ../../references/profile-processing-frequency.md:
require current writable schema and complete fresh frequency choices; resolve
explicit input or validated Default with origin; bind/check frequency_preparation
against the actual Core captured root before preview and verify the saved
frequency/mode after loading. Missing, stale, invalid or mismatched evidence
blocks. Once/Events reject explicit frequency. Apply ../../references/profile-evaluate-as.md separately: resolve self or explicit
evaluator with the secured V2 scope before audience preparation, require fresh
matching evaluator/audience context and compare runAsPersonId/processingRule in
the actual selected Core capture. Changing evaluator requires new audience
evidence and revised review. Verify the receipt-bound saved evaluator after load;
selectable evaluator is not proof of secured recipient-population parity.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAP.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->LAP.CHECK_EXECUTION;blocked->LAP.RETURN_ISSUES | LAP.APPLY_DEFAULTS | stop | Selected task request; apply only the documented operation and conditional rules |

## Worker and Learning filtered-list capture

Selection access uses the backend role/audit preflight, not a rendered UI option.
Retain the source-mapped assessment warning and verified-grant/deployment flags
through the exact Core preview. List access remains independent. Validate fresh
same-context evidence locally; task rules never call SCIM or any external service.

For ORA_WORKER_ASGN_FLTRD_LST or ORA_LEARNER_ASGN_FLTRD_LST, require the retained CapturedMixedAudience and fresh
kind-matched worker-filtered-list-contract.md or learning-filtered-list-contract.md identity/access observations, even for one list
and even when a strict population preview passes. Verify the exact complete Core
capture through bind_capture. Preserve native type/ListId and parent import key;
omit generated criterion IDs and do not serialize dynamic membership as persons
or a file. A clean validate_execution_scope is not permission evidence. Existing
Core preview/approval remains authoritative.

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.
