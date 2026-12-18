# Auto Processing Rules for Charges: Dependency Readiness

Fusion is authoritative for current metadata, identities and LOV membership. Qualifier-to-key bindings, resolver definitions and mechanics are owned only by ora_reference_lookups.md. No related setup is created automatically.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and schema | Verify active task/Run Book binding and current parent/child metadata |
| 2 | Rule identity | Verify new-name absence or uniquely resolve the existing parent and inspect its children |
| 3 | Condition and qualifier codes | Resolve exact meanings or codes in their distinct live LOVs |
| 4 | Qualifier value | Resolve the selected identity and its source-backed key |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| resource_contract | Current rule descriptor | Yes | Every operation | Verify | Selected Fusion environment | verify_charges_rule_metadata | Schema can differ by environment | Resolve metadata failure before preparation | Verified selected-operation fields and child definitions |
| rule_name | Unique name or existing rule identity | Yes | Every operation | Verify | Fusion rules collection | find_charges_rule | Create must not overwrite; update needs an exact existing parent | Resolve the intended operation and parent | Exact-name match count and parent RuleId |
| existing_customer_qualifier | Existing Customer qualifier | Conditional | Targeted Customer update | Verify | Fusion child collection | find_charges_rule_customer_qualifier | Update must identify one existing child and version | Resolve ambiguity before preparation | RuleId, RuleDetailId, ObjectVersionNumber |
| existing_children | Existing qualifier and condition collections | Conditional | Existing-parent child addition | Verify | Fusion child collections | find_charges_rule_children | Prevent duplicate additions and preserve existing records | Resolve parent mismatch, duplicates or incomplete collection before preparation | Verified parent and absence of requested new entries |
| condition_attribute | Condition code | Conditional | Condition supplied | Lookup | Fusion condition LOV | resolve_condition_attribute | Labels are not writable codes | Select one unambiguous condition | conditions.RuleAttribute |
| qualifier_attribute | Qualifier code | Conditional | Qualifier supplied | Lookup | Fusion qualifier LOV | resolve_qualifier_attribute | Qualifier and condition code sets differ | Select one unambiguous qualifier | qualifiers.RuleAttribute |
| customer_selection | Customer | Conditional | Customer qualifier | Lookup | Fusion customer LOV | resolve_charges_rule_customer | Display names can be ambiguous | Disambiguate account when needed | PartyId as RuleValue |
| technician_selection | Technician | Conditional | Technician qualifier | Lookup | Fusion technician LOV | resolve_charges_rule_technician | Organization can distinguish identities | Disambiguate technician organization | PartyId as RuleValue |
| document_selection | Source document type | Conditional | Document-type qualifier | Lookup | Fusion document-type LOV | resolve_charges_rule_document_type | Use a supported code | Select one document type | LookupCode as RuleValue |
| category_selection | Service request category | Conditional | Service-category qualifier | Lookup | Fusion category LOV | resolve_charges_rule_service_category | Business unit can distinguish categories | Disambiguate business unit | CategoryId as RuleValue |
| work_order_selection | Work order type | Conditional | Work-order qualifier | Lookup | Fusion work-order-type LOV | resolve_charges_rule_work_order_type | Integration can distinguish types | Disambiguate integration | WoTypeId as RuleValue |
| business_unit_selection | Business unit | Conditional | Business-unit qualifier | Lookup | Fusion business-unit LOV | resolve_charges_rule_business_unit | Display name is not its key | Select one business unit | BusinessUnitId as RuleValue |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Verified | Applicable complete lookup uniquely resolves | Continue the declared validation graph; no mutation by this node |
| Missing or ambiguous | Required identity is absent or multiple identities remain | Stop before source preparation or approval |
| Contract changed | Current metadata differs from the supported source mapping | Stop and update the owning contract from evidence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APRC.DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->APRC.DEFAULTS;blocked->APRC.ERROR | APRC.LOOKUPS | stop | Require successful applicable lookups in the selected environment; do not create related setup |
