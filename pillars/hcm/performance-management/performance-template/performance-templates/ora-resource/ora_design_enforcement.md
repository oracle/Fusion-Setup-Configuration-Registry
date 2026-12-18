# Performance Templates Design Enforcement

Execution policy: [FSM writes and read-only REST](ora_rest_execution.md).
REST names and metadata below describe reference/read projections; they do not
authorize resource writes. Apply creation/update rules to the validated FSM
archive and use the owning setup task for related-resource imports.

Sources: [REST resource and field guidance](../../performance-template-rest-source-contract.md) and existing setup guidance. Verify UI-only restrictions for the target release and environment.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Enforce lifecycle state | Reject operations blocked by in-use, documents/periods, read-only, ESS, permission, or child-reference state. |
| 2 | Enforce root and child shape | Allow only fields supported by the exported FSM schema; reject technical, derived, stale, and display-only values. |
| 3 | Enforce parent and feature dependencies | Apply process-flow/role, ratings, participant, matrix-manager, section/item, questionnaire, dynamic-skills, date, and content/profile dependencies. |
| 4 | Enforce dependent-field invariants | Re-evaluate every applicable dependent relationship after normalization. A bypass request or residual contradiction blocks the run. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Profile updates or compensation consumption would be newly enabled | Error | | The approved design does not explicitly enable the specific downstream update/consumption | Preserve submitted values and obtain the specific design decision before enabling the feature; selecting a profile source, rating model or graph dependency is not consent | Only the explicitly approved proposal through the existing workflow |
| A PMDOC01-PMDOC12 use condition matches the requested template design | Recommendation | | Optional advice does not block a valid Keep or Skip decision; independent product and execution constraints still apply | Evaluate the applicable Best-practice Recommendations and linked owning definitions using the Product Recommendation contract below before the existing preview; revalidate any accepted proposal changes | Proposal changes only after Apply; never execution approval |
| Any mutation request | Error | inspect_template_rest_metadata | The archive contains columns or identities unsupported by the exported FSM schema or violates the generated-ID and lineage rules | Remove disallowed attributes and validate the FSM archive | Yes |
| A template, role, section, role action, period, or questionnaire is changed or deleted | Error | read_template_by_id | In-use, document, period, role-action, ESS, permission, or read-only state blocks the requested lifecycle operation | Stop or select an operation permitted by the current lifecycle state | Yes |
| A process flow is selected | Error | resolve_active_process_flow | The selected process flow does not contain the required task or is not eligible under resolve_active_process_flow | Resolve the process flow through its documented lookup, then select a compatible flow | Yes |
| Calculated-ratings-only is explicitly requested and the process-flow REST projection omits `IncludeTalentReviewCalibFlag` | Continue with server validation | resolve_active_process_flow | The flow passes resolve_active_process_flow, the exported FSM schema supports the field, and every calculated-only section and role-action reset is included | Preserve the explicit request; do not infer the hidden flag as `N`. Import only after the normal FSM validation and core.data-loader approval gate. Treat a definite Fusion validation rejection as authoritative and reconcile any ambiguous response before another effect. | No |
| A new template definition or FSM package is created | Error | resolve_performance_role | No template-role record is present | Add at least one valid template-role record before validation or import | Yes |
| Two or more section weights or overall-calculation memberships change together | Route to validated FSM archive | read_template_by_id | Independent REST PATCH requests expose an intermediate section-weight total that Fusion rejects, or can commit only part of the intended calculation graph | Read every affected section and preserved sibling, materialize the complete final section set with included weights totaling 100 and excluded sections explicitly outside the calculation, validate one FSM archive, import once under the normal approval gate, wait for terminal completion, and verify the full saved graph | Yes |
| A manager, worker, or participant role is selected | Error | resolve_performance_role | The role is not effective or is incompatible with the configured process flow and role set | Resolve the role through its documented lookup, then correct the incompatible combination | Yes |
| A role absent from an existing template must also participate in one or more sections | Route to validated FSM archive | resolve_template_role_action_context | The REST template-role and role-action child creates would split a required atomic graph, and the role action cannot bind until Fusion generates `TmplRoleId` | Obtain the exact section choice before any write. Materialize the role and role-action rows in one validated FSM graph, preserve required sibling rows, import once under the normal approval gate, and verify terminal saved state. Do not probe with an isolated role POST. | Yes |
| An existing template role and its last section action are removed | Execution-route blocker | read_template_by_id | REST deletion and atomic batches are disabled; FSM import is merge-only | Stop; do not claim omitted rows were deleted or call atomic_role_delete. Require a separately supported non-REST deletion workflow. | No |
| A template section is configured | Error | resolve_template_section | The section doesn't pass resolve_template_section, or supplied values attempt to replace inherited attributes outside documented overrides | Select a Section Definition eligible under its resolver and apply only valid dependent overrides | Yes |
| Calculated ratings or section calculations are configured | Error | read_template_by_id | Rating, rounding, mapping, section-rating, calculated-only, or manual-rating values are inconsistent with parent settings | Correct the dependent rating configuration and remove stale values | Yes |
| Any documented dependent-field rule applies | Error | | The normalized payload retains a contradictory dependent value, or a request asks to bypass the rule. | Apply the documented reset and re-evaluate all applicable relationships. If any invariant remains unsatisfied, stop before preview, approval, import, or mutation; no request or approval can waive it. | Yes, only by making the payload compliant |
| A section, item, or role action is configured | Error | resolve_template_role_action_context | A template section has no role action, a role action references a user role absent from template roles, or its FSM `UserRoleTypeCode` is not `WORKER`, `MANAGER`, or `PARTICIPANT`; read verification uses the owning template's `TmplRoleId` | Add a role action for every section and correct its template-role linkage and role type before validation; use the exported FSM role keys | Yes |
| A period or period child is configured | Error | read_template_by_id | Dates, duplicate document types/questionnaires, due dates, availability/calibration, or Anytime restrictions are violated | Correct period fields and child rows before retrying validation | Yes |
| Goal synchronization visibility, defaults or changes are evaluated | Error | resolve_template_feature_profiles | Required effective profiles are unverified, or a requested change violates the General/Process edit gates below | Read ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED, ORA_HRA_SYNCHRONIZED_GOALS, HRA_PERFORMANCE_DOCUMENT_RESPONSIVE_ENABLED and HRG_GOALS_RESPONSIVE_ENABLED only for this branch. UI visibility is Redwood=Y OR (both responsive profiles=Y AND (synchronized-goals=Y OR existing EnableSyncFlag=true)); new-template EnableSyncFlag defaults from Redwood. Block edits when periods or sections exist, synchronized-goals is not Y, or Redwood=Y. Preserve unchanged values; visibility alone is not a blanket prohibition. Do not turn on all profiles automatically | Only through the owning profile task for a requested configuration change |
| Check-in/requested-feedback display, manager selection, participant controls, comments or role-action behavior depends on responsive features | Error | resolve_template_feature_profiles | The applicable responsive profile evidence is missing or requested feature prerequisites cannot be verified | Read HRA_PERFORMANCE_RESPONSIVE_ENABLED and HRA_PERFORMANCE_DOCUMENT_RESPONSIVE_ENABLED for check-in/requested-feedback and manager-selection context. The two display regions require both Y; manager-selection UI also depends on template type and worker/manager roles. Read document-responsive alone for matrix-manager controls, comments and role-action restrictions. Apply the exact source branch, not a universal Y gate | Requested profile changes belong to the profile owner |
| Goal content is added, deleted or copied from a section | Error | resolve_template_feature_profiles | GOAL or ORA_DEVGOAL content editing requires HRG_USE_GOAL_MANAGEMENT but its effective value is N or unverified | Require HRG_USE_GOAL_MANAGEMENT=Y for these operations; unrelated competency content does not require this profile | Requested profile changes belong to the profile owner |
| Dynamic Skills section is requested | Error | resolve_dynamic_skill_subscriptions | Redwood or skills-enrichment is not Y or unverified, or the matching HRA/CONN subscription pair cannot be resolved | Require ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED=Y and ORA_HRT_SKILLS_ENRICHMENT_ENABLED=Y through resolve_template_feature_profiles, plus the same verified SectionId for both subscribers. Recheck all evidence after any provider configuration change | Only supported owning-task changes; never fabricate a subscription |
| Period calibration share-lock behavior is requested | Error | resolve_template_feature_profiles | ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED or process-flow AllowShareLockForCalibFlag is unverified | The UI exposes LockMgrShareForCalibFlag when the process flow allows it and the effective calibration-status profile is N. Y selects the other calibration behavior; never require Y merely because this is a profile dependency. Do not silently clear existing values when a control is hidden | Review the exact requested configuration |
| Writing-assistant inheritance or display is relevant | Error | resolve_template_feature_profiles | Required Redwood effective value is unverified | UseWritingAssistantFlag is inherited/displayed in the inspected source when ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED is not Y. Do not apply a create default to an unchanged update | Preserve explicit choices and existing values |
| A questionnaire section includes scoring | Error | resolve_questionnaire | The chosen questionnaire is not a verified active latest non-template Performance questionnaire with ScoredFlag=true | Select a scored questionnaire or route requested creation to Questionnaires; verify its version and scoring before assignment | Through the owning questionnaire workflow |
| Profile content or qualifiers use enhanced-profile behavior | Error | resolve_profile_capability | Capability, section parentage or applicable qualifier-set membership is unverified | Use the verified capability to select section-specific qualifiers and the appropriate content source; do not substitute a generic EVAL_TYPE set for an enhanced-profile section | Correct the reference or request supported owner setup |

