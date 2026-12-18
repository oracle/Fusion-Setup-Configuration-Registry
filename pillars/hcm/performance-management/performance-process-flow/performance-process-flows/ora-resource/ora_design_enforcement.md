# Performance Process Flows Design Enforcement

Apply this task guidance using current target metadata and the declared execution route.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Enforce immutable and derived values | Do not write read-only, hidden, generated, or unsupported values. |
| 2 | Enforce effective dates and duplicate identity | Require a valid date range and reject a same-name, same-business-group flow with overlapping dates. |
| 3 | Enforce evaluation and approval dependencies | Validate criteria, concurrent evaluation, manager evaluation, first/second approval, and auto-submit combinations. |
| 4 | Enforce sharing, meeting, feedback, and participant dependencies | Validate each enabled child flag against its documented parent and feature condition. |
| 5 | Enforce dependent-field invariants | Re-evaluate every applicable conditional flag relationship after normalization. A bypass request or residual contradiction blocks the run. |
| 6 | Enforce child route | Do not write taskNames with REST; route task-role changes to its documented SOAP or migration service. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Evaluation process, visibility or Workforce Compensation calibration is designed | Recommendation | | Optional advice does not block valid Keep or Skip choices; independent task/flag constraints still apply | Evaluate PMDOC04/PMDOC06/PMDOC10 below and applicable PMDOC09 feedback guidance using the linked Product Recommendation contract | Apply changes the displayed proposal only |
| Every REST request | Blocker | | It includes taskNames, an EFF/DFF collection, BusinessGroupId, ObjectVersionNumber, StatusMeaning, InUseFlag, or a DELETE operation. | Use only documented writable root fields; use a separate documented route for task roles. | Yes |
| Criteria flags are supplied | Blocker | | `ConfirmCriteriaFlag=N` while any manager or worker criteria-set/complete flag is Y; `MgrCmpltEvalCrtriaFlag=Y` while `MgrSetEvalCrtriaFlag=N`; `WkrCmpltEvalCrtriaFlag=Y` while `WkrSetEvalCrtriaFlag=N`; or `ConfirmCriteriaFlag=Y` without at least one of the manager or worker set flags and at least one of the manager or worker complete flags set to Y. | Correct the criteria flag combination. | Yes |
| EvalTasksConcurrentFlag is true | Blocker | | `WkrSelfEvalFlag` and `MgrEvalOfWrkrFlag` are not both Y, or a nonexempt task falls between worker and manager evaluation. | Enable both evaluations and correct task order. | Yes |
| Approval flags are supplied | Blocker | | `SecondApprovalFlag=Y` while `FirstApprovalFlag=N`, or `AutoSubmitApprovalFlag=Y` while `FirstApprovalFlag=N` or `MgrEvalOfWrkrFlag=N`. | Correct the parent approval and manager-evaluation choices. | Yes |
| Sharing or review-meeting flags are supplied | Blocker | | `SharePerformanceDocFlag=Y` while `MgrEvalOfWrkrFlag=N`; `WkrAckDocFlag=Y` while sharing is N; `WkrAckReviewMtgFlag=Y` while meetings are N; `AllowShareLockForCalib=Y` while sharing is N; or `DisableResubmitMgrEval=Y` or `IncludeTalentReviewCalibFlag=Y` while manager evaluation is N. | Enable the parent or clear the child. | Yes |
| Task-role rows are created or updated | Blocker | | A role name is populated for a disabled role, an enabled role has no name, or a row is missing or duplicated for an enabled TaskCode. | Reconcile rows using the role-specific Standard Defaults in ora_defaulting_rules.md after flag normalization and definition lookup. Keep one row per enabled TaskCode; never default both names indiscriminately. | Yes |
| HidePdFrWkrBfrShareFlag is Y and SharePerformanceDocFlag is Y | Blocker | | Any row with a populated WkrTaskName occurs before SHRPDOC when sorted by numeric SequenceNumber, or the enabled sharing task has no SHRPDOC row. | Place SHRPDOC before all other worker-facing tasks, not just WSEVAL. Worker acknowledgement on SHRPDOC is allowed. Treat blank, null, and the validated export's null marker as no worker name; rebuild and validate the task-role rows before approval or import. | Yes |
| Final feedback flags are supplied | Blocker | | FinalFeedbackFlag is not N. | Set FinalFeedbackFlag to N; represent requested worker and manager final feedback with WkrFinalFeedbckFlag and MgrFinalFeedbackFlag. | Yes |
| Participant feedback flags are supplied | Blocker | | `AssignParticipantsFlag=N` while any manager or worker participant selection, tracking, request, or participant-reopen flag is Y; `MgrAddQuestionFlag=Y` while `MgrSelectPcpnsFlag=N`; `WrkAddQuestionFlag=Y` while `WrkSelectPcpnsFlag=N`; `MgrReopenPcpnFdbckFlag=Y` while `MgrTrackPcpnsFlag=N`; `WrkReopenPcpnFdbckFlag=Y` while `WrkTrackPcpnsFlag=N`; or `AssignParticipantsFlag=Y` without at least one of `MgrTrackPcpnsFlag` or `WrkTrackPcpnsFlag` set to Y. | Correct the participant-feedback combination. | Yes |
| Any documented conditional flag relationship applies | Blocker | | The normalized payload retains a contradictory dependent value, or a request asks to bypass the relationship. | Apply the documented reset and re-evaluate all applicable relationships. If any contradiction remains, stop before preview, approval, import, or mutation; no request or approval can waive it. | Yes, only by making the payload compliant |
| An in-use flow is updated | Blocker | get_performance_process_flow_by_id | The update changes DateFrom or a guarded configuration value. | Preserve the guarded state unless a separately approved service contract permits the change. | No |
| CalendarInviteFlag is true | Blocker | resolve_redwood_performance_documents_feature | ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED does not resolve to Y. | Retain requested CalendarInviteFlag as pending; offer the PM profile owner's workflow for an explicitly requested change and require a fresh effective read. Disable the feature only if the user revises the intended scope. | Yes |
| AllowShareLockForCalib is true | Blocker | resolve_compensation_calibration_feature | Effective calibration mode is unverified, or enabling the earlier lock is requested while ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED is Y. | N exposes the earlier share-lock control; Y hides it and uses the calibration-status behavior in PMDOC10. Preserve unchanged hidden values. Do not enable the profile as a prerequisite for the earlier lock or silently clear the requested feature; obtain a supported choice through the existing workflow. | Only the user's supported revised proposal |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| get_performance_process_flow_by_id | An existing flow is updated. | InUseFlag, current dates, Status, and current flags. | ora_reference_lookups.md |
| resolve_redwood_performance_documents_feature | CalendarInviteFlag is true. | ProfileOptionValue = Y for ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED. | ora_reference_lookups.md |
| resolve_compensation_calibration_feature | AllowShareLockForCalib is true. | Exact effective Y/N for ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED; enabling the earlier lock requires N. | ora_reference_lookups.md |

