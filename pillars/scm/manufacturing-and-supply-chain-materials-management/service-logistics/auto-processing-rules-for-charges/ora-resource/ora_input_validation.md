# Auto Processing Rules for Charges: Input Validation

Sources: LIVE-2026-10-29 is the selected-environment REST descriptor and registered Data Loader schema. CORE-2026-10-29 is core/data-loader/scripts/rest_sample_data.py, coerce_dat_value, and its existing Boolean conversion regression test. These are distinct sources: current environment contracts and FSCR serialization.

This profile prepares new rules, updates only the Customer value on one verified existing qualifier, or appends new qualifier/condition children to one verified existing parent through the persistent core.data-loader session. The live qualifier descriptor advertises item PATCH; the core update-source contract encodes RestAction PATCH. LIVE-2026-10-29 also advertises collection POST for both children and registered parent RuleId linkage. Direct REST writes, general edits, upsert and delete remain outside this profile. Historical parent-only loader captures do not establish current coverage.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and target | Explicit new-rule create, existing Customer-qualifier update, or existing-parent child-addition intent, selected environment and active project/task Run Book binding | Block preparation | Resolve the selected project and environment; never reuse another environment's binding | Every operation | |
| Parent | Explicit RuleName and Boolean EnabledFlag; optional RuleDescription | Block preparation | Collect missing business inputs; validate against the current descriptor and loader schema | Parent create | verify_charges_rule_metadata |
| Conditions | At least one condition with a resolved RuleAttribute and at least one native minimum or maximum | Block preparation | Resolve the selected condition and validate limits under design enforcement | Complete rule create | resolve_condition_attribute |
| Qualifiers | For each supplied qualifier, a resolved RuleAttribute and unambiguous selected value | Block affected rule | Resolve the corresponding LOV and serialize its source-backed key into RuleValue | Qualifier supplied | resolve_qualifier_attribute |
| Customer selection | Exact customer or account selection, disambiguated within the selected environment | Block preparation | Resolve the customer; use PartyId as the Customer RuleValue, not the display name or account identifier | Customer qualifier supplied | resolve_charges_rule_customer |
| Registered source | Current parent and child template fields, accepted RestAction, parent linkage and user keys | Block preparation | Capture the complete schema with core.data-loader before preparing the source | Every loader operation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent text | Check current limits; LIVE-2026-10-29 advertises RuleName length 120 and RuleDescription length 240. Do not truncate or rename | Parent text supplied | verify_charges_rule_metadata |
| Enabled encoding | Require Boolean intent. Use core/data-loader/scripts/rest_sample_data.py coerce_dat_value with the captured EnabledFlag detail: true becomes Y and false becomes N. Verify the result fits the captured String length 1 schema. This is the shared FSCR conversion contract, not a code inferred from length or a sample placeholder | EnabledFlag supplied | |
| Server-owned create fields | Prepare RuleName, RuleDescription, EnabledFlag and child business fields; omit RuleId, RuleDetailId, ObjectVersionNumber and audit fields on create. Do not invent IDs or versions; use captured parent user-key fields to link loader children | New parent and children | verify_charges_rule_metadata |
| Identifier shape | The current descriptor advertises string BigInt IDs with precision 18; preserve decimal text without floating-point conversion. Never require an integer object for a string ID. Existing customer updates require verified parent/child identity and a current version | Identifier-bearing evidence | verify_charges_rule_metadata |
| Loader parent keys | Require both children to name chargesAutoProcessRules as ParentBusObjFileDiscriminator. Their parent RuleId metadata must expose PARENT reference semantics and the current user-key alternatives; LIVE-2026-10-29 uses EnabledFlag and RuleName. For create, populate those captured fields consistently. For an existing customer update, use the verified parent RuleId and child RuleDetailId; never invent an ID | Child source preparation | |
| Condition and qualifier fields | Use captured types and lengths. Current RuleAttribute is string length 60; RuleValue, RuleValueMinimum and RuleValueMaximum are string length 240. Keep numeric business validation in design enforcement | Child fields supplied | verify_charges_rule_metadata |
| Read-only fields | Do not submit audit fields, RuleAttributeMeaning, RuleValueMeaning, CustomerName, TechnicianName, DocumentType, ServiceCategory, WorkOrderType or BusinessUnit as writable business aliases | Source preparation | verify_charges_rule_metadata |
| Operation | Use RestAction POST for each new component through the captured loader schema. Do not turn a name conflict into PATCH or upsert | New rule source | |
| Existing Customer update | Require exactly one existing CUSTOMER_CD qualifier under the uniquely resolved parent; capture current RuleId, RuleDetailId and ObjectVersionNumber. Permit only RuleValue as the requested business change; optional unchanged RuleAttribute must remain CUSTOMER_CD. Use RestAction PATCH, omit parent/condition data rows and all unrelated business fields, and preserve the current version as captured. Require user confirmation of corrected publication after a known payload-exclusion defect | Existing Customer qualifier update | find_charges_rule_customer_qualifier |
| Directional bound inputs | When the user accepts native-field mapping without an equality guarantee, map greater-than input to RuleValueMinimum and less-than input to RuleValueMaximum. Validate only supplied endpoints; compare maximum to minimum only when both are supplied. Omit an unspecified endpoint. Preserve exact values, never infer equality behavior, shift endpoints or invent epsilon. If strict equality exclusion remains required, retain the boundary-verification gate | Comparison input supplied | |
| Existing-parent child additions | Require one exact parent and complete current qualifier/condition collections. Reject an existing identical qualifier/key or existing condition code rather than creating duplicates. Prepare only the new child rows with verified parent RuleId and RestAction POST; omit root data rows, existing children, new child IDs, versions and audit fields. Require current registered parent linkage and child collection POST support. Preserve all existing business values | Append qualifier or condition | find_charges_rule_children |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APRC.INPUT | decision | 10 | validate_input | valid->APRC.LOOKUPS;missing->APRC.ERROR;invalid->APRC.ERROR | none | stop | Validate the selected new-rule create, targeted Customer update or child-addition profile and captured loader fields; reject any other operation |
