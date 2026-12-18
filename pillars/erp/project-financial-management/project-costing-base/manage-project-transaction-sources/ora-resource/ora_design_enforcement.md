# Design Enforcement

This skill enforces its supported operation, intended scope and execution
contract, including the explicitly requested UI-aligned creation policy below.
This policy is a skill restriction, not a claim that FSM rejects the same inputs.
Fusion retains ownership of all other product validation. Do not simulate UI
events or silently change an explicit conflicting business choice. The disclosed
processing-size normalization below is the sole numeric input-policy exception.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Establish identity and scope | Resolve source/document/entry names and identify existing or predefined rows |
| 2 | Prepare representations | Use the input contract and requested-choice resolvers, including qualified blank encoding for the two unchecked optional flags |
| 3 | Enforce the requested creation policy | Apply documented missing-only raw-import proposals, require commitment type, reject conflicting explicit raw No, and validate the final native ZIP before Core capture. Disclose provenance; never modify a Core-captured source |
| 4 | Prepare immutable review | Present one parent-task package, exact target, operation and intended business settings |
| 5 | Hand off execution | Use core.data-loader approval and execution; Fusion validates product rules, and its outcome must be reported |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing or predefined row, update, deletion, extension or authored translation change | Error | resolve_transaction_source_hierarchy | Requested write exceeds the current new-user-defined scope | Refuse unsupported scope. Optional exact-column DFF values are allowed only on new user-defined rows under the input contract. Only the separately approved bounded exact-repeat experiment may resubmit its original fixture unchanged | No silent scope expansion |
| Requested name or business choice cannot be serialized | Error | resolve_transaction_source_input_codes | Required native representation or unique name-to-code mapping is missing or ambiguous | Return the exact unresolved mapping. Do not ask users to discover internal codes, guess codes or treat a partially observed domain as exhaustive | No guessed mapping |
| Numeric processing size supplied before package capture | Information |  | Invalid type, non-finite number, original value outside signed-long bounds, or rounded value outside signed-long bounds | Apply Processing Set Size Normalization below in scripts/prepare_create_inputs.py; retain original and prepared values for existing business review | Declared rounding only; no separate confirmation conversation or import approval bypass |
| Commitment source resolves to Yes | Error | resolve_transaction_source_input_codes | Import raw cost amounts does not resolve to Yes | Propose raw Yes only when omitted under ora_defaulting_rules.md. Reject an explicit conflicting value with raw_import_required; do not silently overwrite it. Commitment type requiredness belongs to ora_input_validation.md | Missing-only proposal; no explicit-value correction |
| Import burdened cost amounts resolves to Yes | Error | resolve_transaction_source_input_codes | Import raw cost amounts does not resolve to Yes | Require raw Yes under the requested UI-aligned policy. Missing raw uses the declared proposal; conflicting supplied raw is blocked with raw_import_required | Missing-only proposal; no explicit-value correction |
| Other accounting, expenditure-class, date-range or cross-charge combination | Information |  | No additional skill-side product business-rule blocker | Preserve intended settings. Fusion owns remaining validation; the new policy does not establish a Supplier Invoices-only class rule, automatic accounting reset or general UI-event simulation | No automatic business-value correction |
| One parent-task package covers selected business areas | Error | verify_transaction_source_package | Wrong task ownership or duplicate automatic submissions | Use the parent-task package and review its exact rows once. No artificial per-area accounting prerequisite service is required | No duplicate submission |
| Omitted native columns, explicit null or clearing requested | Error | verify_transaction_source_package | Required template columns are omitted or an unsupported clearing/null operation is requested | Keep every native header. Optional business input and an optional native column are different; use only qualified blank/default handling | No invented null sentinel |
| Production import requested | Error | verify_transaction_source_package | Required prepared input, current mapping, task schema, target identity or ordinary Core execution gate is missing; requested populated additional-native-field behavior lacks its supported preparation or representation contract | Accept supported names, lookup meanings and metadata-compatible integers, including user overrides of preparation defaults. For the seven additional template fields use ora_reference_lookups.md to distinguish an identified label from an unresolved purpose or unimplemented input. Preserve qualified omitted-field blanks; reject only the affected unsupported populated request with its precise missing contract. A known label alone does not add a field to the helper or resolver allowlist. Report actual importer-derived state without universalizing historical blank outcomes; do not require exhaustive product-rule combination tests or silently change choices | No false readiness or silent scope expansion |
| Preparation default proposed | Error | resolve_transaction_source_input_codes | A default would overwrite a supplied value outside the documented blank Archive After Import case, lacks a documented create condition or provenance, or has not been serialized before Core captures the package | Apply the defaults in ora_defaulting_rules.md. Review the prepared values and provenance before normal Core validation/approval. A changed captured source requires cancel, preparation of a new draft and fresh validation/approval | No mutation of captured data or implicit execution approval |
| Source processing set size cited as setup-import rollback evidence | Error |  | BatchSize is used to claim FSM setup atomicity or safe replay | It controls subsequent cost-transaction processing; assume no setup rollback or automatic retry guarantee | No inferred retry |
| Bounded Native Qualification requested | Error | resolve_transaction_source_hierarchy | Its explicit non-production scope, evidence, user exceptions or fresh Core approval is missing | Follow the owning manifest's one-create procedure. Preserve historical experimental inputs and evidence; do not reinterpret them as defaults | No implicit waiver |
| Bounded Exact-Repeat Qualification requested | Error | resolve_transaction_source_hierarchy | Original verified create, fresh unchanged baseline, repeat-specific exceptions or fresh Core approval is missing | Follow the separate exact-repeat procedure; no changed values, new children, automatic replay or production qualification | No scope expansion |
| Bounded Minimum-Input Qualification requested | Error | resolve_transaction_source_hierarchy | Fresh non-production target/template/baseline evidence, exact minimum-input fixture, six accepted exceptions or fresh Core approval is missing | Follow only the manifest's separate minimum-input procedure; blank settings are experimental and may fail or default. Protect all previous setup and record actual persisted outcomes | No implicit approval, retry or production default claim |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_transaction_source_hierarchy | Scope classification and parent/readback reconciliation | Names, parent relationships and existing/predefined state | ora_reference_lookups.md |
| resolve_transaction_source_input_codes | A requested business choice needs a native code | Exact supported label/code mapping and acceptance evidence | ora_reference_lookups.md |
| verify_transaction_source_package | Package preparation and handoff | Exact task ownership, members, native schema and integrity | ora_reference_lookups.md |

