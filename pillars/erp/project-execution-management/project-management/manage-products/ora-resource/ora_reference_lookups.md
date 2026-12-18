# Manage Products Reference Ownership

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.REFERENCE_POLICY | step | 20 | evaluate_result | deferred->MPR.DEPENDENCIES | MPR.IDENTITY | stop | Record business-validation ownership without querying references |

## Reference Validation Ownership

Initial validation checks the input and native file contract only. Do not
query family existence, eligibility, language membership or installation,
current-product identity, or target uniqueness. Fusion FSM's business layer
owns these checks during the authorized native import. Record
deferred_to_native_business_layer; never label reference validity passed,
verified or overridden merely because preparation can proceed.

There is no pre-import live or local reference-validation resolver in this
task. A supplied native code is an input, not proof of a valid reference.
Native row diagnostics, rather than a predicted rejection, establish the
actual business outcome.

## Business Checks

| Reference or Condition | Owner | Stage | Handling |
|---|---|---|---|
| Family existence and eligibility | Fusion FSM business layer | Authorized import | Retain actual row diagnostics and supplied code |
| Product identity and name uniqueness | Fusion FSM business layer | Authorized import | Preserve actual insert, update or conflict outcome; a reused code may match an existing product |
| Language and SourceLang validity | Fusion FSM business layer | Authorized import | Preserve separate actual results for both supplied values |
| Saved-state correctness | Owning supported verification workflow | After actual operation | Compare intended and observed state before success or no-op claims |

## Native Representation Boundary

ProductFamilyCode, Language and SourceLang require native codes. Preserve an
explicitly supplied code. A name-only selector needs an independently
established native mapping through an existing documented owning workflow
before serialization. This task does not establish automatic name-only
resolution, a new endpoint or a local mapping authority.

Without that representation, retain the business selector and report
MPR.MAPPING_REQUIRED for the affected field. Do not infer that the reference
is nonexistent or ineligible, invent a code, serialize a display name as a
code, or transfer numeric source-system IDs. Independent shape checks may
finish; only the affected file remains unready.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Supplied native code | Preserve its text after required/type/length checks; no initial reference query |
| Name-only reference | Apply Native Representation Boundary; no invented lookup or guessed mapping |
| Unavailable reference validation | Keep deferred_to_native_business_layer; do not request a readiness override for this policy |
| Preservation context | Use established before-state only for safe update serialization; no initial existence or uniqueness query |
| Import and diagnostics | Delegate through core.data-loader's documented workflow and retain actual native results |
