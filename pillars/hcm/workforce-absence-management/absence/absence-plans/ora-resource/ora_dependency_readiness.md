# Absence Plans Dependency Readiness

## Execution scope

This resource describes Absence business-object data. Apply the
[execution routing boundaries](../../references/execution-routing.md) before selecting an executor.
Data Loader instructions here do not route profile-option, lookup/value-set
definition, or flexfield-definition/deployment changes through an Absence
business object; enter the selected Apps Common provider for those operations.
Setting values in already-deployed business-record DFF/DDF segments remains
part of the owning Absence object workflow.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current resource contract | Refresh absencePlans describe metadata before validating parent, child, or flexfield data |
| 2 | Plan type decision | Before every create or captured profile, retain an explicit plan type. If a code is omitted, map one exact user-selected Plan Type Name from the matrix to its code, or classify the supplied policy description and propose a type only for one clear intent. If no policy description is supplied or no unique intent matches, ask the user to choose a plan type before applying defaults or preparing the DAT. |
| 3 | Qualification or No Entitlement policy decision | When unpaid tracking could be Qualification or No Entitlement, require a stated policy direction or an exact answer to the two-way clarification before retaining Q or N, applying a profile, or preparing the DAT. |
| 4 | Balance frequency source and repeating period | When a requester asks for Repeating period, repeating monthly, or a Monthly* period, resolve the balance source and one existing exact period before applying defaults or preparing the DAT |
| 5 | Plan type profile | Resolve a type only after it is explicit or user-confirmed, and after the Qualification or No Entitlement policy decision when applicable |
| 6 | Calendar period anchor | When plan type is Accrual (`A`) or No Entitlement (`N`) and period type is Calendar (`C`), obtain explicit CalendarStartDay and CalendarStartMonth; do not default either value |
| 7 | Legislative scope | For creation require supplied or explicitly confirmed legislation; for read-only discovery retain its documented US default. Resolve it to one territory, then resolve a supplied LDG ID or exact name, or discover authorized LDGs using the selected legislation and supplied organizational context. Require selection when candidates remain ambiguous |
| 8 | Existing plan identity | For a read-only history or mutation request, accept either a supplied primary key or an exact-name lookup scoped by legislation and lookup as-of date; require and validate the selected PlanId with an explicit operation-specific date before a date-scoped mutation, or at its recorded lookup as-of date with explicit complete-deletion scope for the selected logical target for ZAP |
| 9 | Complete plan history | For AC9, traverse every effective-date boundary for the selected PlanId and retrieve the full physical plan record for each discovered slice before deriving the history-only display |
| 10 | Child identity | For any child update, correction, or delete, resolve the exact current child after the parent |
| 11 | Operation-relevant LOV set | For the exact parent or child operation, accept requester-supplied display names, classify every supplied and dependency-affected value through current target REST describe metadata or an existing named REST resolver, require one current/effective compatible result, and retain only the returned code/ID for DAT output while keeping the matched name in the summary |
| 12 | Date-effective loader contract | Refresh the registered UCM template, use a requester-supplied or explicitly user-confirmed current-system-date business date for a create, require an explicit date for a date-scoped non-create, or explicit complete-deletion scope for the selected logical target for ZAP without a range date; derive the operation-specific effectiveOf, and omit physical EffectiveStartDate from parent and included supported sections |
| 13 | Flexfields and final loader contract | Resolve only current flex contexts; core.data-loader separately validates the current template, source shape, preview, and approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| advanced_plan_search | AC1 read-only list and filters | Conditional | Plan list/view or multi-filter request | UI search | Requested search filters and authorized Absence Plans work-area access | search_absence_plans_advanced | The work area provides the required LDG and Management display columns and system-date/Active defaults | Use only the Absence Plans work-area controls and return candidates without DAT preparation; do not require a plan name or creation inputs | CandidateAbsencePlans and display context |
| plan_type | Absence plan type | Yes | Every create request or a captured conditional profile is needed | Verify | Explicit AbsencePlanTypeCode, exact user-selected Plan Type Name mapped through the matrix, or one policy-intent proposal plus explicit user confirmation | resolve_absence_plan_type_intent | A policy description can support a proposal but cannot choose a plan type. A current describe default, a capture, and a plan name are not customer decisions. | Retain an explicit code or exact matrix name. Otherwise, when exactly one matrix intent matches, ask The description maps to [Plan Type]. Should I create a [Plan Type] plan? Wait for an affirmative response. For possible Qualification or No Entitlement, complete the entitlement-policy decision first. When no policy description is supplied, or no, multiple, or conflicting intents match, ask the user to choose Accrual, Qualification, No Entitlement, Agreement, Compensatory, or Donation. | ProposedAbsencePlanTypeCode; ProposedAbsencePlanTypeName; PlanTypeConfirmationQuestion; ResolvedAbsencePlanTypeCode only after explicit compatible selection or confirmation |
| entitlement_policy_direction | Qualification or No Entitlement policy decision | Conditional | Unpaid tracking could be Qualification or No Entitlement, or Q or N is supplied or proposed | Verify | A statement that the plan determines entitlement or qualification, a statement that it only tracks time with no entitlement or qualification assessment and no accrual balance, or the exact user reply Qualification or No Entitlement to the two-way clarification | resolve_absence_plan_type_intent | An unpaid-tracking request alone does not safely distinguish Qualification from No Entitlement. | Ask: No entitlement policy was provided. Is this a Qualification plan or a No Entitlement plan? Do not retain Q or N until the user makes the compatible selection. | EntitlementPlanTypeClarificationQuestion; PlanTypeConflictQuestion when applicable; ResolvedAbsencePlanTypeCode only after compatible selection |
| plan_type_profile | Captured conditional profile | Yes | A source-backed preparation default is needed | Lookup | Resolved AbsencePlanTypeCode | resolve_absence_plan_default_profile | Differences such as period, UOM, vesting, carryover, and display values depend on plan type | For an unprofiled type, provide each needed value explicitly and obtain current product guidance | Conditional preparation values for the resolved type |
| calendar_period_anchor | Calendar start day and month | Yes | A create request resolves to plan type `A` or `N` and period type `C` | Verify | Explicit CalendarStartDay and CalendarStartMonth | refresh_absence_plans_describe | Calendar-based Accrual and No Entitlement plans require an explicit calendar anchor under this task policy | Provide both values; do not infer or reuse a captured calendar anchor | CalendarStartDay; CalendarStartMonth |
| balance_frequency_repeating_period | Balance Frequency Source and Repeating Period | Conditional | A requester says repeating, repeating monthly, names a repeating period, or approves a Monthly* candidate | Lookup | Explicit exact period name or user-confirmed Monthly* candidate; current target mapping evidence | resolve_absence_plan_repeating_period | A calendar plan term and a worker's Person primary frequency are not a selected Repeating Period | Resolve one existing exact period. A generic Monthly* search may continue only with one candidate; otherwise request a selection. Never create a repeating period, use a payroll frequency, or substitute a plan-term calendar. | ResolvedBalanceFrequencySource; ResolvedAccrualPeriodFrequencyCode; ResolvedRepeatingPeriodName; ResolvedRepeatingTmPeriodId; ResolvedRepeatingPeriodRelationshipField |
| legislative_scope | Legislation | Yes | Every create request | Lookup | Supplied or explicitly confirmed LegislationCode or display name | resolve_absence_plan_legislation | A territory must resolve once before it is carried into the Data Loader source | Ask for missing creation legislation; retain the resolved TerritoryCode. Core data-loader validates the final source values. | LegislationCode |
| legislative_data_group | Legislative Data Group | Yes | Every create request | Lookup | Resolved legislation, optional organizational context, and optional supplied LegislativeDataGroupId or exact LDG name | resolve_absence_plan_legislative_data_group | The create loader requires a numeric LegislativeDataGroupId, but the requester need not know it before authorized candidate discovery; captured ID 202 is not portable | Discover authorized candidates when the LDG is omitted; require selection when more than one eligible candidate remains. Resolve a supplied ID or exact name within the legislation and retain only the current resolved ID | LegislativeDataGroupId; legislative data group name |
| eligibility_profile | Eligibility Profile for a plan child | Conditional | An `eligibilityProfiles` child is created, a profile value is supplied or controller-dependent during update/correction, or the selected operation requires BenefitsEligibilityProfileId for identity | Lookup | Exact profile Name or numeric BenefitsEligibilityProfileId when operation-relevant | resolve_absence_plan_eligibility_profile | The child stores a current profile identifier; an observed ID or name is not portable LOV evidence | Resolve one current exact profile and retain only its returned identifier in the DAT when operation-relevant. Do not demand an unchanged profile value for an identity-only correction, end date, delete changes, or ZAP; retain the exact returned PlanEligibilityProfileId and parent relationship under the non-create identity rules | BenefitsEligibilityProfileId; resolved eligibility-profile name |
| existing_plan | Existing Absence Plan identity | Yes | Every read-only history or mutation request | Lookup | AbsencePlanId with effective start and end dates, or exact PlanName scoped by LegislationCode and lookup as-of date; date-scoped mutations additionally require an explicit operation-effective date; ZAP instead requires explicit complete-deletion scope for the selected logical target | resolve_non_create_plan_identity | Name can be duplicated across legislations, and a lookup date must not silently become a mutation date | Supply the exact ID and dates, or exact name plus legislation/as-of date. A history-only read uses the resolved slice as its traversal seed. Before mutation preparation, supply the date-scoped operation date or explicit complete-deletion scope for the selected logical target for ZAP and retain only the primary-key-validated identity. ZAP uses the recorded lookup as-of date for identity validation, not as a range date. | ResolvedAbsencePlanId; ResolvedEffectiveStartDate; ResolvedEffectiveEndDate |
| plan_history | Complete effective-dated plan history | Conditional | AC9 history request | Lookup | Exact selected AbsencePlanId and one exact seed slice | retrieve_absence_plan_effective_history | One as-of row cannot represent all physical rows in the logical plan | Traverse adjacent returned boundaries, retrieve the full record for each slice, and display only the derived history rows | PlanHistoryRows and retained type, legislation, LDG, and composite dated identity per row |
| plan_keyword_search | Absence Plan candidate search | Conditional | A requester supplies PlanNameKeyword | Lookup | Nonblank keyword; LegislationCode or display name, defaulting to US when omitted; lookup as-of date, defaulting to current system date when omitted | search_absence_plans_by_keyword | A contained-name search can intentionally return multiple plans | Return every candidate and require a user selection before mutation preparation | CandidateAbsencePlans; ResolvedLegislationCode; ResolvedLookupAsOfDate |
| existing_child | Existing child identity | Yes | Every child update, correction, or delete | Lookup | Returned child identity or exact source-documented child keys and effective dates | find_absence_plan_child_by_returned_key | Parent identity is insufficient for an effective-dated child operation | Provide the exact child identity; do not reuse a generated ID from a create source | ResolvedChildCollection; ResolvedChildIdentity; ResolvedChildEffectiveStartDate; ResolvedChildEffectiveEndDate |
| current_resource_contract | Current absencePlans resource contract | Yes | Every request that supplies a field, child section, DDF, or DFF | Lookup | Registered resource absencePlans | refresh_absence_plans_describe | The source describe is authoritative for fields, children, and flex metadata | Refresh the contract in the target environment; remove fields not returned | Current parent and child field contract |
| component_lov_values | Operation-relevant parent and child LOV values | Yes | Every parent or child create, update, correction, end-date, delete-changes, or ZAP request | Lookup | Exact requester-selected display names; refreshed target REST describe bindings; documented target REST resolvers; changed controllers; operation date for date-scoped actions or recorded lookup as-of date for ZAP; exact target identity | validate_absence_plan_component_lovs | A display name must be translated to the current field-compatible code or ID before DAT preparation; a prior result or trial load does not prove current validity | Resolve the complete relevant set through target REST. Use exact name matching now and reject description matching. For update/correction re-resolve changed and controller-dependent values; for destructive operations validate identity/scope values and mark untouched business LOVs not applicable. Stop if any relevant field has no source-backed binding. | ValidatedComponentLovs with supplied name and returned code/ID; NonApplicableUntouchedLovs |
| dataloader_date_effective_contract | Date-effective Data Loader contract | Yes | Every parent or included child/DFF Data Loader preparation | Lookup | Registered Data Loader business object absencePlans and a requester-supplied or explicitly user-confirmed current-system-date business date for a create; explicit business date for a date-scoped non-create, or explicit complete-deletion scope for the selected logical target for ZAP | refresh_absence_plans_dataloader_template | The UCM template, not REST describe, governs DAT columns and effectiveOf support | Require effectiveOf on the parent and every included supported section; derive its operation-specific value from the resolved business date or date-free ZAP scope and omit physical EffectiveStartDate | Current DAT effectiveOf support and derived value |
| flex_context | DDF or DFF context | Conditional | DDF or DFF data is supplied | Lookup | Flex kind, supplied context, and current describe response | resolve_absence_plan_flex_context | Contexts and segments are deployment-specific | Provide the intended context and segment values; do not reuse US, GB, or observed legislative contexts blindly | __FLEX_Context and current allowed segments |

