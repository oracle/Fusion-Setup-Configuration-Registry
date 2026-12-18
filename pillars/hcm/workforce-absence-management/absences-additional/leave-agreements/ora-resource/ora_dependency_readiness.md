# Leave Agreements Dependency Readiness

Redwood current-version View, Create, Edit, and Delete are the supported business scope. For Edit or Delete, retrieve the exact current parent, full before state, and affected children before evaluating changed-field dependencies. Unchanged stored selections do not become new create inputs. Dated Update, Correction, End date, Delete changes, and caller-selected ZAP are unavailable business operations; internal date-free ZAP is the loader control for current whole-object Delete. Present supported choices without treating the whole task as blocked.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Supported operation and current identity | Distinguish View/Create/Edit/Delete. For existing-object requests resolve the exact current parent and requested child, read the full before state and affected children, and retain their identity and stored Start Date |
| 2 | Create Start Date or retained parent context | Normalize the new parent business Start Date for Create. Edit requires verified stored parent Start Date for internal RangeStartDate; whole-object Delete derives date-free RangeMode=ZAP. Neither accepts a new operation date; a supported child Add uses the verified stored parent Start Date |
| 3 | Agreement pattern and legislation | Resolve selected create values or UI-permitted changed values; retain unchanged stored values. Scope dependent selections to this context before proposing create-only coded defaults |
| 4 | Legislation- and date-scoped selections | Resolve supplied or affected Legislative Grouping and Certifications in the selected legislation and parent Start Date context; invalidate dependent evidence only when its applicable context changes |
| 5 | Target absence plans | On Create or added/changed entitlement rows, preserve valid exact identity or resolve the supplied exact Target Plan through its owning resolver. Do not demand new plan IDs for a plain parent Edit |
| 6 | Common codes and optional header selections | Resolve supplied or changed status, validation formula, partner rule, reasons, Event Type and eligibility rule. Management is the observed read-only value; coded default candidates apply only to Create |
| 7 | Eligibility dependency | For Create or an affected eligibility choice, resolve only the selected Formula or Profile dependency, using retained before state where unchanged; reject simultaneous or stale values |
| 8 | Conversion source and plan relationships | For Create or affected source/entitlement changes, resolve Source Absence Type within the existing declared scope and Source Plan through its returned plans link. Preserve valid stored mappings on plain parent Edit |
| 9 | Entitlement payment values | Resolve a supplied or changed Payment Percentage Display Formula per affected child, then Override Allowed only when that row has a valid formula; retained unchanged values remain part of the before state |
| 10 | Complete configuration and applicable impact | Create requires valid pattern-specific plan mappings. Edit reviews the full resulting configuration and affected children without requiring replacement rows. Whole-agreement Delete requires the exact parent and complete known child inventory. Disclose unknown downstream references; Fusion enforces deletion restrictions at approved load. A known protection constraint still blocks preparation |
| 11 | Registered Data Loader contract | Refresh BusinessObject absenceLeaveAgreementTemplates metadata and current template; verify selected parent/child action, identity keys and field support before source preparation |
| 12 | Operation-specific adapter controls | Use native Create RangeStartDate with physical EffectiveStartDate blank by default; Edit derives RangeStartDate from verified stored Start Date; whole-object Delete uses date-free RangeMode=ZAP. Neither changes stored dates |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| agreement_pattern | Supported agreement pattern | Conditional | Create or current UI explicitly permits a supplied pattern change | Lookup | Agreement type or AgreementPatternCode; retain stored pattern for unchanged existing parent | resolve_agreement_pattern_code | Pattern determines the allowed and required source fields | Select Agreement or Conversion for Create; plain parent Edit retains its stored pattern | AgreementPatternCode |
| legislation | Agreement legislation | Conditional | Create or current UI explicitly permits a supplied legislation change | Lookup | LegislationCode or territory display name; retain stored legislation for unchanged existing parent | resolve_agreement_legislation | The agreement belongs to one legislation | Supply Legislation for Create or permitted change; do not demand it again when exactly resolved from before state | LegislationCode |
| legislative_grouping | Legislation-compatible agreement grouping | Conditional | Legislative Grouping is supplied or its permitted legislation change invalidates retained evidence | Lookup | Exact grouping meaning or code and resolved legislation | resolve_agreement_legislative_grouping | The grouping LOV is filtered by legislation tag | Provide one exact Legislative Grouping only when selected or affected | LegislationGroupingCode |
| common_codes | Management, status, partner, and eligibility codes | Yes | Every create request | Lookup | Supplied values or conditionally proposed defaults | resolve_agreement_management_type | Every default must remain valid in the target environment | Review any proposed default or supply explicit supported values | ManagementTypeCode, StatusCode, PartnerRuleCode, EligibilityRuleCode |
| validation_formula | Agreement validation formula | Conditional | Validation Formula is supplied | Lookup | Exact formula name | resolve_agreement_validation_formula | The loader stores a formula identifier rather than the requester's name | Provide one exact Validation Formula | ValidationFormulaId |
| reason_codes | Denial and withdrawal reason selections | Conditional | Either list is supplied | Lookup | Ordered exact business meanings or codes | resolve_agreement_denial_reasons | Multi-select values must resolve completely and serialize deterministically | Provide exact, nonduplicate reason values | DenialReasonCode and WithdrawReasonCode |
| event_type | Agreement event type | Conditional | Event Type is supplied for Agreement | Lookup | Exact event-type meaning or code | resolve_agreement_event_type | Event Type is not valid for Conversion | Provide one exact Event Type for Agreement only | EventTypeCode |
| eligibility_dependency | Formula or profile selected by Eligibility Rule | Conditional | Create or affected eligibility selections use Formula or Profile | Lookup | Supplied exact Eligibility Formula or Eligibility Profile name, or a valid unchanged stored dependency | resolve_agreement_eligibility_formula | Only the selected rule's dependency may be populated; unchanged dependencies need not be re-entered | Provide the one missing or changed business value required by the selected rule | EligibilityFormulaId or EligibilityProfileId |
| source_absence_type | Existing source absence type in the declared resolver scope and agreement legislation | Conditional | Conversion Create or an affected source/entitlement change requires resolution | Lookup | Supplied or valid retained SourceAbsenceTypeId; exact supplied source name and resolved legislation | resolve_source_absence_type | Conversion relationships must match the declared resolver scope; a Source Plan name needs the returned plans child link | Supply the source only when missing or changed; retain the exact stored source for a plain parent Edit. Unsupported country/pattern prerequisites are a resolver gap, not permission to broaden filters | SourceAbsenceTypeId and transient plans child link when SourcePlanName is supplied |
| target_plan | Existing active Agreement target absence plan | Conditional | Create or an added/changed entitlement requires target-plan validation | Lookup | Supplied or valid retained TargetPlanId, or exact supplied TargetPlanName in each affected absenceAgreementPlans item; resolved legislation and parent business Start Date | resolve_target_absence_plan | New or changed mappings need one compatible plan identity; plain parent Edit does not create plan dependencies | Supply the Target Plan for each new or changed row; retain valid stored mappings when unrelated parent fields change | absenceAgreementPlans.TargetPlanId: valid retained, supplied or resolved AbsencePlanId |
| source_plan | Existing source absence plan associated with the resolved Source Absence Type | Conditional | Conversion Create or added/changed source/entitlement mappings | Lookup | Supplied or valid retained SourcePlanId, or exact supplied SourcePlanName; returned Source Absence Type plans link when a name is supplied | resolve_source_absence_plan | An affected Conversion mapping requires the correct source-to-target relationship; unchanged stored mappings remain valid context | Provide the missing or changed Source Plan; do not demand new source identifiers for a plain parent Edit | absenceAgreementPlans.SourcePlanId: valid retained, supplied or resolved AbsencePlanId |
| payment_formula | Plan-specific payment percentage display formula | Conditional | A plan item supplies Payment Percentage Display Formula | Lookup | Exact formula name for each plan item | resolve_agreement_payment_percentage_formula | Each child stores the formula identifier | Provide one exact Payment Percentage Display Formula per applicable plan item | absenceAgreementPlans.PaymentPercentDisplayFormulaId |
| override_allowed | Plan-specific payment override choice | Conditional | A plan item supplies Override Allowed | Lookup | Exact Yes or No meaning and a resolved payment formula in that item | resolve_agreement_override_allowed | The choice is disabled without the formula and must become a Boolean | Select Yes or No only after selecting the formula | absenceAgreementPlans.OverideFlag |
| certifications | Active documentation certifications valid on the parent Start Date | Conditional | A certification is added or changed, or its permitted context change invalidates prior evidence | Lookup | Supplied exact Certification Name or identifier, resolved legislation, and new or stored parent Start Date | resolve_agreement_certification | A new or changed association must be legislation-compatible and effective in the known parent context | Provide one compatible Certification per affected child; unchanged children are retained in the full before state | absenceAgreementCertifications.AbsenceCertificationId and transient resolved Certification name and effective dates |
| existing_template | Exact current leave agreement template identity | Conditional | View, Edit, Delete, or child maintenance under an existing parent | Lookup | AbsenceAgreementId or exact name plus supplied legislation/status | find_leave_agreement_template | Current-version review needs one exact parent identity rather than a selected date slice | Supply enough business context to resolve one current template; do not request a new operation date | Resolved current parent identity, stored Start Date and returned item links |
| existing_configuration | Full current configuration and affected child identities | Conditional | Full View, Edit, Delete, or child maintenance under an existing parent | Lookup | Exact current parent from find_leave_agreement_template and current describe evidence | read_leave_agreement_configuration | Identity discovery alone cannot supply full before state, affected children or field-completeness evidence | Retrieve the parent and declared child collections; name unavailable evidence before maintenance preparation | Full parent before state, complete child collections, exact affected child identities and section-completeness evidence |
| dataloader_contract | Registered Data Loader business object and current template | Yes | Every supported mutation request | Verify | core.data-loader read-only metadata for absenceLeaveAgreementTemplates | refresh_leave_agreement_dataloader_contract | Current metadata establishes action, section, identity-key and mutable-field support; an exposed effectiveOf column is not a dated lifecycle | Refresh metadata and rebuild stale source; missing Edit/Delete mapping blocks that execution only | Current selected-action loader contract and validation evidence |
| effective_context | Native Create context or current-version maintenance controls | Yes | Every supported mutation request | Satisfied | New parent Start Date for Create; verified stored parent Start Date for Edit and child Add; exact current identity for Edit/Delete |  | Create derives RangeStartDate; Edit derives internal CORRECTION with the verified stored Start Date; whole-object Delete derives date-free ZAP. No new Edit or Delete date is accepted | Review a disclosed Create date default if applied; Edit/Delete require no new operation date | Derived Create/Edit effectiveOf where required; date-free Delete effectiveOf; retained stored dates |

