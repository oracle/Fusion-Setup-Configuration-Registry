# Costing Descriptive Flexfield Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing flexfield registration and storage columns | Read and verify the exact registration first; no guessed column allocation. |
| 2 | Value sets and required values | Create or migrate through the owning value set task before the flexfield; verify before continuing. |
| 3 | Context and parent identity | Verify the existing registered flexfield and context identity, then include all required ancestor data rows in the candidate ZIP and apply Prepared Archive Ancestry Validation in ora_input_validation.md before preview. Target/baseline existence alone does not satisfy package ancestry; a new context must be in this same package. |
| 4 | Segment labels and reporting support | Verify that the registration supports reporting and the label is valid for the segments being equalized. |
| 5 | Reporting metadata extension | After deployment, hand off to the analytics owner for Import Oracle Data Extensions for Oracle Transactional Business Intelligence. No ESS execution is selected by this task contract; analytics exposure remains held until that owner confirms extension and independently verifies the named attributes. |
| 6 | Current target template and applicable privileges | Acquire the native task template for the target, retain metadata and verify runtime authorization through the owning adapter. Runtime privilege resolution and authorization remain shared-framework responsibilities; task approval never grants missing target privileges. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CDFF.CURRENT | Exact current costing parent | Yes | Every current-state request | Lookup | Declared current native task export | find_costing_flexfield_baseline | Resolve the parent and preserve baseline | Exact identity required; export absence is not full registration absence | Current parent and exported child baseline |
| CDFF.ASSIGN | Current context and segment assignments | Conditional | A new storage column is proposed or explicit metadata qualification is requested | Lookup | Task-owned PJC Definition Read Procedure through the public REST client plus fresh native baseline | find_costing_flexfield_assignments | Count every returned assignment before selecting storage | Include protected/disabled mappings, reconcile source conflicts and retain unresolved coverage; no protection-only query or UI answer required | Branch-keyed assignments, current protection applicability, paging, conflicts and coverage findings |
| CDFF.DEP1 | Existing flexfield registration and storage columns | Conditional | A new column is allocated or the requested configuration depends on registration facts | Lookup | Task-owned Registration Profile and current exact-task assignments/coverage | find_costing_flexfield_registration | Establish eligible storage separately from current availability | Require the exact application/code profile and current compatible unassigned column; incomplete coverage holds the dependent preparation only | Registration, assignments, conflicts, coverage and verified availability |
| CDFF.DEP2 | Existing compatible value-set definition | Conditional | A new or changed segment references a value set | Lookup | Apps Common Value Sets live read; the PJC export is not a complete reference inventory | find_costing_flexfield_value_set | Match business type, length and restrictions to the actual existing definition | Resolve one reviewed exact code; missing or ambiguous candidates hold the field. Any reference creation remains a separate owning-task action | Exact ValueSetCode, compatibility and current lookup evidence |
| CDFF.DEP3 | Context and parent identity | Yes when applicable | A context-sensitive segment is proposed. | Blocked | Declared registration evidence and owning-task export/API verification below; no UI lookup |  | The requested dependent operation cannot proceed without current verification | Verify the existing registered flexfield and context identity, then include all required ancestor data rows in the candidate ZIP and apply Prepared Archive Ancestry Validation in ora_input_validation.md before preview. Target/baseline existence alone does not satisfy package ancestry; a new context must be in this same package. Read-only exported-state inspection does not require unrelated segment creation dependencies. | Verified prerequisite state; keep unavailable evidence unknown |
| CDFF.DEP4 | Segment labels and reporting support | Conditional | BIEnabledFlag Y or BIEqualizationTag is requested | Lookup | Exact-owner parent metadata plus same-parent label/segment evidence | find_costing_flexfield_reporting_registration | Parent BI enablement is an existing registration gate, separate from segment and analytics readiness | Read parent BIEnabledFlag through the existing procedure. N holds current reporting enablement; missing/conflicting remains unknown. Verify same-parent labels/equalization and keep analytics extension separate | Explicit parent registration gate, label/equalization facts and provenance |
| CDFF.DEP5 | Reporting metadata extension | Yes when applicable | New reporting-enabled segments must become available to analytics. | Blocked | Declared registration evidence and owning-task export/API verification below; no UI lookup |  | The requested dependent operation cannot proceed without current verification | After deployment, hand off to the analytics owner for Import Oracle Data Extensions for Oracle Transactional Business Intelligence. No ESS execution is selected by this task contract; analytics exposure remains held until that owner confirms extension and independently verifies the named attributes. Read-only exported-state inspection does not require unrelated segment creation dependencies. | Verified prerequisite state; keep unavailable evidence unknown |
| CDFF.DEP6 | Current target template and applicable privileges | Yes when applicable | A selected import or deployment requiring authorization. | Blocked | Declared registration evidence and owning-task export/API verification below; no UI lookup |  | The requested dependent operation cannot proceed without current verification | Acquire the native task template for the target, retain metadata and verify runtime authorization through the owning adapter. Runtime privilege resolution and authorization remain shared-framework responsibilities; task approval never grants missing target privileges. Read-only exported-state inspection does not require unrelated segment creation dependencies. | Verified prerequisite state; keep unavailable evidence unknown |

