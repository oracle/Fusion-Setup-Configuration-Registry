# Job Costing Dependency Readiness

## HDL Service Ownership and Apps Common Boundary

The hdl_template, approval, loader_handoff and loader_status dependencies share
the service binding below. HDL execution nodes consume this provider contract;
they do not define another transport or an ApplCore setup-data workflow.

| Contract | Required Value |
|---|---|
| Provider | core.data-loader, governed by core/data-loader/SKILL.md and its references/session-protocol.md |
| Task identity | PAY_MANAGE_JOB_COSTING, Costing of Jobs, with the active project's exact task sequence and confirmed target environment |
| Data scope | CostAllocationV3 and CostAllocationAccountV3 HDL records for SourceType JOB; only the members and attributes permitted by the selected operation |
| Operation scope | Authored Create, Update and Correct MERGE contracts; parent-only End Date; sealed non-orphaning Correct child DELETE; complete logical-history Zap DELETE. No genericCosting CRUD, KFF setup-data payload or flexfield deployment. |
| Service inputs | Current source/schema and component-capability evidence, immutable DAT/ZIP, task context, Task Hook envelope and exact-archive approval; the provider owns transport and authentication |
| Approval and resume | One provider-owned preview and approval bound to bytes, target and expected effect; Correct child DELETE and Zap retain their explicit destructive confirmation. Changed source or ZIP invalidates prior validation and approval. |
| Result | Accepted Content ID, Request ID or safe resume reference, with initiated/pending status; status and business verification remain explicit later requests without automatic polling or resubmission |

Runtime KFF description, Job qualifier and Value Set requests remain read-only
dependencies. Missing or inconsistent configuration blocks the affected Costing
branch; these dependencies cannot create or repair setup data.

For a separately requested Cost Allocation KFF setup change, follow
[Apps Common Key Flexfields](../../../../../../core/fusion-api/apps-common/key-flexfields/SKILL.md)
for PAY_MANAGE_KEY_FLEXFIELD_FOR_COST_ALLOCATION. Resolve that task's exact
catalog identity, positive sequence, target, privileges and supported
export/import flags before its declared operation. Its setup-data import and
subsequent deployment follow the nested skill's validation and approval gates;
deployment requires a successful import and exact-target/payload approval.
Costing of Jobs cannot supply its own HDL archive or task identity to that
workflow. Requests to change value-set values belong to
[Apps Common Value Sets](../../../../../../core/fusion-api/apps-common/value-sets/SKILL.md),
with exact resource identity, current-value review, supported operation/body
validation and explicit approval before a write. Unsupported value-set
definition changes stop in that skill. After a separately authorized setup
change succeeds, repeat the blocked Costing lookup; do not repair configuration
inside a Costing lookup or HDL submission.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Job and Set source | Resolve one JobCostSearchVO JobId with JSON boolean hasMore=false, then one matching effective-dated jobsLov SetCode with JSON boolean hasMore=false. |
| 2 | Legislative Data Group | Run one bounded server-side Name LIKE LDG candidate request at offset 0/limit 11; select the exact Name immediately or apply the bounded candidate rules. Seal the selected row's LegislativeDataGroupId, Name, and positive CostAllocationIdFlexNumber before runtime KFF. |
| 3 | Runtime Costing KFF for non-Create account work | For Update and Correct MERGE with account values, retain the existing order: resolve_runtime_costing_kff, resolve_costing_job_segment_qualifiers, and validate_costing_segment_value. Create follows the separate Create Dependency Order below. |
| 4 | Non-Create current allocation state | Resolve exact Update state. For Correct, End Date, and Zap, bind the exact Job, jobsLov, and LDG outputs into sealed context, aggregate PayCostSearchVO from offset 0 through JSON boolean hasMore=false with matching requested/returned paging, and seal one expanded, identity-bound Generic Costing item for every unique CostAllocationId and EffectiveStartDate split. Create follows the separate Create Dependency Order below and never uses genericCosting collection paging for absence. |
| 5 | Current HDL template | Complete core.data-loader source/schema review for the selected DAT members. |
| 6 | Approval and handoff | Bind Task Hook validation and fresh approval to the immutable archive and target environment. |
| 7 | Loader handoff | Record the accepted Content ID from the HDL service provider, Request ID, or redacted resume reference; do not wait or poll. |
| 8 | Optional status and verification | Only on an explicit user request, read the handoff status once. Use matching read-only Generic Costing GET only after terminal success. |

## Create Dependency Order