## General and Process Edit Gates

Run `scripts/validate_general_process.py` at PT.PREFLIGHT_GENERAL_PROCESS,
after the declared reads and before dependent defaults or archive preparation.
It is a local check, not a Fusion client. Apply these gates to actual requested
changes against fresh current state, not to unchanged fields preserved in the
complete FSM archive. Missing child collections are not empty collections.
Creation may configure root flags before adding its new sections and periods.
InUseFlag alone never freezes the entire template. Do not erase unrelated
changes, silently drop blocked fields, or attempt an import to test a known lock.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| General or Process changes are requested | Error | read_template_by_id | A known access/permission denial, missing authenticated-access evidence when manage permission is unknown, or unverified applicable current state | Apply the authenticated-access policy in ora_input_validation.md and fully paginated reads; read success does not prove write permission | Yes |
| TemplateTypeCode, DateFrom or ProcessFlowId changes | Error | read_template_by_id | An existing template has any document period | Stop before archive preparation and identify the field and existing-period lock | No |
| DocumentTypeId changes | Error | read_template_by_id | DocumentExistsFlag is true | Explain that existing performance documents lock document-type selection | No |
| EnableSyncFlag, CalculateRatingsFlag or UseCalculatedRatingsOnlyFlag changes | Error | read_template_by_id | An existing template has any section or document period | Stop before defaulting; these root controls must be configured before their dependent structure exists | No |
| Calculated-only is enabled | Error | resolve_active_process_flow | CalculateRatingsFlag is not true, or verified IncludeTalentReviewCalibFlag is true | Require calculation and disable calculated-only when calibration is included. Preserve the existing omitted-calibration-field exception above; absence is not false | Yes |
| Per-role calculated-rating display changes | Error | resolve_process_flow_role_context | Enabling display without calculation or its role; independently disabling a configured role's display under calculated-only mode | Apply derived visibility when enabling calculated-only; otherwise require the relevant worker, manager, participant or matrix-participant role | Yes |
| Worker/manager selection or participant role identity changes | Error | read_template_by_id | Documents exist or the old role is referenced by section role actions; adding a participant also blocks when periods exist | Report the dependency; allow permitted numeric limit edits without replacing the role identity. Existing unsupported-deletion policy remains authoritative | No |
| DigitalSignatureFlag changes | Error | resolve_active_process_flow | Periods exist, or enabling signature without verified WkrFinalFeedbackFlag=true | Require worker final feedback; an accepted flow change explicitly removing it clears the signature flag | Yes |
| WkrSeeMgrPcpnsFlag or matrix auto-population, request sending, manager types or default participant role changes | Error | resolve_process_flow_role_context | Periods exist, or applicable participant-assignment, matrix-role, auto-population or default-role prerequisites fail | Require AssignPcpnsFlag for worker visibility and auto-population; dependent matrix controls require auto-population and a matrix-participant role. Default role must be in this template; specific-manager-types mode requires resolved types | Yes |
| AllowWkrSelectMatrixMgrRoleFlag or AllowMgrSelectMatrixMgrRoleFlag is enabled | Error | resolve_process_flow_role_context | Matrix-participant role, selecting role, AssignPcpnsFlag or the corresponding WkrSelectPcpnsFlag/MgrSelectPcpnsFlag is missing or false | Keep these field-specific prerequisites; do not add a blanket period lock to these two options | Yes |
| Name, Comments, DateTo, Status, participant limits or alerts change | Error | read_template_by_id | Their existing length, date, reference or numeric checks fail | Retain those checks; period/document existence alone does not lock these fields. Do not claim every in-use update is forbidden | Yes |
| EnforceMinimumPcpnsFlag is enabled | Error | read_template_by_id | SetRoleMinimumsFlag is not true after the documented total-minimum defaulting | Require enabled participant minimums; clearing the total minimum clears enforcement | Yes |

