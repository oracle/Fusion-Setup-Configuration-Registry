# Attribute Defaulting Rules Design Enforcement

Source: supplied ADM_fscr rest-contract, mutation-readiness and validation guidance. Entity-class preferences are user policy, not Oracle API limitations.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Resolve target/current rule and complete priority inventory |
| 2 | Domains | Verify the selected value branch; classify enterprise ownership before generic bindings |
| 3 | Conditions | Resolve operands, pass typed preflight and exact whole-expression validation |
| 4 | Final state | Apply defaults; verify every row and artifact meaning |
| 5 | Handoff | Recheck concurrency; use core.data-loader preview/approval, never direct writes |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create target | Blocker | resolve_target | No unique eligible target | Resolve one full tuple; HTTP success does not prove insertion | Resolve scope, never select first |
| RuleType by entity class | Blocker | resolve_target | ORA_CONSTANT in Purchase transactions (ORA_PT) or Accounting Hub transactions (ORA_FAH), or unresolved class | Those classes use Copy/Mapping Set. Revenue Accounting (ORA_REV) prefers Constant; permitted explicit alternatives remain valid. Check at branch selection and final mutation state | No silent conversion; existing Constant reads allowed |
| Priority | Blocker | resolve_priority | Invalid/occupied priority or incomplete inventory | Include inactive/batch competitors; use default policy only if omitted | Recomputed generated value needs fresh preview |
| Ensure-present | Blocker | resolve_rule | Existing same context/priority differs | Already Present requires ensure-present intent and full semantic equality; the requested mapping-rule reuse flow supplies that intent | No silent overwrite/renumber |
| Copy | Blocker | resolve_source | Missing/incompatible physical pair | Use one eligible table/column assignment | No logical-to-physical guess |
| Mapping Set | Blocker | resolve_mapping_set | Missing persisted compatible set for a dependent rule, or unverified proposed inputs/output for a prerequisite artifact | Evaluate the current artifact phase under dependency readiness; no inherited Account Rules assignment/COA modes | No code-only acceptance or premature rule handoff |
| Mapping task ownership | Blocker | | Mapping-set mutation outside ORA_ATTRIBUTE_DEFAULTING_RULES or missing generated object/task binding | attributeDerivationMappingSets supports this same task only; accountingSetupMappingSets belongs to Manage Mapping Sets | No separate task, sibling route or hand-edited task context |
| Mapping rule reuse | Blocker | resolve_rule | Existing rule has different condition/status/target semantics or multiple candidates remain | Reuse only one semantically compatible rule after input, flavor and value checks; disclose priority/overlap effects | No silent activation, condition clear or renumber |
| Missing mapping values | Blocker | resolve_mapping_values | Conflicting output, disabled/expired or overlapping row, incomplete coverage or unproven loader append | Prepare only genuinely missing input combinations; disclose other rules using the set before extending it | Preserve all existing mappings and flavors |
| Different mapping sources | Blocker | resolve_mapping_inputs | Attempt to replace existing input definitions to fit the new request | Prepare a new set and rule with next priority under the existing default policy | No existing-set source replacement |
| Mapping source type | Blocker | resolve_mapping_inputs | Candidate existing input has SourceTypeCode other than S | Task policy requires S; exclude that input from automatic reuse and follow the normal new-set or conflict route | No silent source-type conversion |
| Unconditional compatibility | Blocker | | Unproven marker encoding or a requested predicate would be lost | Recognize exact No conditions found. only under the scoped evidence/default policy; preserve normal expression validation | Never turn an unsupported condition into an unconditional rule |
| Constant | Blocker | resolve_constant | Unknown binding,conflicting value pair or unsupported conversion | For a proven lookup-code contract use TargetValueId and omit TargetValue. Meaning conversion must be intended/proven; validate both fields if supplied. Preserve value-set/segment limits | No speculative TargetValue addition or replacement code |
| Enterprise operand | Blocker | resolve_enterprise_values | Missing mapping,identity or receiving representation | Use proven central/declared-alias route; validate other generic operands separately | No label-only routing or fallback |
| Final configured values | Blocker | resolve_constant | Invalid retained/changed bound value or missing domain proof | Validate effective final state, including retained update values. Copy/source comparisons prove compatibility only | No silent clearing,replacement or grandfathering |
| Changed expression Condition | Blocker | validate_condition | Failed typed preflight or no exact Success | Preserve every predicate,connector,group and literal; exclude only a proven unconditional compatibility marker from expression validation | No partial/unconditional fallback |
| Update fields | Blocker | verify_attribute_derivation_contract | Requested context,target,category or SourceAttributeCode change without implementation proof | Inspected handler ignores those moves despite metadata acceptance | Requires a supported separate operation |
| RuleType conversion | Blocker | verify_attribute_derivation_contract | No atomic transition contract | Type changes clear old values; dependent setters inspect current type. JSON key order is insufficient | No half-configured write sequence |
| Clear/delete | Blocker | resolve_rule | Missing before-image or unproven clear encoding | Explicit blank/null Condition clears all internal conditions; delete removes rule and conditions. Preview impact | No accidental clear/direct DML |
| Ownership/concurrency | Blocker | resolve_rule | Unexposed locking/ownership/seeded/delete eligibility or changed before-image | StatusCode is not ownership. Use conditional headers only if supported; disclose remaining concurrency window | No cleanup,retry or stale approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_attribute_derivation_contract | Contract checks | Operations/fields | ora_reference_lookups.md |
| resolve_target | Target identity/class policy | Exact tuple | ora_reference_lookups.md |
| resolve_rule | Existing state | ID/before-image | ora_reference_lookups.md |
| resolve_priority | Priority checks | Complete inventory | ora_reference_lookups.md |
| resolve_source | Copy/conditions | Assignment/type | ora_reference_lookups.md |
| resolve_mapping_set | Mapping Set | Compatibility | ora_reference_lookups.md |
| resolve_mapping_inputs | Mapping-set selection | Full source signature and positions | ora_reference_lookups.md |
| resolve_mapping_values | Mapping reuse or extension | Equal, missing or conflicting input tuples | ora_reference_lookups.md |
| resolve_constant | Bound values | Domain/member | ora_reference_lookups.md |
| resolve_enterprise_values | Enterprise values | Identity/context | ora_reference_lookups.md |
| validate_condition | Changed Condition | Exact Success | ora_reference_lookups.md |

