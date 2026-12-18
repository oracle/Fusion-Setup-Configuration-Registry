# Values Defined by Criteria HDL Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| HDL route and object scope | ValuesDefinedByCriteria, Criteria, LiteralValuesForCriteria, ValueDetails, and calculation-type-specific CalculationValues components; METADATA headers and MERGE records | Block preparation | Use HCM Data Loader and the current target object export; do not substitute a REST create or update route | Every request | verify_values_defined_by_criteria_metadata |
| Target effective context | LegislativeDataGroupName, effective start date, and target environment | Block preparation | Supply the target LDG and an effective date in the target HDL format | Every component row | resolve_legislative_data_group |
| Root identity | ValuesDefinedByCriteriaCode, name, LDG, ValueDefinitionGroupCode, retrieval date type, calculation type, and PeriodOrUnit | Block preparation | Supply unique LDG-scoped root identity and validate the technical attributes against target metadata | Every root row | verify_values_defined_by_criteria_metadata |
| Criterion definition | CriteriaCode, sequence, operand, database item, LDG, group, and default designation when applicable | Block preparation | Supply a valid hierarchy design; use no literal for a default criterion | Every Criteria row | verify_database_item_and_criterion_contract |
| Literal condition | Criterion code, literal value, effective dates, and datatype-compatible operand | Block preparation | Supply literal rows only for non-default criteria; provide one or more literals only when the operand design supports them | A non-default criterion uses literal comparison | verify_database_item_and_criterion_contract |
| Leaf calculation value | ValueCode, criterion link, calculation type, UOM or currency, periodicity, and ValueIdentifier when multiple values share a criterion | Block preparation | Supply a unique leaf design compatible with the root and criterion | Every ValueDetails row | verify_calculation_value_contract |
| Calculation payload and record identity | CalculationValues row with the selected calculation-type-specific field and a complete target-supported record key | Block preparation | Verify both the parent reference and the calculation row's own identity against current target metadata; ValueIdentifier alone is not a calculation row key | Every executable calculation leaf | verify_calculation_value_contract |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| The LDG, group, hierarchy, root, criteria, leaves, and calculation payload are supplied | Continue | Resolve target metadata and referenced setup before constructing the HDL hierarchy | verify_values_defined_by_criteria_metadata |
| A default criterion has a literal, a non-default criterion lacks its required literal design, or hierarchy links are cyclic or out of order | Blocked | Correct the tree and component ordering before preparing the file | verify_database_item_and_criterion_contract |
| A leaf lacks CalculationValues or its calculation type, UOM, currency, periodicity, or identifier is incompatible | Blocked | Obtain target metadata and complete the leaf payload design | verify_calculation_value_contract |
| The target metadata export does not confirm a selected header or calculation payload field | Blocked | Stop; export View Business Objects attributes for the target release | verify_values_defined_by_criteria_metadata |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| HDL structure | Require target-exported METADATA header order and MERGE rows; parent rows precede dependent component rows | Every data file | verify_values_defined_by_criteria_metadata |
| LDG and uniqueness | Require root, criterion, and value names or codes to be unique within the target LDG | Every hierarchy | resolve_legislative_data_group |
| Retrieval date type | Accept effective date or date earned only when confirmed by target metadata; effective date is the documented default | Every root or criterion that specifies retrieval date | verify_values_defined_by_criteria_metadata |
| Criterion semantics | Require supported operand semantics, numeric sequence priority, datatype-compatible literals, and no literal for a default criterion | Every Criteria and LiteralValuesForCriteria row | verify_database_item_and_criterion_contract |
| Value identifiers | Require distinct ValueIdentifier values when multiple values exist for one criterion | Multiple ValueDetails rows share a criterion | verify_calculation_value_contract |
| Calculation compatibility | Require UOM, currency, periodicity, PeriodOrUnit, calculation type, and CalculationValues field to match the target contract | Every leaf calculation | verify_calculation_value_contract |
| Flat Amount payload field scope | For a literal Flat Amount use FlatAmountValue and the confirmed range bounds. Do not copy ValueDetails.ValueIdentifier into CalculationValues.ValueIdentifier merely to link the records: the named parent reference uses ValueCode and LegislativeDataGroupName. Oracle's location-allowance example populates the leaf identifier but leaves the calculation-row identifier blank. A populated calculation-row identifier requires independent calculation-type-specific evidence; an optional schema flag or matching leaf identifier is insufficient | A literal Flat Amount calculation is prepared | verify_calculation_value_contract |
| HDL calculation type representation | DefaultCalculationTypeCode, CalculationTypeCode, and OverrideCalculationTypeCode expect the calculation type base name. For Flat Amount use the target-confirmed Flat Amount base name; reject the UI/internal shorthand F in these HDL attributes. Do not apply this rule to unrelated UOM, retrieval-date, or PeriodOrUnit codes | A calculation type is supplied | verify_calculation_value_contract |
| CalculationValues named record key | Require nonblank ValueCode, LegislativeDataGroupName, and FromValue when using the target-confirmed named key. The numeric value 0 is a supplied FromValue, not a missing value. A complete separately validated source-system key may identify a new row; RangeItemId or GUID may reference an existing row only. Reconfirm alternatives against the current target export | Every CalculationValues MERGE row | verify_calculation_value_contract |
| CalculationValues parent versus record identity | ValueCode with LegislativeDataGroupName resolves the ValueId parent reference but does not complete the RangeItemId named key without FromValue. ValueIdentifier is not a substitute for FromValue | A calculation row uses named parent linkage | verify_calculation_value_contract |
| Calculation range bounds and create requiredness | ToValue is not part of the named key. Its optional metadata flag does not establish create readiness: request 64119 returned You must provide a value for the To Value attribute for a new Flat Amount CalculationValues range. Require both intended FromValue and ToValue for a new range and check FromValue is not greater than ToValue. An existing-row partial update may omit a bound only when target update evidence supports retaining it. Unknown create/update identity must not bypass this check. Obtain missing business bounds; do not invent them or default every range to example values | A CalculationValues range is created or its operation-specific requiredness is unconfirmed | verify_calculation_value_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VALUE_BY_CRITERIA.VALIDATE_INPUT | decision | 10 | validate_input | valid->VALUE_BY_CRITERIA.RESOLVE_DEPENDENCIES;invalid->VALUE_BY_CRITERIA.HANDLE_INPUT_ERROR | VALUE_BY_CRITERIA.CHECK_RELEASE | stop | Validate Values Defined by Criteria HDL inputs without inferring headers, codes, or calculation payloads. |