Use the UI's document-impact list to disclose permitted changes to participant
limits, calculated-rating visibility, star/anytime feedback and alert days in
the existing Data Loader approval and monitoring workflow. Do not add another
approval gate or promise that FSM invokes the UI's REST ESS action.

The supplied UI has inconsistent ESS handling: the Process entry chain computes
an ESS flag without assigning the bound variable, and star-rating uses the
opposite pending condition to neighboring controls. Do not encode either as a
new hard restriction. Retain the existing workflow's verified ESS-state checks.
Hidden controls alone do not justify clearing stored values or a universal ban.

Source: developer-provided performance-ui, under extension1/sources:
dynamicLayouts/self/talentPerformanceTemplates/layout.html (General/Process
controls), ui/self/fragments/template-general (role usage/limits),
ui/self/fragments/template-process (flow/calibration/signature/alerts), and
ui/self/applications/performance/flows/performance-templates/pages/template-details-page.js
(existing-document impact). These are the approved FSCR editing-policy gates;
they are not a claim that every UI restriction is also enforced by the server.

## Sections and Content Edit Gates

Run scripts/validate_sections_content.py at PT.PREFLIGHT_SECTIONS_CONTENT.
Compare actual requested field changes with fresh state. Preserve unchanged
locked fields and unrelated user choices. The UI's periodCreatedFlag is bound
to DocumentExistsFlag; it is not the count of document periods. These are
source-backed FSCR editing policies, not a claim that every UI lock is a server
constraint. Missing evidence returns needs_verification; no import is allowed
to probe a known lock. On a correctable dependency issue, apply only the
documented dependent reset, disclose it and rerun preflight before proceeding.
At PT.ENFORCE_DEPENDENT_FIELD_INVARIANTS rerun the Sections/Content check with
the normalized changes and the same fresh current snapshot. This verifies
derived child changes as well as the user's original fields before preview.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Add an existing section, change definition/evaluation type, or change role membership | Error | read_template_by_id | Existing periods or documents; adding a section also requires a selected process flow | Explain the structural lock. New-definition creation additionally checks InUseFlag and remains routed through the owning Section Definitions task | No |
| Existing section configuration changes | Error | read_template_by_id | Documents exist and a requested field belongs to the script's DOCUMENT_LOCKED set: rating/model/calculation, weight, item/comment enablement, target display or profile/content-source settings | Stop for the specific fields; periods alone do not lock all these settings | No |
| Section sequence or other permitted fields change on an in-use template | Error | read_template_by_id | Their field-specific numeric, dependency or ESS checks fail | Do not apply a blanket InUseFlag lock. Disclose existing-document impact for sequence and role-action propagation within the existing Data Loader workflow | Yes |
| Existing role-action processing settings or UpdateGoalWeightsFlag change | Error | read_template_by_id | ESSRequestStatus is INPROG or ERROR for the script's ROLE_ESS_LOCKED fields or goal-weight update option | Complete or resolve the existing job first. Profile/qualifier, child-item-comment and participant-worker-comment settings instead have document-specific locks | No |
| Questionnaire scoring or overall contribution changes | Error | read_template_by_id | Performance documents exist or any period already has a questionnaire association | Keep scoring fixed; retain Worker access, questionnaire-owner access and scored-questionnaire checks | No |
| Section structure or sequence changes | Error | resolve_template_section | Duplicate type, except distinct competency ReferenceSectionId values or distinct synchronized GOAL evaluation types; duplicate or negative sequence | Validate the complete effective sibling set. Preserve distinct allowed sections; GOALS read spelling normalizes to GOAL | Yes |
| Goal section is selected | Error | resolve_template_section | Definition EnableSyncFlag differs from the template or either value is unverified | Select a matching definition; the current-definition date exception does not waive sync matching | Yes |
| Role-action requirements, sharing or profile update change | Error | resolve_template_section_role_context | Requested values contradict effective rating/comment paths, NOT_ALLOWED requirements, calculated-only mode or dynamic-skill participant restrictions | Preserve permitted updates and apply the corrected dependency/default precedence; initialization defaults never overwrite unrelated existing choices | Yes |
| Specific content is edited or copied | Error | read_template_by_id | EnableItemsFlag or UseSpecificContentItemFlag is not enabled; Copy from Profile targets a non-REG section | Configure eligible content before editing. Do not infer a blanket document/period/in-use lock from the Sections tab | Yes |
| Goal content is added or copied from a section | Error | resolve_template_feature_profiles | HRG_USE_GOAL_MANAGEMENT is not verified enabled | Retain the existing add/copy restriction without extending it to existing-item edits | Through owning profile task |
| Proficiency model or target level changes | Error | resolve_template_references | Proficiency model differs from the selected item's model or the fresh copied section item's ProficiencyRatingModelId, or a target does not belong to its effective model | Inherit proficiency model; clear stale targets or resolve requested replacements through resolve_rating_level | Yes |
| Weight, minimum, mandatory or target fields change | Error | read_template_by_id | The corresponding section option is disabled | Reject incompatible new values; preserve untouched stored values. Copy operations exclude disabled attributes as documented in defaulting rules | Yes |
| Copy from Section or Profile is requested | Error | resolve_template_references | Incomplete source pagination, incompatible section models, wrong profile section parentage, out-of-range copied items or duplicate content | Copy from Section uses the fresh source-item evidence and model/target checks in resolve_section_definition_content. Copy from Profile retains parentage/date filtering and target-context item resolution. Both require complete pagination and append only eligible missing items | Yes |
| Section, role-action or item deletion is requested | Execution-route blocker | read_template_by_id | No supported deletion route exists; FSM omission is merge-only | Stop with the existing unsupported-effect reason even where the UI has a delete button | No |