## Requested Eligibility Profile Creation

Explicit creation and create-if-missing intent follows the
[Benefits eligibility handoff](../../../absence/references/eligibility-profile-handoff.md).
Creation is owned by `hcm.benefits-configuration.benefits-eligibility.eligibility-profiles` through SKILL.md,
not by the lookup resolver or this task's local rule registry. Require verified
provider completion, then resume this task from its start node and re-run
`resolve_agreement_eligibility_profile` before association. A failed lookup, missing
profile, or supplied name alone never authorizes creation. Identity-only
maintenance retains its existing operation-relevant dependency rules.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable exact identities, full existing before state, affected dependencies and current selected-action metadata are present | No further dependency action; do not manufacture new child dependencies |
| Lookup | A documented code, type, or existing template must resolve | Read-only lookup only |
| Verify | The current registered Data Loader contract must be refreshed | Read-only core.data-loader metadata only |
| Blocked | A supported operation lacks an applicable exact identity, before state, dependency, known protection review, or adapter contract | Stop the affected execution, preserve its draft, and name the missing applicable evidence; do not invent a dependency-validation API for whole-agreement Delete |
| Unsupported | A dated Update, Correction, End date, Delete changes, or caller-selected ZAP operation is requested | No mutation; explain its unavailability and present applicable View/Create/Edit/Delete choices. Internal date-free ZAP remains the loader mapping for current whole-object Delete |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LA.CHECK_DEPENDENCIES | decision | 140 | resolve_dependency | ready->LA.ENFORCE_DESIGN;blocked->LA.HANDLE_ISSUE | LA.VALIDATE_EFFECTIVE_CONTEXT | stop | After supported-operation validation, full existing before state, applicable changed-field lookups, current metadata, create-only defaults, and operation-specific control validation; require impact evidence only where applicable |

## Conditional Fast Formula Dependency and Resume

Apply the [shared Absences contract](../../../absence/references/fast-formula-dependency.md)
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
| LA.CHECK_FORMULA_DEPENDENCY | decision | 55 | resolve_dependency | not_required->LA.RESOLVE_STATUS;resolved->LA.RESOLVE_STATUS;missing->LA.FORMULA_HANDOFF_REQUIRED;uncompiled->LA.FORMULA_HANDOFF_REQUIRED;owner_work_requested->LA.FORMULA_CREATE_AND_RESUME;ambiguous->LA.HANDLE_ISSUE;incompatible->LA.HANDLE_ISSUE;lookup_failed->LA.HANDLE_ISSUE | LA.RESOLVE_MANAGEMENT_TYPE | stop | Before existing formula attachment lookups, apply the shared contract for selected/changed/revalidated formulas; return not_required for unrelated work, unchanged references, plain View or History. Validate each component/attribute independently and retain owner evidence. Return owner_work_requested only after a successful complete missing lookup plus explicit creation intent, or for a persisted formula with requested compilation; preserve pending jobs and all completed attachments. |