## Requested Eligibility Profile Creation

Explicit creation and create-if-missing intent follows the
[Benefits eligibility handoff](../../references/eligibility-profile-handoff.md).
Creation is owned by `hcm.benefits-configuration.benefits-eligibility.eligibility-profiles` through SKILL.md,
not by the lookup resolver or this task's local rule registry. Require verified
provider completion, then resume this task from its start node and re-run
`resolve_absence_plan_eligibility_profile` before association. A failed lookup, missing
profile, or supplied name alone never authorizes creation. Identity-only
maintenance retains its existing operation-relevant dependency rules.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | An explicit required identity or current metadata value is already present and validated | No lookup needed; continue |
| Lookup | A documented read-only resolver can map the supplied value to one current value | Run the read-only lookup only |
| Verify | The current Data Loader sample requires an explicitly supplied target value for which this source set provides no portable default | Verify the sample requirement; do not create or infer a related record |
| Blocked | A required identity, current contract, exact match, or supplied target value is absent or ambiguous | No; stop and request the missing business value |
| Metadata gap | The current target metadata cannot establish a field, context, child, or loader header | No; refresh metadata or obtain the missing product contract before preparation |

## Data Loader Handoff

The current Data Loader template, target LOV enforcement, immutable artifact validation, preview, approval, and any loader diagnostics belong to core.data-loader. This task hands off only after its task-local validation graph succeeds; it does not claim a separate Fusion REST adapter for Data Loader metadata.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.RESOLVE_DEPENDENCIES | step | 20 | resolve_dependency | ready->AP.RESOLVE_PLAN_IDENTITY;blocked->AP.HANDLE_ISSUE | AP.VALIDATE_INPUT | stop | After required inputs are classified and before plan identity resolution or defaults are considered |