Source: supplied performance-ui template-structure and template-content fragments,
their action chains, dynamicLayouts/self/talentPerformanceTemplates/child/sections
(including roleActions and items), and template-details-page.js impact list.
Do not copy the content selection chain's impossible null-and-undefined test or
infer a new runtime restriction from an inconsistent UI expression. Retain
validated FSM model, lineage, coordinated-weight and deletion safeguards.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_template_rest_metadata | Any read-only REST request | Read fields, accessor path, and supported read operation | ora_reference_lookups.md |
| read_template_by_id | Existing-template operation | Lifecycle flags, object version, and child state | ora_reference_lookups.md |
| resolve_active_document_type | A root template document type is supplied | Document type identity and name eligible under its resolver | ora_reference_lookups.md |
| resolve_period_document_type | A period document type is supplied | Exact document type identity, name, and effective-date tuple | ora_reference_lookups.md |
| resolve_active_process_flow | A process flow or step is supplied | Effective process flow identity, task names, and step | ora_reference_lookups.md |
| resolve_performance_role | A role or role action is supplied | Effective role type, name, and dates | ora_reference_lookups.md |
| resolve_template_section | A section or role action section is supplied | Eligible section identity, name, description, dates, and type | ora_reference_lookups.md |
| resolve_effective_rating_model | Rating model or revision model values are supplied | Effective rating model identity and code | ora_reference_lookups.md |
| resolve_review_period | A period is supplied | Review period identity, name, and dates | ora_reference_lookups.md |
| resolve_questionnaire | A period questionnaire is supplied | Active latest questionnaire code, name, and version | ora_reference_lookups.md |
| resolve_template_role_action_context | A template section or role action is supplied | Parent lifecycle state, section identity, and effective role identity | ora_reference_lookups.md |
| resolve_template_feature_profiles | A profile-dependent feature is affected | Exact effective value, session, scope and verification evidence for each applicable code | ora_reference_lookups.md |
| resolve_dynamic_skill_subscriptions | Dynamic Skills section is requested | Paired HRA/CONN SectionId and applicable effective profiles | ora_reference_lookups.md |
| resolve_profile_capability | Profile-dependent content or qualifier behavior is affected | Explicit target enhanced-profile capability and section context | ora_reference_lookups.md |

