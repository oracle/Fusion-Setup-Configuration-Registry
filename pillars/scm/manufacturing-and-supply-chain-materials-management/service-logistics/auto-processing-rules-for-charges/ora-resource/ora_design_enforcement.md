# Auto Processing Rules for Charges: Design Enforcement

Sources: Oracle 26D [Set Up Charges Posting](https://docs.oracle.com/en/cloud/saas/service-logistics/26d/fasgs/set-up-charges-posting.html), verified 2026-10-29, requires a unique rule name, at least one condition and at least one endpoint per condition; it prohibits duplicate qualifier/value pairs. This profile validates whole-number limits and requires maximum to exceed minimum when both exist. Prepare the native minimum and maximum fields without inventing operators. These validation rules are not proof of inclusive or exclusive evaluation at equality.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Unique name | Verify a complete exact-name lookup reports no existing rule |
| 2 | Conditions | Require at least one resolved condition and one supplied native endpoint |
| 3 | Limits | Validate whole-number text and maximum greater than minimum when both exist |
| 4 | Qualifiers | Resolve each exact value through its source-backed key and reject duplicate code/key pairs |
| 5 | Handoff | Return validated facts to the persistent Data Loader session; that session owns preview, approval and submission |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New parent | Error | find_charges_rule | An exact rule name exists or collection completeness is unproven | Require a different explicit name or a separately supported update request | No automatic rename or upsert |
| Condition supplied | Error | resolve_condition_attribute | Condition code is not a unique live LOV match, both endpoints are absent, a supplied endpoint is not whole-number text, or maximum does not exceed minimum | Ask for corrected native limits; validate numerically without altering their text | No endpoint swapping, rounding or fabrication |
| Qualifier supplied | Error | resolve_qualifier_attribute | A code/value binding is unsupported or a duplicate resolved qualifier/key pair exists | Resolve the corresponding declared LOV and retain the source-backed key | No substitution of display labels or unrelated account keys |
| Customer qualifier | Error | resolve_charges_rule_customer | Customer is absent or ambiguous, or RuleValue differs from the selected PartyId | Use the unique selected customer PartyId under the verified qualifier-to-key contract | No guessed customer or account mapping |
| Targeted Customer update | Error | find_charges_rule_customer_qualifier | Captured source changes parent fields, conditions, qualifier kind or any other qualifier; identity/version differs from the verified existing record | Prepare only the one verified child update and preserve all other business values | No parent update, recreation or automatic conflict retry |
| Explicit exclusive comparison requested | Error | verify_charges_rule_metadata | The user still requires strict equality exclusion and has not accepted native-field mapping without an equality guarantee | Stop for authoritative boundary semantics; retain the user's operators and endpoints | No epsilon, endpoint shift or inclusive substitution |
| Existing-parent additions | Error | find_charges_rule_children | Parent is ambiguous, a requested new entry exists, current child POST or registered parent linkage is absent, or captured source changes existing rows | Prepare only the requested new children with verified parent RuleId and POST; preserve all existing rows | No root write, upsert, replacement or automatic retry |
| Native minimum and maximum requested | Error | verify_charges_rule_metadata | Captured source fields are unavailable or incompatible | Use the supplied native fields without claiming an equality behavior not established by the source | No inferred comparison operators |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_charges_rule | New-rule uniqueness or existing parent selection | Complete exact-name match count and selected parent | ora_reference_lookups.md |
| find_charges_rule_customer_qualifier | Existing Customer update | Verified child identity, parent and current version | ora_reference_lookups.md |
| resolve_condition_attribute | Every condition | Valid condition code | ora_reference_lookups.md |
| resolve_qualifier_attribute | Every qualifier | Valid qualifier code and supported value resolver | ora_reference_lookups.md |
| resolve_charges_rule_customer | Customer qualifier | Unique customer PartyId | ora_reference_lookups.md |
| find_charges_rule_children | Existing-parent child additions | Complete current children and absence of requested entries | ora_reference_lookups.md |
| verify_charges_rule_metadata | Every operation | Current fields and writable selected-operation contract | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APRC.DESIGN | decision | 50 | design_enforcement | valid->APRC.HANDOFF_GATE;blocked->APRC.ERROR | APRC.DEFAULTS | stop | Apply unique-name, source-backed value, native-bound and duplicate checks without changing requested business values |