## Best-practice Recommendations

Use the shared [Product Recommendation contract](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#product-recommendation-contract)
for presentation, Apply/Keep/Skip, persistence and resume. Version 1.0-draft;
source review 2026-10-23; proposed practices await product-owner review. Consumer
sections, approvals and period configuration remain with their existing owners;
standalone flow creation does not require those consumer objects to exist.

| Recommendation ID | Applies When | Recommendation | User Decision | Resume Behavior |
|---|---|---|---|---|
| PMDOC04 | Defining or changing the evaluation process | Derive tasks, roles and sections from approved business policy; see PMDOC04 below | Apply; Keep as configured with reason; Skip | Recheck policy, task set/order, roles and consumer sections when changed |
| PMDOC06 | Configuring manager evaluation, approvals, sharing or calibration | Explain and pilot actual visibility timing; see PMDOC06 below | Apply; Keep as configured with reason; Skip | Recheck flow order, sharing flags, worker access and relevant pilot evidence |
| PMDOC10 | Workforce Compensation calibration is part of the design | Choose the control for the verified calibration mode; see PMDOC10 below | Apply; Keep as configured with reason; Skip | Refresh effective profile and task/status evidence; invalidate stale proposed changes |

### PMDOC04 — Business tasks drive the design

Use when defining or changing the evaluation process. Proposed implementation
practice: include only tasks required by approved policy; Oracle example
sequences are examples, not universal defaults. Product constraints: validate
each task's responsible roles and required sections; worker/manager final
feedback requires the corresponding section, participant feedback requires its
questionnaire configuration, and approval requires both the process-flow task
and approval configuration. Reuse existing flag/task-role and consumer section
checks instead of introducing a second validator. Configurable choice: use
concurrent worker/manager evaluation only where appropriate and record which
evaluation must complete first. For feedback setup use
[PMDOC09](../../../performance-template/performance-templates/ora-resource/ora_design_enforcement.md#pmdoc09--complete-feedback-configuration).
Oracle sources: [Example flows](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/examples-of-performance-process-flows.html),
[Concurrent evaluation](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/concurrent-worker-evaluation-tasks.html),
[Performance approvals](https://docs.oracle.com/en/cloud/saas/talent-management/fapda/set-up-performance-approvals.html).

### PMDOC06 — Visibility timing

Use when configuring manager evaluation, approvals, sharing or calibration.
Configurable choices: evaluate Share-task timing, manager Share Ratings/Share
Comments flags and Worker section access together. Product behavior: with Share,
visibility follows the sharing action; without Share, a First Approval after
Manager Evaluation delays visibility until that approval completes. If First
Approval is before Manager Evaluation or absent, visibility follows completion
of Manager Evaluation, subject to section access/sharing settings. Proposed
implementation practice: require before/after visibility checks in the agreed
pilot plan; do not claim results from flow flags alone or create a pilot document
without its authorized workflow. Use PMDOC10 when calibration affects sharing.
Oracle source: [Displaying ratings and comments](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/options-for-configuring-performance-documents-to-display.html).

### PMDOC10 — Calibration control

Use only when Workforce Compensation calibration is part of the design.
Configurable choice: distinguish the earlier process-flow/period share lock from
the mode enabled by ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED. Product constraints:
Y makes the earlier controls unavailable. During Manager Evaluation, In Review
or Complete locks section ratings, while comments and item ratings stay editable.
During Share, In Review prevents completion; Complete permits sharing. This is
not a blanket evaluation-field lock. Proposed implementation practice: record the
chosen mode and verify these task/status-specific outcomes; do not enable the
profile merely because calibration is mentioned. Reuse the effective-profile
resolver and existing owner approval for any expressly requested profile change.
Oracle source: [Calibration controls](https://docs.oracle.com/en/cloud/saas/talent-management/faipm/how-you-prevent-changes-to-section-ratings-during-compensation-calibration.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PERFORMANCE_PROCESS_FLOWS.ENFORCE_DEPENDENT_FIELD_INVARIANTS | decision | 50 | design_enforcement | passed->PERFORMANCE_PROCESS_FLOWS.ENFORCE;blocked->PERFORMANCE_PROCESS_FLOWS.STOP_DESIGN | PERFORMANCE_PROCESS_FLOWS.MAP_TASK_ROLES | stop | Every applicable conditional flag relationship and task-role mapping is normalized and compliant. |
| PERFORMANCE_PROCESS_FLOWS.ENFORCE | decision | 60 | design_enforcement | passed->PERFORMANCE_PROCESS_FLOWS.DONE;blocked->PERFORMANCE_PROCESS_FLOWS.STOP_DESIGN | PERFORMANCE_PROCESS_FLOWS.ENFORCE_DEPENDENT_FIELD_INVARIANTS | stop | A supported create, update, or task-role configuration must satisfy the documented design constraints. |

## Source Material

| Source | Used For |
|---|---|
| Supplied PerformanceUI: flows/performance-process-flow/pages/process-flow-detail-page.js::validateWorkerTaskOrder | Numeric task ordering and rejection of every populated worker role before SHRPDOC, with acknowledgement on the sharing row permitted. |