The feature rows in Design Rules are the Profile Dependency Rules consumed by PT_FEATURE_PROFILES.
HCM_RESPONSIVE_PAGES_ENABLED is only declared, not fetched/consumed in the inspected
template path; it is not a prerequisite. Missing effective values are never N.
UI presentation conditions are distinct from supported FSM business validation.

## Periods Edit Gates

Run PT.PREFLIGHT_PERIODS after the existing tab checks and before defaulting or
archive preparation. Compare actual changes against fresh exact-period state.
Return passed/no_change, blocked for proven invalid input or restrictions, or
needs_verification for missing evidence. Stop on either failure status, report
the affected field and reason, and do not import to discover a known lock.
Keep all subsequent FSM validation and approval gates.

| Applies When | Severity | Required Lookup | What Blocks Preview | User Guidance | Fix Allowed? |
|---|---|---|---|---|---|
| Add a period | Error | read_template_by_id | No effective process flow, no section, or flow/section mismatch under the rules below | Explain the incompatible tasks and sections; obtain the user's correction or stop before preparing the import. Template InUseFlag alone is not a blanket lock | Yes |
| Change ReviewPeriodId | Error | read_template_by_id | The owning period DocumentExistsFlag is true | Existing performance documents lock review-period selection for this period; preserve unchanged values | No |
| Add/change period questionnaire assignments | Error | read_template_by_id | The owning period DocumentExistsFlag is true | Existing documents lock questionnaire and role selection; unchanged associations in a full graph remain valid | No |
| Assign period questionnaires | Error | resolve_questionnaire | Duplicate owner role, missing Questionnaire section/access, wrong template role/section or ineligible new selection | Allow one questionnaire per eligible role per period; the same questionnaire may serve different roles; retain Worker access and active/latest/non-template/Performance/scored lookup rules | Yes |
| Change period dates, names, availability, eligibility, task due dates or document types | Error | read_template_by_id | Applicable required/date/length/duplicate/owner checks fail | Do not add a blanket document, in-use or ESS lock to fields the supplied UI leaves editable; preserve current values unless actually changed | Yes |
| Remove a period or period child | Error | read_template_by_id | No supported deletion workflow; period documents additionally lock period/questionnaire/task-row removal | Explain the exact lifecycle or unsupported-effect reason; FSM omission is not deletion | No |
| Change period ShortName | Error | read_template_by_id | Retained eligibility rows are unread or final ColumnValue differs from the final ShortName | Apply the dependent owner-key update with the period in one validated graph; preserve Required flags | Yes |
| Change calibration share lock | Error | resolve_template_feature_profiles | Capability/profile evidence is missing, or requested hidden-control behavior is unverified | UI exposes the control only when flow allows share locking and calibration profile is N; preserve unchanged hidden values | Review the exact requested configuration |