## Dependency Classification

For segment preparation, evaluate CDFF.ASSIGN and CDFF.DEP1/2 through their
named lookup contracts when applicable. Mark Satisfied from the actual exact
registration, operation-scoped assignment coverage and compatible reference
evidence. A PJC-only export is not the reference boundary for an existing
shared value set. Historical Blocked rows are not permanently disabled
capabilities. Evaluate context, default/derivation, reporting and service
exposure dependencies from the business request and selected branch; do not
require unrelated setup or silently force an optional-global-text profile.
CDFF.DEP6 resolves through the current task template, active task-bound Run Book
and shared adapter privilege checks. A custom UI adapter is not required and is
not selected. For the existing controlled FSM exception, disclose unknown
broader deployment impact in the concrete preview and apply its actual scope;
generic preparation does not expand that import exception or production access.

For API-only deployment, require the exact existing configured identity,
current state, shared client authorization and concrete deployment approval.
Do not require a new column allocation, value-set export or FSM ZIP when no
segment configuration/import is requested. FSM automatic affected-set
uncertainty is separate from standalone API deployment. Use the user-confirmed
exact application/code targeting contract and record
api_target_scope_source=user_confirmation. Complete environment/cross-enterprise
inventory is not an API-only prerequisite. This is contract evidence, not
independent implementation proof; preserve known conflicts and failed reads
as blockers. No new scope resolver or guessed platform reader is selected.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable prerequisite already has fresh declared evidence | Read-only lookup may proceed; no creation |
| Lookup | Applicable current baseline, registration or value-set evidence is required | Yes through the dependency row's named resolver; no creation |
| Blocked | Applicable current reference/registration state or execution route is unavailable | No dependent execution; separate owning task may resolve within its own approval flow |
| Not Applicable | Conditional feature/child setup is not requested | No additional work |

## Reference Verification Requirements

For the initial transaction-page branch, reporting, search and business-object
service synchronization are not required unless the requester selects that
exposure. Every requested segment requires a compatible existing value set and verified
registered storage under its actual data type and validation rules. A requested
unrestricted character field uses its compatible format-only character
reference; other supported types and value restrictions require their own
conditional evidence. Optional versus mandatory does not change reference
validation requirements. Customer names and visibility are runtime choices; verify them before
constructing a configuration artifact without blocking unrelated inspection.


| Information to Verify | Required Evidence | Result |
|---|---|---|
| Registered costing flexfield | Task-owned Registration Profile for the exact application/code plus a fresh completed native task export and stated target/coverage checks. | Use find_costing_flexfield_registration when the requested segment depends on registered storage and current global/context assignments and coverage. Failed/incomplete evidence is unknown, not absence. No UI lookup is selected; export still cannot establish the complete deployment-impact inventory. |
| Context and segment existence | Read the complete selected parent configuration and compare ContextCode and SegmentCode in the correct branch. | One exact match allows a difference preview; no match is a creation candidate only after create rules are resolved; multiple matches or conflicting names block. |
| Value set and storage column | Read the exact ValueSetCode, validation type, data type, size/precision and registered column usage. | A compatible current definition is required through find_costing_flexfield_value_set. Verify applicable availability under its owner; do not invent a root active flag. CSV does not carry reference definitions or values. Missing dependency requires separate setup and verification. |
| Parameter default and derivation | Follow Native Parameter Validation in ora_reference_lookups.md through the existing approved Data Loader FSM import. | Require the exact intended code and verified owner/storage/package before approval; mark current registration pending native validation. Native import owns existence/enabled/type adjudication. Missing/ambiguous code holds only this change; no browser or guessed reader. Verify terminal results and fresh state, including partial/no-change outcomes after rejection. |
| Reporting registration and label | Run find_costing_flexfield_reporting_registration for explicit parent BIEnabledFlag, then read same-parent SegmentLabelCode, BIObjectName and existing equalized segments. | Parent Y satisfies registration gate only; N is currently not enabled; missing/conflict is unknown. Verify labels/equalization separately and retain analytics as downstream. |
| Current import and deployment state | Reconcile any existing execution identifier and read the selected flexfield’s current state before retry. | A completed import is insufficient proof that the flexfield is deployed or that every requested field is correct. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.DEPENDENCIES | decision | 5 | resolve_dependency | ready->CDFF.DESIGN;blocked->CDFF.ISSUES | CDFF.DEFAULTS | stop | Evaluate conditional registration, value-set, parameter, reporting and execution dependencies; no speculative creation |
