# Preserve existing pricing values

Retain all baseline values outside the approved field set, including assignments and translations. Request explicit pricing parameters and threshold choices for a new profile. A documented UI default or a repeated value in an export is insufficient evidence to populate an FSM import field. Mark unknown defaults for review.

### Workbook behavior and evidence boundaries

SSP Constraint Rules v37, row 9, records the header view default M for FmvToleranceCode and child view expressions referencing parent pricing parameters. Verify when each expression runs and whether it affects the FSM import route. Preserve an existing explicit value and leave unresolved defaults out of the proposed change.

For each BO occurrence, consult the [field contract](../references/field-contracts.json), linked LOV and SSP37-PARENT_EXPRESSIONS / SSP37-RECALC_UI in the [product rules](../references/product-rules.json). Keep storage, entity, view, transient getter and UI defaults distinct. A provider or accessor can depend on organization, set, language, date, parent or iterator state. Preserve unresolved expression timing and source-value equivalence; never call a maintenance setter or side-effecting getter to resolve a read.