## Processing Set Size Normalization

This policy comes from the explicit authoring request to round processing size
automatically and continue without a separate confirmation conversation. It is
not a claim that every Fusion UI fractional value was qualified. The existing
numeric input to scripts/prepare_create_inputs.py is the only value being
transformed; no lookup or product-range inference is involved.

For normal create preparation, preserve a supplied integer exactly (1200 stays
1200). Accept finite numeric float input and use decimal nearest-integer rounding
with half steps away from zero: 1.2 becomes 1, 1.5 becomes 2, 2.5 becomes 3 and
-1.5 becomes -2. A whole-valued float becomes its integer representation. Both
the original numeric value and resulting integer must fit the metadata signed-long
domain; never clamp. Reject Boolean, string, blank, null and non-finite inputs.
Absent input still uses the existing preparation default, not this rule.

The helper returns normalizations and field_provenance containing the original
value, prepared integer, rule, source and review message. This is normalization,
not defaulting. Show Requested -> Prepared in the existing business review before
Core capture; no separate rounding confirmation is required. Serialize only the
prepared integer. Compare post-import BatchSize with that prepared value and
retain the original input as evidence. Never rewrite a Core-captured ZIP; changed
input requires a new draft and normal validation/approval. Burden policy, other
fields and unsupported update operations are unchanged.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.ENFORCE_DESIGN | decision | 7 | design_enforcement | valid->PTXS.EXECUTION_GATE;blocked->PTXS.RETURN_ISSUES;unsupported->PTXS.RETURN_REFUSAL | PTXS.VERIFY_DEPENDENCIES | stop | Enforce supported scope, required inputs, native blank encoding and raw-import dependencies using scripts/validate_package_hierarchy.py on the exact ZIP; review processing-size normalization provenance from scripts/prepare_create_inputs.py before capture. Issues block Core handoff. Other product rules remain Fusion-owned |

## Test Scenarios

| Scenario | Given and when | Expected result |
|---|---|---|
| Requested raw-import conflict | Commitment or burdened import is Yes and supplied raw import is No | Retain the supplied choice as evidence; block preparation and native package validation with raw_import_required. No ZIP submission |
| Other conflicting business options | Other accounting, expenditure-class or cross-charge settings conflict | Preserve input and defer remaining eligibility to Fusion; do not extend the requested policy to unqualified rules |
| Unknown class mapping | A user supplies a class name whose native representation is not verified | Report a mapping gap, not an invalid business choice; no guessed code |
| Business setting omitted | User supplies names, date and class and omits a defaultable or optional setting | Apply documented absent-key create preparation defaults; resolve their meanings dynamically and disclose them before Core capture. Optional settings without a default retain the native template's blank representation |
| Explicit override | User supplies another processing size, class, accounting meaning or processing choice | Preserve and map that value; do not restore the default or require the historical Usages/No/10000 combination. Fusion validates business eligibility |
| Failed or partial import | Fusion rejects a row or the process outcome is uncertain | Report actual diagnostics, reconcile persisted hierarchy and stop before any repeat |
| Exact repeat | Original verified fixture is resubmitted with separate approval | Check terminal status and independent unchanged readback; no automatic replay inference |

## Public Oracle Guidance

- [Transaction Source Options, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/transaction-source-options.html)
- [Transaction Document Import and Accounting Options, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/transaction-document-import-and-accounting-options.html)

These pages describe business choices, not a complete native acceptance matrix.
The 27A document-options topic was unavailable when rechecked on 2026-11-01;
26D is the accessible public fallback, not proof of the preview 27A contract.
The bounded gates above come from the explicit 2026-11-01 authoring request and
fresh UI creation observations, not an assertion that Oracle documents FSM
rejection. Product confirmation of the UI/FSM differences remains separate.
