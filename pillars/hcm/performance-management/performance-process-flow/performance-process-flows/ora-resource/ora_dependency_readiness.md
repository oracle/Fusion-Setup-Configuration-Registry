# Performance Process Flows Dependency Readiness

Apply this task guidance using current target metadata and the declared execution route.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | REST resource identity | For an update, resolve the existing ProcessFlowId through the read-only REST resource. |
| 2 | Effective-date and in-use state | Validate requested dates and enforce documented guarded changes for an in-use flow. |
| 3 | Parent flags | Validate criteria, evaluation, approval, sharing, meeting, final-feedback, and participant-feedback parent-child combinations. |
| 4 | Feature applicability | Validate Redwood support before CalendarInviteFlag and compensation-calibration applicability before AllowShareLockForCalib. |
| 5 | Task-role definitions | Preserve task input order, resolve each task definition, and map names only to roles enabled by the normalized flags using ora_defaulting_rules.md. Include the resulting task-role rows in the CSV archive. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PERFORMANCE_PROCESS_FLOWS.APPROVAL_CONFIGURATION | Approval-management task and rules | Conditional | Approval tasks are enabled and integrated deployment/readiness is requested | Verify | Approval Task and Approval Rules owner read contracts | resolve_flow_approval_configuration | A flow approval flag is separate from approval-management configuration | Resolve the exact selected process/task/rules. Standalone reusable flow creation retains this as pending consumer deployment evidence, not authority to modify approvals | Current usable approval configuration and provenance |
| PERFORMANCE_PROCESS_FLOWS.CALIBRATION_CONFIGURATION | Selected Workforce Compensation calibration configuration | Conditional | Calibration is explicitly enabled by the approved design and integrated deployment/readiness is requested | Blocked | Workforce Compensation Plans owner contract; PMDOC10 | | No calibration-specific plan/cycle verification contract is declared by the current owner | Report unsupported verification for the affected integration; the effective profile check does not prove plan/cycle setup. Retain standalone flow creation separately; do not invent an ESS or REST route | Exact selected design, owner capability gap and next action |
| PERFORMANCE_PROCESS_FLOWS.EXISTING_FLOW | Existing process flow | Yes | Update | Lookup | ProcessFlowId | get_performance_process_flow_by_id | InUseFlag is server-managed and controls documented update restrictions. | Resolve the resource before evaluating the update. | ProcessFlowId, InUseFlag, DateFrom, DateTo, Status |
| PERFORMANCE_PROCESS_FLOWS.TEMPLATE_DATE_COVERAGE | Template effective period | Conditional | A flow is used or created in template context | Verify | Template context supplied to the selected workflow | | A process flow must cover the associated template period; inline REST creation cannot start after the template start. | Compare the two effective periods before the write. | Template DateFrom, Template DateTo |
| PERFORMANCE_PROCESS_FLOWS.REDWOOD_FEATURE_APPLICABILITY | Redwood performance-documents applicability | Conditional | CalendarInviteFlag is true | Lookup | PM Manage Administrator Profile Values effective result for ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED | resolve_redwood_performance_documents_feature | Calendar invitations require the effective Redwood performance-documents feature. | Retain the requested feature as pending until a fresh effective value resolves to Y. Requested prerequisite changes follow the PM profile owner's approval workflow in SKILL.md. | ProfileOptionValue = Y |
| PERFORMANCE_PROCESS_FLOWS.COMPENSATION_CALIBRATION_FEATURE_APPLICABILITY | Compensation-calibration applicability | Conditional | AllowShareLockForCalib is true | Lookup | PM Manage Administrator Profile Values effective result for ORA_HRA_COMP_CALIBRATION_STATUS_ENABLED | resolve_compensation_calibration_feature | The earlier share lock is available with N; Y selects calibration-status behavior and hides the earlier flow/period controls. | Require fresh effective mode evidence before changing the earlier control. Do not enable it under Y or change profiles automatically. Preserve unchanged hidden values; requested profile changes follow the PM owner's existing workflow. | Effective ProfileOptionValue; N required to enable the earlier lock |
| PERFORMANCE_PROCESS_FLOWS.TASK_ROLE_DEFINITIONS | Process task-role CSV data | Conditional | Task-role rows are needed | Lookup | Ordered user task definition names, normalized role flags and verified target task-definition reference evidence | resolve_process_task_definition_by_task_name | Task identity and default names come from the process-task-definition catalog; role participation comes from the selected options. | Missing or unverified target reference evidence blocks import; no automatic service-action fallback is declared. Keep input order; set SequenceNumber to each task's one-based input position. Apply Standard Defaults in ora_defaulting_rules.md to enabled roles only, preserve valid custom role names, and clear disabled role names. MGREVAL and approval tasks are manager-only; WSEVAL uses both names. | TaskCode, SequenceNumber, MgrTaskName, WkrTaskName |
| PERFORMANCE_PROCESS_FLOWS.HIDE_DOCUMENT_SEQUENCE | Hidden-document task ordering | Conditional | HidePdFrWkrBfrShareFlag is Y and SharePerformanceDocFlag is Y | Verify | All resolved task-role rows, including SHRPDOC | | Every worker-facing task must respect hide-until-share, not only worker self-evaluation. | Sort by numeric SequenceNumber and reject any row with a populated WkrTaskName before SHRPDOC. Worker acknowledgement on the SHRPDOC row is allowed. Blank, null, and the validated export's null marker are not populated worker names. Missing SHRPDOC while sharing is enabled is an incomplete task-role configuration. | TaskCode, SequenceNumber, MgrTaskName, WkrTaskName for all task-role rows |

## Dependency Classification

Apply the [conditional planning contract](../../../performance-guidance-dependencies.md).
Cross-task sequencing stays in the shared resolver/graph workflow. These rows
classify actual-reference readiness and never start owner setup. Require unique
identity, active/usable state and applicable date coverage; classify absent,
ambiguous, inactive, ineffective and unsupported distinctly. Preserve source and
verification evidence and rerun the consumer check after owner completion.

Reference checks never create setup. Applicable profile checks and requested
profile changes belong to PM Manage Administrator Profile Values through the
handoff in SKILL.md. Task definitions are catalog references, not records this
task may create. A process-flow definition is itself reusable setup for a
consumer; downstream template association remains that consumer's work.
Pending owner work can be retained in a safe blueprint, but is not import
readiness. Resume with current verified results, not a prior task's status.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Lookup | An update, feature option, or task definition requires a declared lookup. | Yes; read-only through the named resolver in ora_reference_lookups.md. No creation or mutation is implied. |
| Verify | A documented cross-field, effective-date, or child-service dependency must be checked. | No |
| Blocked | A required dependency is missing, violates a documented constraint, or has a TBD contract. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PERFORMANCE_PROCESS_FLOWS.DEPENDENCIES | decision | 30 | resolve_dependency | ready->PERFORMANCE_PROCESS_FLOWS.REFERENCE_LOOKUPS;missing->PERFORMANCE_PROCESS_FLOWS.STOP_DEPENDENCY | PERFORMANCE_PROCESS_FLOWS.APPLY_DEFAULTS | stop | A valid request has applicable update, feature, template, or child-task dependencies. |