Before adding periods, check the effective section types once against the resolved
flow. Missing/null flags count as N for this check. Each enabled manager/worker
final-feedback flag requires its MFF/WFF section and forbids the other type unless
also enabled. Only when both flags are off, legacy FinalFeedbackFlag=Y requires
both types; otherwise neither is allowed. Run this feedback check and the evaluation/participant
checks only when worker/manager evaluation or final feedback is enabled:
evaluation requires a section other than MFF/WFF; participant assignment requires
REG, ORA_DYNAMIC_SKILLS, GOAL, ORA_DEVGOAL, QUESTIONNAIRE or OS. Independently,
ConfirmCriteriaFlag=Y requires REG, ORA_DYNAMIC_SKILLS, GOAL or ORA_DEVGOAL.
These are presence checks, not uniqueness checks; normalize GOALS to GOAL.

UI sources: dynamicLayouts/self/talentPerformanceTemplates/child/periods/layout.html
and child/questionnaires/layout.html; template-periods/chains/vbEnterChangeListener.js,
CollectionItemHcmCollectionItemSecondaryActionChain.js and
FormReviewPeriodSelectedChain.json; template-periods-fragment.js. The delete
payload builder in template-details-page.js also checks period document state.

Review-period containment is documented in PMDOC03, even though the inspected UI
end-date chain checks only the template end. The existing local check returns
needs_verification for an end date beyond the review period and stops before
import; this is not permission to waive containment. Correct the proposed dates
and revalidate. The dependency guidance's interim-only document-type association
condition remains subject to target verification because the supplied UI region
has no corresponding template-type gate. Keep that existing dependency gate;
UI presentation alone does not prove FSM support.

## Product Recommendation contract

This contract applies to PMDOC01-PMDOC12 across the five task resources. Version:
1.0-draft; source review: 2026-10-23. Proposed implementation practices are draft
pending product-owner review. Oracle sources establish product behavior, not PM
approval. A user accepting a proposal does not approve the practice for general
use. Product constraints remain independently enforceable; configurable choices
and proposed practices must not become compulsory defaults.

Evaluate recommendations in the existing design-enforcement node before preview.
Use submitted design and evidence from already-declared lookups; these rules add
no external reads, jobs, mutation routes, or cross-task sequencing. For a
standalone component, record consumer considerations without requiring a template
or document to exist. Missing context is unknown, not proof of noncompliance:
request only the context needed for an exact proposal, or record advice as not
evaluated and preserve values. Do not block unrelated valid work. Referenced
task resources supply guidance, not authority to run their workflows.

| Situation | Required behavior |
|---|---|
| Present applicable advice | Label it Product Recommendation. Show recommendation ID/version, draft status, affected task and object, current values, reason, target release and feature context, exact proposed field changes, applicable Oracle source, evidence and confidence. State: No change has been made. Distinguish documented constraints, configurable choices and proposed implementation practices. |
| Apply | Accept only the displayed changes into the proposal. Do not infer other changes or execution approval. Revalidate affected values, references and dependencies, rebuild the preview, and invalidate any approval bound to the old payload or artifact. Use only the existing execution route and its approval gate. |
| Keep as configured with reason | Record the reason and retain submitted values. A valid alternative passes the recommendation review; independently invalid product configuration still returns its specific existing validation issue. |
| Skip | Record Skip and retain submitted values. Do not silently apply defaults from a recommendation or treat skipped optional advice as an error. Record a supplied reason, otherwise reason=not provided. |
| No decision yet | Keep values unchanged and record pending. Never interpret silence as Apply or as execution approval. |
| Resume | Compare target environment/release, object revision, current/proposed values, feature evidence and source/recommendation version. Recheck changed context through the existing workflow, invalidate stale payload approvals and revalidate accepted changes. Do not repeat Keep/Skip advice without new relevant evidence; if it changes, explain the difference before re-presenting. |

Persist decisions through the task's existing project decision/blueprint and run
records, not in these repository resources or a new execution channel. Retain
recommendation ID/version, source URL and review date, environment/release,
object identity, current/proposed values, evidence references and confidence,
decision, reason and timestamp. Use safe aliases or protected-artifact references
for sensitive identities/values; never copy customer/employee payloads, secrets,
tokens or executable approval capabilities into the record. Retain process IDs,
statuses, sanitized errors and observed results for an authorized pilot/update;
planned tests are not completed evidence. A persistence failure must be reported,
not represented as a saved decision or verified run.

## Best-practice Recommendations

Each ID has one owning definition. All decisions use the contract above; linked
recommendations are evaluated only when their Use when condition applies.

