# Payroll Components Defaulting Rules

Apply defaults only after the operation, LDG, and required business references
are resolved. Bind each applied default into the internal approval-bound Task
Hook preview and immutable plan; `core/data-loader` owns the user-facing report.
A default never supplies consent and never carries from an earlier write
operation.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| UseAllTaxUnits | Lowercase string false, derived from the explicit request for a specific TRU | assign_reporting_establishment and current mode is true | No; disclose the mode change and retained assignment set | find_reporting_unit_assignments |
| RestAction | PATCH for the required existing-parent mode row; POST for each missing child row | assign_reporting_establishment | No; route-owned; never default an Update to Create | verify_registered_component_contract |
| UseAllTaxUnits | Lowercase string true, derived from explicit All-mode intent | set_all_tax_reporting_units after zero assignments are verified | No; never infer All from an empty set or a removal request | find_reporting_unit_assignments |
| RestAction | PATCH for the final existing-parent mode row | set_all_tax_reporting_units | No; never create a parent | verify_registered_all_contract |
| RestAction | PATCH for the existing reference row | update_registered_reference_display | No; no POST or native source-key fallback | verify_registered_reference_update_contract |
| DeductionContextUsageId | Exact same-operation child identity | update_registered_reference_display after business-key selection | No; internal loader targeting only, excluded from PATCH body | find_reference_children |
| TaxUnitId | Fresh selected EstablishmentId | assign_reporting_establishment or remove_reporting_establishment | No; route-owned and internal | find_tax_reporting_unit |
| RestAction | DELETE for the selected association only | remove_reporting_establishment after explicit intent and exact target resolution | No; no parent mode default or parent row | verify_registered_removal_contract |
| UseAllTaxUnits | Lowercase string true | Parent Create | No; an explicit false or specific-tax-unit request is unsupported rather than overwritten | |
| Sequence | Integer 1 | Reference Child Create and the user omitted sequence | No; preserve an explicit positive integer | |
| NavigationUse | Lowercase string false | Reference Child Create and Display in Overview was omitted | No; bind No to task validation while core owns user-facing output | |
| UsageType | T | Wage Basis Rule Reference is selected | Yes only by changing the business journey selection before Task Hook validation | map_reference_journey |
| UsageType | C | Calculation Factor Reference is selected | Yes only by changing the business journey selection before Task Hook validation | map_reference_journey |
| DeductionTypeId | Exact current parent ID | Native Reference Child Create | No; route-owned and internal | find_payroll_component |
| LegislativeDataGroupId | Exact current parent LDG ID | Native Reference Child Create | No; route-owned and internal | find_payroll_component |
| ContextId | Exact selected context ID | Native Reference Child Create | No; resolve from the business label | find_reference_context |
| SourceSystemId | Fresh collision-resistant DAT-safe operation identifier of at most 100 characters | Native Reference Child Create after Source System Owner selection | No; allocate once for this operation and retain internally with the resolved owner | resolve_active_source_owner |

## No-Default Inputs

Do not invent or inherit a Deduction Code, current or new Component Name,
Display Sequence, LDG, Component Group, parent, reference journey, context,
source owner, specific tax reporting unit, date, ID, link, object version, or
approval. If a required user-owned value is absent, remain in `collecting` or
`resolving` and return `NEEDS_INPUT` after the applicable read-only lookup.

## Application Rules

| Situation | What Happens |
|---|---|
| A new Create command begins | Allocate new operation state, re-resolve every reference, and recompute defaults. |
| A Parent Name Update begins | Apply no field default. Resolve a fresh exact parent snapshot and retain only the user-authored new name with the immutable code and LDG key. |
| A Parent Display Sequence Update begins | Apply no field default. Resolve a fresh exact parent snapshot and retain only the user-authored new sequence with the immutable code and LDG key. |
| A Parent Component Group Update begins | Apply no field default. Resolve a fresh exact parent snapshot and the user-selected distinct target Component Group; retain only the immutable code and LDG key plus the internally resolved target DeductionGroupId. |
| A Reference Display in Overview Update begins | Require explicit Yes or No, retain the existing sequence when omitted and apply no Create defaults. Use native source keys only for the selected native route. update_registered_reference_display resolves the existing child and parent internally without a native receipt; its PATCH has no source key, ContextId, UsageType or Sequence edits. |
| A Reference Delete begins | Apply no field default. Use retained source owner/source ID only for native delete_reference with an agreeing receipt. Otherwise select delete_registered_reference with fresh current child/parent/LDG identity and RestAction DELETE; no new source key, mode change, Sequence or display default. |
| A Parent Delete begins | Apply no field default. Require an agreeing successful task-owned Parent Create receipt, current zero-dependency safeguards, and the explicit disposable declaration; never infer consent, ownership, or disposability. |
| A compound ensure_reference_c request already supplies the context, Calculation Factor journey, and Display in Overview choice | Preserve those business values and derive UsageType C internally. For a registered packet use its current-state defaulting rule below; for a separate native Create default omitted Sequence to 1 and request a Source System Owner selection. A registered child Create needs no source owner. |
| A compound operation is unsupported or already satisfied | Apply no defaults and prepare no archive for that portion; continue the remaining supported queue. |
| A registered assignment packet is selected | Resolve parent, LDG and TRU internally; derive C for a requested Calculation Factor Reference, default Sequence to 1 only for a missing reference, and default omitted create display to No. For an existing reference retain its sequence unless the user explicitly requests a different one. Omit satisfied rows; never default a child surrogate ID, source key, audit/version field, date or rename. |
| A registered removal packet is selected | No business defaults. Retain parent mode; derive the exact parent, LDG and TRU internally, keep the root header only and one child DELETE. Add no source key, child ID, reference or parent row. |
| A replacement or All-mode workflow is selected | Apply no implicit desired-set default. Plan only the next stage; use its existing add/removal rules or the final true/PATCH rule. Preserve later business operations without preparing future approvals. |
| A default depends on an unresolved or ambiguous parent | Do not apply it; return the lookup classification. |
| An internally resolved child parent ID or LDG conflicts with the active parent | Return CATALOG_MISMATCH; never ask the user to reconcile raw IDs. |
| Core supplied captured records or native sources for Task Hook validation | Do not mutate the captured data. Require declared defaults and derived values to be present exactly; if correction is needed, return CATALOG_MISMATCH, cancel that session and validate corrected inputs in a new session. Do not serialize DAT/ZIP to apply defaults before approval. |
| A default or selected value changes after Task Hook validation | Rebuild through core/data-loader, invalidate the prior envelope and approval, and rerun task validation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCOMP.APPLY_DEFAULTS | decision | 6 | apply_default | applied->PCOMP.VALIDATE_NATIVE_CONTRACT;not_required->PCOMP.VALIDATE_NATIVE_CONTRACT;registered->PCOMP.VALIDATE_REGISTERED_CONTRACT;already_satisfied->PCOMP.EXECUTION_GATE;read_only->PCOMP.EXECUTION_GATE;invalid->PCOMP.HANDLE_ERROR | PCOMP.RESOLVE_REFERENCES | stop | Input and selected-route references are ready. Native writes use applied or not_required; assign_reporting_establishment, remove_reporting_establishment, set_all_tax_reporting_units, delete_registered_reference or update_registered_reference_display with a nonempty plan uses registered; zero-delta intent uses already_satisfied. Read-only and already-satisfied requests bypass load-source validation; never send registered rows to native validation |