## Conditional Fast Formula Dependency and Resume

Apply the [shared Absences contract](../../references/fast-formula-dependency.md)
only to affected formula attachments. Persist formula_dependency_resolution and
formula_dependency_handoff in the existing blueprint/run outputs. The owner
verifies identity, expected type, scope, effective coverage and compiled-valid
state; this task retains exact attachment selectability and component bindings.
A missing formula with explicit create-if-missing intent, or a persisted
formula with requested compilation work, returns owner_work_requested and
FORMULA_CREATE_AND_RESUME. Continue the existing owner workflow, gathering only
missing business inputs; preserve separate save, compile and consumer approvals.
Missing/uncompiled results without requested owner work return a recovery offer;
failed/incomplete reads remain failures. After verified owner completion, the
original compound request automatically re-enters this task at its registry
start_node, revalidates the exact attachment and prepares the consumer preview.
A consumer binding/LOV failure is an attachment blocker, not another FF create.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.CHECK_FORMULA_DEPENDENCY | decision | 38 | resolve_dependency | not_required->AP.RESOLVE_REFERENCES;resolved->AP.RESOLVE_REFERENCES;missing->AP.FORMULA_HANDOFF_REQUIRED;uncompiled->AP.FORMULA_HANDOFF_REQUIRED;owner_work_requested->AP.FORMULA_CREATE_AND_RESUME;ambiguous->AP.HANDLE_ISSUE;incompatible->AP.HANDLE_ISSUE;lookup_failed->AP.HANDLE_ISSUE | AP.RESOLVE_PLAN_IDENTITY | stop | Before existing formula attachment lookups, apply the shared contract for selected/changed/revalidated formulas; return not_required for unrelated work, unchanged references, plain View or History. Validate each component/attribute independently and retain owner evidence. Return owner_work_requested only after a successful complete missing lookup plus explicit creation intent, or for a persisted formula with requested compilation; preserve pending jobs and all completed attachments. |