| Recommendation ID | Applies When | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| PMDOC01 | Creating a template or preparing another cycle | Compare the evaluation design before choosing reuse or a separate template; see PMDOC01 below | Apply; Keep as configured with reason; Skip | Recompare flow, roles, sections, calculations and content sources if changed |
| PMDOC02 | Creating a template/period or changing eligibility | Make the intended population and period-specific eligibility explicit; see PMDOC02 below | Apply; Keep as configured with reason; Skip | Recheck actual period profiles, Required flags and pilot assignment evidence |
| PMDOC09 | Participant or matrix-manager feedback is included | Complete the feedback chain and verify disclosure/count behavior; see PMDOC09 below | Apply; Keep as configured with reason; Skip | Recheck questionnaire versions, assignments, roles, release and enforcement options |
| PMDOC11 | A new period or material configuration change | Plan and record eligibility and end-to-end pilot validation; see PMDOC11 below | Apply; Keep as configured with reason; Skip | Recheck changed population/design and distinguish planned from completed tests |
| PMDOC12 | Performance documents already exist | Assess supported changes and existing/new-document impact; see PMDOC12 below | Apply; Keep as configured with reason; Skip | Refresh period/document and update-process state; discard stale payload approval |

### PMDOC01 — Stable evaluation design

Use when creating a template or preparing another cycle. Configurable choice:
reuse a template with another document period or use a distinct template.
Proposed implementation practice: compare the flow, roles, sections,
calculations and content sources; recommend reuse for a consistent design and a
separate template for materially different requirements. Keep a stable
business-purpose template name; put cycle names in document periods and reporting
short names. Retain a valid alternative with the user's recorded reason.
Product constraints remain the existing lifecycle and period validation rules.
Oracle source: [Performance template guidelines](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-setting-up-performance-templates.html).

### PMDOC02 — Explicit population

Use when creating a template/period or changing eligibility. Product constraints:
selected profiles use Specific assignment; Performance usage is useful, not the
only permitted usage. No eligibility profiles permits organization-wide creation;
do not silently add one. Evaluate the actual profiles and Required flags for
each period: all required means all must match; none required means any one;
mixed means all required plus at least one nonrequired. General-tab profiles are
inherited when periods are added, not retroactively after General-tab changes.
Configurable choice: expressly unrestricted organization-wide design is valid.
Proposed implementation practice: record population intent and require included,
excluded and multiple-assignment cases in the agreed validation plan, with
observed evidence before calling that plan verified. This is not a new automatic
batch-process route or a mandatory eligibility-profile default.
Oracle sources: [Eligibility usage](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-use-eligibility-profiles-with-performance-documents.html),
[Period associations and Required logic](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-associating-eligibility-profiles-with-performance.html).

### PMDOC09 — Complete feedback configuration

Use when participant or matrix-manager feedback is included. Product constraints:
verify questions, questionnaire template, questionnaire, Performance 360 subscriber,
participant-feedback task, Questionnaire section, relevant roles and each period's
questionnaire assignments, reusing the existing questionnaire resolver and access
rules. This does not create questionnaires or other prerequisites automatically.
Configurable choices: identity visibility and feedback visibility are separate;
automatic matrix-manager access requires an approved design. Hidden names alone
do not guarantee anonymity, including identifying answer text.
Proposed implementation practice: reconcile the sources for the actual release
and options. General template/questionnaire guidance describes participant counts
as advisory; the focused participant-count page documents optional enforcement.
Do not assert either universally. Record effective enforcement settings and
below-minimum/above-maximum pilot outcomes before claiming enforcement verified.
Oracle sources: [Questionnaire configuration](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-performance-documents-work-with-questionnaires.html),
[Template guidelines](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/guidelines-for-setting-up-performance-templates.html),
[Participant-count options](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-specify-the-number-of-participants-for-a-performance-document.html).

### PMDOC11 — Eligibility and full-flow pilot

Use for a new period or material configuration change. Proposed implementation
practice: validate the agreed pilot population's eligibility before creating pilot
documents; test the applicable employee, manager, feedback, approval, sharing,
acknowledgement and completion paths. Record process identifiers, statuses,
sanitized errors and observed results through the existing workflow, and plan
reruns for new cycles, hires, profile changes and relevant worker changes.
Configurable choices: population, applicable paths and rerun schedule follow the
agreed design. Product constraint: reprocessing an assignment as ineligible does
not delete its existing document or revoke access to it. A pilot plan authorizes
neither document creation nor a batch job; use the existing owner workflow and
approvals, and report an unsupported operation as a gap rather than invent a route.
Oracle sources: [Eligibility batch process](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/eligibility-batch-process-for-performance-documents.html),
[When to run it](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/when-to-run-the-batch-process.html).

### PMDOC12 — In-use template changes