## Artifact and Verification Gates

| Situation | What Happens |
|---|---|
| Handoff | Require exact target/version/privileges,registration,editable/attribute/key workbooks,field/omission mapping and all rows ready. Core Data Loader owns immutable archive preparation, retained preflight and approval. Inspect the exact retained ZIP before Task Hook and bind its digest to preview/approval. Core owns protected archive/preflight/preview/approval storage; never handcraft or alter an envelope. Reduced scope needs explicit request and fresh preview. |
| Artifact meaning | Compare final scalar/AST,fields,rows and defaults with intent. No omitted predicates,transport escapes or plural Conditions substitution. |
| Overlap | Disclose overlapping/unconditional rules and priority impacts. Do not invent evaluation precedence,reorder or inactivate rules. |
| Initiation/status | Acceptance is pending. Poll only on explicit request, at the requested interval within core timeout rules; stop at terminal status/timeout. |
| Readback | After terminal success, use the separately routed safe read to verify ID,context,target,priority,type,status,applicable source/mapping/constant and singular Condition. Preserve grouping/connectors; allow only proven whitespace equivalence or the scoped unconditional marker-to-empty normalization. Missing fields mean partial verification; transaction behavior needs its own test. |
| Mapping workflow result | Existing compatible rule/set and equal mappings: no load. Matching sources with missing values: mapping additions only. Different sources or no suitable rule: new set then new rule. Recheck identities and priorities after prerequisite completion; each changed source follows the owning loader preview/approval workflow. |
| Delete readback | Distinguish item404 from auth/routing errors and corroborate complete scoped absence. Failed/partial reads prove no deletion. Without returned create ID require one exact context/priority match. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ADR.ENFORCE_DESIGN | decision | 90 | design_enforcement | read_ready->ADR.DONE_READ;mutation_ready->ADR.EXECUTION_GATE;blocked->ADR.HANDLE_ERROR | ADR.APPLY_DEFAULTS | stop | Enforce applicable policy and final-state gates; readiness is not approval |
