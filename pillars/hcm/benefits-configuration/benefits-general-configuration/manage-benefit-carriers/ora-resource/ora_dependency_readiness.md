# Manage Benefit Carriers Dependency Readiness

The seven supplied optional reference checks use their declared live resolvers.
No related setup is created. Other operation-specific dependencies remain part
of the unresolved field contract; do not infer them from the task name.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| BEN_CARRIER.EXISTING | Existing target carrier | Yes | Update or Delete | Verify | Declared existing-record resolver result | find_existing_benefit_carrier | Mutation requires a confirmed existing target | Require one matching carrier; no match, conflicting selectors, ambiguity or unavailable verification blocks mutation | Existence evidence; matched identity remains in session memory |
| BEN_CARRIER.LOCATION | LocationName validation evidence | Conditional | benefitPlanCarriers.LocationName supplied | Verify | Declared live lookup result | resolve_carrier_location_name | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.FORMULA | ExtractCustomFormulaName validation evidence | Conditional | benefitPlanCarriers.ExtractCustomFormulaName supplied | Verify | Declared live lookup result | resolve_carrier_extract_custom_formula | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.STATUS | StatusMeaning validation evidence | Conditional | benefitPlanCarriers.StatusMeaning supplied | Verify | Declared live lookup result | resolve_carrier_status_meaning | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.PROCESSING_TYPE | ProcessingTypeMeaning validation evidence | Conditional | benefitPlanCarriers.ProcessingTypeMeaning supplied | Verify | Declared live lookup result | resolve_carrier_processing_type_meaning | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.FREQUENCY | FrequencyMeaning validation evidence | Conditional | benefitPlanCarriers.FrequencyMeaning supplied | Verify | Declared live lookup result | resolve_carrier_frequency_meaning | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.EXTRACT_TYPE | ExtractTypeMeaning validation evidence | Conditional | benefitPlanCarriers.ExtractTypeMeaning supplied | Verify | Declared live lookup result | resolve_carrier_extract_type_meaning | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |
| BEN_CARRIER.TRANSFER_TYPE | TransferTypeMeaning validation evidence | Conditional | benefitPlanCarriers.TransferTypeMeaning supplied | Verify | Declared live lookup result | resolve_carrier_transfer_type_meaning | Validate only a provided field | Preserve input; 403 is non-error unverified_forbidden and omission skips this check | Validation status only; no key or field default |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Blocked | Required dependency, authority, or reference contract is unknown | No |
| Satisfied | Documented dependency evidence passes its exact resolver contract | Only the declared lookup; creation requires a separately routed workflow |
| Skipped | Optional input is omitted | No lookup; continue without an error |
| Unverified | Optional field lookup returns 403 | No retry or creation; continue without a validation error and preserve unverified_forbidden |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_CARRIER.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | satisfied->BEN_CARRIER.ENFORCE_DESIGN;blocked->BEN_CARRIER.RETURN_ISSUES | BEN_CARRIER.EVALUATE_REFERENCES | stop | Reuse completed reference results without another request; omitted fields and unverified_forbidden are non-blocking; never create or modify related setup |