| Sequence | Create Step | Actions in Order | Gate Before Next Step |
|---|---|---|---|
| 1 | Parse the unambiguous user effective date before date-dependent GETs; resolve exact Job through JobCostSearchVO and effective-dated jobsLov; seal matching JobId, JobCode, and authoritative jobsLov.SetCode. | Input date validation; resolve_job_source; resolve_job_hdl_identity | Stop on ambiguous date, identity, or like-typed SetCode mismatch; a supplied SetName is a selector, not the HDL code. |
| 2 | Resolve exact LDG and retain the normalized YYYY-MM-DD date for REST. | resolve_legislative_data_group | Seal LDG ID, Name, positive CostAllocationIdFlexNumber, and the same normalized date; no KFF request yet. |
| 3 | Call check_active_job_costing_record with the sealed JobId, LDG ID, and date. | check_active_job_costing_record | JSON boolean true blocks immediately; only exact false permits the future action. No KFF, qualifier, Value Set, or HDL work on a blocked branch. |
| 4 | Call check_future_job_costing_record with the same sealed JobId, LDG ID, and date. | check_future_job_costing_record | A valid result date blocks and is retained; only HTTP 200 exact {"result":null} permits KFF. Empty body and malformed results fail closed. |
| 5 | Resolve runtime KFF, then Job-applicable qualifiers, then validate each supplied account value through its runtime Value Set. | resolve_runtime_costing_kff;resolve_costing_job_segment_qualifiers;validate_costing_segment_value | Seal canonical Segment<N> mappings and exact values before account validation. |
| 6 | Validate COST-only account distribution and build both Create HDL DAT members with YYYY/MM/DD dates. | Local account validation; HDL render | Use jobsLov.SetCode, SourceType JOB, SourceSubType COST, and fractional proportion; require overall total 1. |
| 7 | Validate current template and final source, create the immutable ZIP, run Task Hook preview, obtain fresh approval, then hand off through the HDL service provider. | Existing source/template validation; immutable ZIP; Task Hook preview; fresh approval; the HDL service provider handoff | Preserve the existing archive, approval, and provider-owned gates defined in HDL Service Ownership and Apps Common Boundary. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| job_source | Job source | Yes | Create, Update, Correct, End Date, Zap, or verification | Lookup | Read-only Job Costing search plus exact jobsLov response with JSON-boolean terminal paging | resolve_job_hdl_identity | Supplies sealed JobCode, JobId-derived SourceId, and technical SetCode from the matching jobsLov row. | Provide an exact job selector; a SetName or SetId selects but never becomes the HDL key. | SealedJobSource;SealedJobHdlIdentity;JobCode;SetCode;JobId |
| legislative_data_group | Legislative Data Group | Yes | Create, Update, Correct, End Date, Zap, or verification | Lookup | Read-only shared LDG bounded Name LIKE candidate request and selected returned Name with a positive costing flex number | resolve_legislative_data_group | Supplies sealed canonical HDL LDG Name and Costing KFF structure context from the same selected row. | Provide LDG Name/text. Stop on no match, unresolved candidates, or too broad a search; a null, blank, zero, or invalid CostAllocationIdFlexNumber blocks KFF and package preparation. | SealedLdg;LegislativeDataGroupName;LegislativeDataGroupId;CostAllocationIdFlexNumber |
| job_costing_context | Job Costing history context | Yes | Correct, End Date, Zap, or date-effective history verification | Lookup | Sealed exact JobCostSearchVO, jobsLov, and LDG resolver outputs | resolve_job_costing_context | Prevents arbitrary caller SourceId or LDG substitution while history pages and history-detail fanout are validated. | Resolve the exact Job, jobsLov identity, and LDG before history paging. | SealedJobContext;JobIdDerivedSourceId;LegislativeDataGroupId;LegislativeDataGroupName |
| costing_kff | Runtime Costing KFF | Yes | Create only after create_active_absence and create_future_absence; Update or Correct MERGE with account values under their existing prerequisites | Lookup | Sealed exact LDG flex number followed by read-only runtime description, Job qualifier, and Value Set evidence | resolve_runtime_costing_kff | Supplies the actual Cost Allocation KFF structure and every runtime-column-to-`Segment<N>` HDL mapping for the selected LDG. | Stop on missing, ambiguous, or mismatched metadata; do not infer a segment column. | RuntimeSegmentDefinitions;RuntimeSegmentColumns;RuntimeLovContracts |
| costing_job_qualifiers | Job costing level segments | Yes | Create only after costing_kff; Update or Correct MERGE with account values under their existing prerequisites | Lookup | Same sealed LDG flex number and runtime KFF description | resolve_costing_job_segment_qualifiers | Restricts the runtime structure to Job-applicable segments. | Stop if no exact Job qualifiers or if a qualifier cannot reconcile with one runtime segment. | JobApplicableSegments;ProcessingPriority |
| costing_segment_values | Supplied account segment values | Yes | Create only after costing_job_qualifiers; Update or Correct MERGE with account values under their existing prerequisites | Lookup | Each Job-applicable runtime segment's LOV serviceRef and Value Set metadata | validate_costing_segment_value | Seals an exact Value and Description before its derived `Segment<N>` attribute is used in HDL. | Stop on incomplete paging, absent or conflicting exact Value, or missing LOV metadata. | ValidatedSegmentValues;ValidatedDescriptions;RuntimeSegmentColumns |
| create_active_absence | Active Costing Record Existence | Yes | Create, after exact Job, jobsLov SetCode, LDG, and normalized date; before Create KFF | Lookup | Sealed JobId, LDG ID, date and governed findExistingRecord read-only decision response | check_active_job_costing_record | Only exact result JSON boolean false proves active absence; boolean true blocks Create before future or KFF. | Do not run futureRecordExists, KFF describe, qualifiers, Value Sets, or HDL on true or invalid result. | ActiveCostingRecordExists |
| create_future_absence | Future Costing Record Existence | Yes | Create, after active JSON boolean false and before Create KFF | Lookup | Same sealed JobId, LDG ID, date and governed futureRecordExists read-only decision response | check_future_job_costing_record | Only HTTP 200 exact {"result":null} proves future absence; a result date blocks Create. | Stop on empty body or any malformed result; retain a future date and do not run KFF, qualifiers, Value Sets, or HDL. | FutureCostingRecordExists;FutureCostingEffectiveStartDate |
| current_allocation | Current allocation | Yes | Update, Correct, End Date, or Zap | Lookup | Read-only Generic Costing response and sealed effective history when history is required | query_job_costing_history_accounts | Supplies exact Update state, resolves sealed history-split parent and child evidence for Correct, identifies the exact last parent for End Date, or supplies the full sealed logical parent/account/history evidence for Zap. Every detail must bind CostAllocationId, EffectiveStartDate, EffectiveEndDate, sealed LDG, sealed JobId-derived SourceId, JOB, CostAllocationRecordId, strict terminal paging, and complete child expansion. | Provide a narrower effective-date identity when results are unexpected. | ParentState;AccountState;SealedJobContext;SealedEffectiveHistory;SealedHistoryDetails |
| correct_merge_sequence | Correct MERGE sequence | Yes | Existing-child or new-child Correct MERGE | Lookup | REST-resolved sequence in current task state when available; otherwise explicit user-provided HDL input | resolve_job_correct_sequence | The documented history and Generic Costing GETs can omit SubTypeSequence, so the workflow requests it instead of inferring it. A separate Correct child DELETE does not use this dependency. | Provide the exact positive SubTypeSequence on each MERGE action when REST does not return it. | SubTypeSequence;SequenceSource |
| hdl_template | HDL template and component capability | Yes | Create, Update, Correct, End Date, or Zap | Verify | core.data-loader source/schema review; target-environment CostAllocationV3 Component Details, Date Effectivity evidence for End Date only | | Confirms the rendered members and columns and applies the End Date DAT shape and HDL SET instructions checks from ora_input_validation.md to the final source bytes only for each check's stated operation scope. Before End Date rendering, require evidence that CostAllocationV3 in the target environment supports changing the last effective end date. ReplaceLastEffectiveEndDate is an Oracle special attribute that need not appear in the template or Attributes tab; permit its template-membership exception only for End Date on that component with confirmed capability. No other absent attribute is covered by this exception. | Missing or negative capability evidence blocks End Date. If the shared validator rejects the confirmed special attribute, report a validator limitation and stop; do not substitute a SET instruction, suppress validation, or report a pass. | TemplateValidation; FinalSourceValidation; ComponentCapabilityEvidence for End Date only |
| approval | Fresh approval | Yes | Create, Update, Correct, End Date, or Zap | Verify | Immutable archive preview and Task Hook envelope | | Binds side effects to exact archive bytes and target environment. Zap and Correct child DELETE require explicit destructive confirmation as JSON boolean true for the same archive. Any corrected DAT or rebuilt ZIP invalidates the earlier validation and approval. | Produce a new ZIP, repeat final source/schema and Task Hook validation, and request fresh approval for its SHA-256 and target environment before handoff. | ApprovalFingerprint;DestructiveConfirmation |
| loader_handoff | Accepted loader handoff | Yes | Create, Update, Correct, End Date, or Zap | Verify | Accepted handoff response from the HDL service provider | | Gives the user a safe resume reference without requiring a terminal result. | Return initiated or pending, explain that the load can take several minutes, and offer a later status check. | ContentId; RequestId; ResumeReference |
| loader_status | User-requested loader status | Conditional | The user explicitly asks to check status or verify a prior handoff | Verify | core.data-loader status for the exact prior handoff | | Prevents a verification GET before a known successful import outcome while avoiding automatic polling. | If pending or a user-requested wait times out, report pending and offer a later check. If terminally failed, stop with diagnostics. | ContentId; RequestId; LoaderStatus |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact input or resolved evidence is already present. | Yes |
| Lookup | A documented read-only resolver can resolve the value, including either specifically governed Create decision POST action. | Yes |
| Verify | Template, approval, accepted loader handoff, or user-requested loader status evidence must be checked. | Yes |
| Blocked | Identity, KFF, template, approval, accepted-handoff, or required status evidence is absent or ambiguous. | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JCP.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->JCP.APPLY_DEFAULTS;blocked->JCP.HANDLE_ERROR;unsupported->JCP.HANDLE_ERROR | JCP.RESOLVE_REFERENCES | stop | After required read-only identities and state are resolved. |
