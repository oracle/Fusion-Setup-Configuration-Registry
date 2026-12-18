# Manage Benefit Carriers Input Validation

Source: developer task/object selection; repository skill-design and error-handling
standards; developer-provided optional field lookup contracts. Generic schema
validation is delegated to core.data-loader using current target metadata.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request scope | Explicit operation, target environment, BEN_MANAGE_BENEFIT_CARRIER task identity, project context for a load | Stop before preparation | Obtain missing context through the routed workflow | Every implementation request | |
| Data Loader preflight | Successful core.data-loader validation against current selected-environment metadata for benefitPlanCarriers and each included section | Block preparation or load if metadata or validation is missing, failed or ambiguous | Use core.data-loader's declared metadata and source-validation workflow; do not maintain a separate carrier schema | Every preparation or load request | |
| Existing record selector | At least one of Name or CarrierId; accept the developer's CarrierdId input spelling as an alias for CarrierId | Stop Update or Delete without a selector; do not infer an identity | Supply an exact name or carrier ID through task input | Update or Delete rows | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Exact loader mapping | Require HDL and benefitPlanCarriers; reject mismatched or ambiguous mappings before preparation | Every request | |
| Existing record | Require the supplied Name and/or carrier ID to identify the same existing carrier through the named resolver; do not require both selectors | Update or Delete rows | find_existing_benefit_carrier |
| Carrier ID alias | Normalize CarrierdId to CarrierId in task context before lookup; if both spellings are supplied with conflicting values, fail input_validation; never emit CarrierdId as a DAT attribute or REST response field | Carrier ID supplied | |
| Data Loader schema delegation | Delegate headers, required fields, alternative keys, parent/child structure, types, lengths, enums and supported operations to core.data-loader's current metadata-driven validation for each supplied section and operation; preserve the optional-field override below | Each supplied row or section | |
| Dates and controls delegation | Delegate date formats, required dates and supported controls to core.data-loader's current per-section metadata and validation; omit unsupported controls and fail on missing or ambiguous metadata; do not invent an effectiveOf mapping or borrow one from another task | Each date or operation control | |
| Bulk failures | Retain safe row identifiers and independent errors; unresolved row errors block the dependent load rather than silently dropping records | Multiple records | |
| LocationName | Validate supplied value using its resolver; preserve input | benefitPlanCarriers.LocationName supplied | resolve_carrier_location_name |
| ExtractCustomFormulaName | Validate supplied formula name within the named formula-type finder; preserve input | benefitPlanCarriers.ExtractCustomFormulaName supplied | resolve_carrier_extract_custom_formula |
| StatusMeaning | Validate supplied meaning within its named lookup type; preserve input | benefitPlanCarriers.StatusMeaning supplied | resolve_carrier_status_meaning |
| ProcessingTypeMeaning | Validate supplied meaning within its named lookup type; preserve input | benefitPlanCarriers.ProcessingTypeMeaning supplied | resolve_carrier_processing_type_meaning |
| FrequencyMeaning | Validate supplied meaning within its named lookup type; preserve input | benefitPlanCarriers.FrequencyMeaning supplied | resolve_carrier_frequency_meaning |
| ExtractTypeMeaning | Validate supplied meaning within its named lookup type; preserve input | benefitPlanCarriers.ExtractTypeMeaning supplied | resolve_carrier_extract_type_meaning |
| TransferTypeMeaning | Validate supplied meaning within its named lookup type; preserve input | benefitPlanCarriers.TransferTypeMeaning supplied | resolve_carrier_transfer_type_meaning |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Any of the seven optional fields is omitted | skipped; no missing-input error and no lookup for that field | Continue remaining independent checks | |
| A supplied optional field's lookup returns 403 on any page | unverified_forbidden; warning evidence only, not invalid or verified | Preserve input and continue remaining fields; no validation error, exception, token refresh or retry solely for this 403 | |
| All supplied optional fields have been checked | Aggregate per-row and per-field results | Only invalid values or other lookup failures fail these checks; skipped and unverified_forbidden do not block this validation gate | |

Optional-field override: the seven named reference fields are optional for this
task, including when metadata marks one mandatory. Do not reject omission solely
because of that flag, invent values or run omitted-field lookups. Preserve the
current generated header and column order, leaving the cell empty when its column
is present. Keep all other metadata-driven checks. Do not coerce a supplied
reference value or populate an absent field from a lookup. Explicit null and blank
values follow core.data-loader's current input normalization and schema checks;
they are not proof of a valid reference. No separate carrier schema is required.
Apply the transfer defaults before schema validation in Create. The no-prompt
policy applies during intake and missing-input handling for every operation;
never resolve a metadata error by asking for those three transfer inputs.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_CARRIER.VALIDATE_INPUT | step | 10 | validate_input | valid->BEN_CARRIER.LOOKUP_EXISTING;invalid->BEN_CARRIER.RETURN_ISSUES | BEN_CARRIER.APPLY_DEFAULTS | stop | Validate normalized input after Create defaults, request scope and exact loader mapping; require a Name or carrier ID selector for Update/Delete and reject conflicting CarrierId/CarrierdId aliases; require metadata-driven preflight with the seven-field optional override; do not prompt for the three transfer inputs |
| BEN_CARRIER.EVALUATE_REFERENCES | decision | 27 | evaluate_result | accepted->BEN_CARRIER.CHECK_DEPENDENCIES;invalid->BEN_CARRIER.RETURN_ISSUES;failed->BEN_CARRIER.RETURN_ISSUES | BEN_CARRIER.LOOKUP_TRANSFER_TYPE | stop | Aggregate every field result: matched, skipped and unverified_forbidden are accepted; recorded no-match input errors are invalid; other lookup failures fail with their actual failure class; forbidden alone never fails validation |
