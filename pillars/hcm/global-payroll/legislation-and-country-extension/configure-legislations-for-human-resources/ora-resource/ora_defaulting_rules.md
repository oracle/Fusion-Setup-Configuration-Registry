# Configure Legislations for Human Resources: Create Defaults

Defaults initialize a new Create configuration only. Use the resolver definitions in ora_reference_lookups.md and record original state, applied value and resolver evidence. A proposed explicit value is validated before use; an invalid or unresolved override is not replaced by a default. Edit and Read-Only preserve installed values and do not initialize from these defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CLHR.DEFAULTS | step | 320 | apply_default | passed->CLHR.DESIGN;failed->CLHR.ISSUES | CLHR.REQUIRED_INCLUSION | stop | Apply only the documented Create defaults whose conditions hold, including Display Names for protected rows already included by design; other operations preserve their existing resolved state. |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| taxYearStartMonth | 01 | Create initialization; the user has not supplied a month. Validate the final month/day pair before completion. | No | |
| taxYearStartDay | 01 | Create initialization; the user has not supplied a day. Validate the final month/day pair before completion; a changed month never makes an invalid retained day acceptable. | No | |
| currencyName and currencyCode | The selected legislation's resolved default currency. No fixed country/currency mapping. | Create initialization; no user currency override is present and resolve_legislation_default_currency returned one valid default. A successful empty result supplies no default and leaves explicit currency selection required; a failed or ambiguous lookup supplies no value. | No | resolve_legislation_default_currency |
| payrollRelationshipRuleCode and payrollRelationshipRule | Default code I and its user-facing Meaning resolved from the current option catalog. | Create initialization; no user override is present. The literal code I does not provide an invented or hardcoded Meaning; resolve both canonical values before completion. | No | resolve_payroll_relationship_rule |
| deductionCard and deductionCardCode | No default. | Create; the user must explicitly supply or select a valid choice. Do not synthesize a value from sample choices. | No | |
| Payroll Relationship Type Mapping | Initialize the collection from all rows returned by find_default_relationship_mappings. There is no fixed row count or hardcoded row content. | New Create initialization only. Do not reinitialize after the user changes rows or deliberately leaves the collection empty. Each retained default row still requires its systemPersonTypeCode enrichment through the documented dependency resolver; initialization alone is not completion. | No | find_default_relationship_mappings |
| Element Classifications initial selection | Initially include rows whose returned Checked is Y. | New Create initialization using the complete resolved catalog. Apply subsequent user selections/removals under design enforcement; do not restore a deliberately removed optional row. | No | find_element_classification_options |
| elementClassificationDisplayName | elementBaseClassificationName | Create; a row becomes included and has no user-customized Display Name. Display Name is empty while the row is unselected in Create input presentation. Do not use a returned empty catalog DisplayName as the selected-row default. | No | |
| Payment Types initial selection | Initially include rows whose returned Checked is Y. | New Create initialization using the complete resolved catalog. Apply subsequent user selections/removals under design enforcement; do not restore a deliberately removed optional row. | No | find_payment_type_options |
| paymentDisplayName | paymentTypeBaseName | Create; a row becomes included and has no user-customized Display Name. The option catalog does not return a Display Name. Display Name is empty while the row is unselected in Create input presentation. | No | |
| Component Groups initial selection | Initially include rows whose returned Checked is Y. | New Create initialization using the complete resolved catalog. Apply subsequent user selections/removals under design enforcement; do not restore a deliberately removed optional row. | No | find_component_group_options |
| componentGroupDisplayName | componentGroupBaseName | Create; a row becomes included and has no user-customized Display Name. Display Name is empty while the row is unselected in Create input presentation. | No | |
| Balance Dimensions initial selection | Include rows whose returned Checked is Y while retaining the protected-suffix rows already included by CLHR.REQUIRED_INCLUSION. The protected-suffix policy is owned by design enforcement. | New Create initialization using the complete resolved catalog. Checked is not the immutability test; initialization must preserve protected rows even when Checked is N, and their Display Name is initialized by the following rule. | No | find_balance_dimension_options |
| balanceDimensionDisplayName | balanceDimensionBaseName | Create; a row becomes included, including by the protected-suffix design rule, and has no user-customized Display Name. Display Name remains customizable for protected dimensions and is empty while a row is unselected in Create input presentation. | No | |
| Existing validated user values and custom Display Names | No replacement default. | An explicit valid value or accepted collection edit already exists. Preserve it while the same legislation remains selected; the owning design rules govern a confirmed legislation change and reinitialization. | No | |
| Installed values in Read-Only and Edit | No Create default applies. | Read-Only or Edit; initialize from installed currentState, retain unchanged values and apply only validated supported proposals. | No | |