Use when documents already exist. Proposed implementation practice: capture
affected periods and current design, assess supported edits and impact, consider
a separate future template for major redesign, and verify applicable existing
and newly created documents. Configurable choice: retain a supported in-place
change with its impact recorded. Product constraints: do not submit another
update while the template update process is running; changed template task due
dates affect newly created documents, while existing-document due dates need a
separate HR action. Reuse the existing field-specific edit gates, preview,
approval and monitoring route; neither this advice nor Apply authorizes that HR
action or an extra execution channel.
Oracle source: [Updating in-use performance templates](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/options-for-updating-in-use-performance-templates.html).

### Recommendations owned by component tasks

Use these definitions in template context without copying their rules or running
the component task. They share the Product Recommendation contract above.

| Recommendation ID | Owning definition | Applies in this task when |
|---|---|---|
| PMDOC03 | [Document Types: dates and availability](../../../performance-document-type/performance-document-types/ora-resource/ora_design_enforcement.md#pmdoc03--dates-review-periods-and-availability) | Selecting a document type or configuring periods |
| PMDOC04 | [Process Flows: business tasks](../../../performance-process-flow/performance-process-flows/ora-resource/ora_design_enforcement.md#pmdoc04--business-tasks-drive-the-design) | Defining or changing the evaluation process |
| PMDOC05 | [Roles: contribution and access](../../../performance-role/performance-roles/ora-resource/ora_design_enforcement.md#pmdoc05--contribution-and-access) | Configuring template participation or section roles |
| PMDOC06 | [Process Flows: visibility](../../../performance-process-flow/performance-process-flows/ora-resource/ora_design_enforcement.md#pmdoc06--visibility-timing) | Configuring evaluation, approvals, sharing or calibration |
| PMDOC07 | [Sections: content and goals](../../../performance-template-section/performance-template-sections/ora-resource/ora_design_enforcement.md#pmdoc07--content-and-synchronized-goals) | Adding competencies or goal sections |
| PMDOC08 | [Sections: reproducible ratings](../../../performance-template-section/performance-template-sections/ora-resource/ora_design_enforcement.md#pmdoc08--reproducible-ratings) | Configuring ratings, calculations or weights |
| PMDOC10 | [Process Flows: calibration](../../../performance-process-flow/performance-process-flows/ora-resource/ora_design_enforcement.md#pmdoc10--calibration-control) | Workforce Compensation calibration is part of the design |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PT.PREFLIGHT_GENERAL_PROCESS | decision | 45 | design_enforcement | passed->PT.PREFLIGHT_SECTIONS_CONTENT;no_change->PT.PREFLIGHT_SECTIONS_CONTENT;not_required->PT.PREFLIGHT_SECTIONS_CONTENT;blocked->RETURN_ISSUES;needs_verification->RETURN_ISSUES | PT.RESOLVE_REST_DEPENDENCIES | stop | General/Process create or update: run scripts/validate_general_process.py using fresh current state, requested changes and resolved context; stop on nonzero exit. Other tabs/read-only requests record not_required. Preserve existing full-task validation and approvals |
| PT.PREFLIGHT_SECTIONS_CONTENT | decision | 46 | design_enforcement | passed->PT.PREFLIGHT_PERIODS;no_change->PT.PREFLIGHT_PERIODS;not_required->PT.PREFLIGHT_PERIODS;blocked->RETURN_ISSUES;needs_verification->RETURN_ISSUES | PT.PREFLIGHT_GENERAL_PROCESS | stop | Sections/Content create or update: run scripts/validate_sections_content.py using fresh current state, requested changes and resolved context; stop on nonzero exit. Other tabs/read-only requests record not_required. Never infer that this tab's no_change means the entire request has no changes |
| PT.PREFLIGHT_PERIODS | decision | 47 | design_enforcement | passed->PT.APPLY_PAYLOAD_DEFAULTS;no_change->PT.APPLY_PAYLOAD_DEFAULTS;not_required->PT.APPLY_PAYLOAD_DEFAULTS;blocked->RETURN_ISSUES;needs_verification->RETURN_ISSUES | PT.PREFLIGHT_SECTIONS_CONTENT | stop | Periods create/update or parent date/type changes affecting periods: run scripts/validate_periods.py with fresh period state and resolved context; stop on nonzero exit. Other tabs/read-only requests record not_required. Materialize reported default/dependent impacts through the existing defaulting gate, validate the final archive, and never interpret tab no_change as whole-request completion |
| PT.ENFORCE_DEPENDENT_FIELD_INVARIANTS | decision | 60 | design_enforcement | compliant->PT.ENFORCE_REST_DESIGN;blocked->RETURN_ISSUES | PT.APPLY_PAYLOAD_DEFAULTS | stop | Every applicable dependent-field rule is normalized and compliant |
| PT.ENFORCE_REST_DESIGN | decision | 70 | design_enforcement | compliant->PT.EXECUTION_APPROVAL_GATE;blocked->RETURN_ISSUES | PT.ENFORCE_DEPENDENT_FIELD_INVARIANTS | stop | Create, update, delete, or child operation; enforce only lifecycle locks applicable to the selected operation and fields |
