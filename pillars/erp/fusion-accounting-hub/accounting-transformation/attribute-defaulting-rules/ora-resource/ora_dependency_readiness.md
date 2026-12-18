# Attribute Defaulting Rules Dependency Readiness

Source: supplied ADM_fscr mutation-readiness.md. Task/catalog identity is in SKILL.md; registration alone does not prove operations or field mapping.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing target rules | Resolve complete inventory before considering a mapping set |
| 2 | Referenced mapping sets | Compare inputs, applicable flavor and mapping values through the named mapping resolvers |
| 3 | Mapping-set change, if needed | Return prerequisite preparation to core.data-loader within this same task; require registration, task binding, keys and append/create encoding. No direct write or Manage Mapping Sets route |
| 4 | Dependent rule | Resume after terminal loader success and mapping readback; refresh priorities and prepare a new rule only when needed |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ADR.DEP.CONTRACT | Deployed contract | Yes | Selected operation | Verify | Live describe | verify_attribute_derivation_contract | Source snapshot may differ | Verify fields/finders/operations/privileges | Contract receipt |
| ADR.DEP.TARGET | Target tuple | Yes | Create/natural-key identity | Lookup | Target assignments | resolve_target | Create can select first match or insert nothing | Require one eligible tuple | Context,code,ID,datatype |
| ADR.DEP.CURRENT | Existing rule | Yes | Update/delete or Mapping Set create | Lookup | Current rule inventory | resolve_rule | Identity, reuse and omission safety | Resolve before-image or complete exact-target inventory | Rule ID/state and referenced sets |
| ADR.DEP.PRIORITY | Priority inventory | Yes | Create/priority update | Lookup | Exact target inventory and batch | resolve_priority | Inactive and pending batch rows occupy priority | Reconcile all occupied priorities before allocation | Scoped inventory and reservations |
| ADR.DEP.SOURCE | Source assignment | Conditional | Mapping input,Copy or condition operand | Lookup | Context-scoped ADM source assignments | resolve_source | Application/event-class context and field representation must agree | Verify source eligibility; preserve unchanged input identity for value-only additions | Scoped source/code/type/domain receipt |
| ADR.DEP.MAPPING | Mapping compatibility | Conditional | Mapping Set | Verify | Saved ADM hierarchy | resolve_mapping_set | Rule submission requires saved compatible mappings | Verify persisted input order, flavor, and requested values | Verified ADM mapping and children |
| ADR.DEP.MAPPING_INPUTS | Mapping sources | Conditional | Existing mapping candidate | Verify | Complete input children | resolve_mapping_inputs | Same labels may identify different sources | Require source signature and position proof | Compatible inputs or mismatch |
| ADR.DEP.MAPPING_FLAVOR | Output domain | Conditional | Matching mapping inputs | Verify | Flavor children and target domain | resolve_mapping_flavor | First flavor may be incompatible | Select one compatible flavor | Flavor and default evidence |
| ADR.DEP.MAPPING_VALUES | Requested combinations | Conditional | Selected mapping flavor | Verify | Complete mapping-value children | resolve_mapping_values | Set existence does not prove requested mappings | Reuse equal rows; propose missing rows; stop on conflicts | Value comparison and coverage |
| ADR.DEP.VALUESET_ID | Value-set identifier | Conditional | ValueSetCode feeds numeric finder | Lookup | Exact set and ID-bearing relationship | resolve_value_set | Parent key may be a code | Resolve automatically before requesting an ID | Set ID/provenance/type/columns |
| ADR.DEP.CONSTANT | Generic domain | Conditional | Noncentral configured value | Verify | Binding/members | resolve_constant | Unknown binding is not free text | Verify membership/eligibility/representation | Canonical member receipt |
| ADR.DEP.ENTERPRISE | Enterprise domain | Conditional | Proven BU/LE/Ledger or declared alias | Verify | Source registration and central BO | resolve_enterprise_values | No generic binding required | Verify mapping scope and central identity/context | Mapping/identity receipt |
| ADR.DEP.CONDITION | Full expression | Conditional | Changed expression, excluding proven unconditional marker | Verify | Target validator | validate_condition | Local syntax is insufficient | Require exact whole-expression Success | Validation receipt |
| ADR.DEP.LOADER | Loader integration | Yes | Rule or mapping-set artifact | Verify | Task Hook plan, current registration and editable/attribute/key workbooks | verify_attribute_derivation_contract | Registration alone does not prove serialization | Match the plan's object, section and operation to the workbook. Use attributeDerivationRules for the rule and attributeDerivationMappingSets for ADM set or value changes. Verify required parent keys and omission/clear encoding against the selected core.data-loader template. | Workbook/mapping receipt or concrete gap |

Mapping-set changes require attributeDerivationMappingSets in the generated businessObjects metadata and refreshed project task context for ORA_ATTRIBUTE_DEFAULTING_RULES. If metadata declares only attributeDerivationRules, block mapping-set load handoff with catalog_or_metadata_mismatch until maintainers update it through the owning workflow. Never repair the task context manually. Existing-set reuse and declared reads remain independent of this mutation gate.

For additions to an existing set, require the loader's generated metadata to prove the parent/flavor identity and child append operation. REST child creation support alone is insufficient. Return the concrete unresolved mapping if the loader cannot establish append behavior; preserve all existing inputs, flavors and values.

Use resolve_source for both mapping and condition source eligibility. An unchanged existing mapping input does not require a new application-LOV lookup. For new inputs, apply the user-directed field correspondence and the SourceTypeCode default; require valid resolved values and loader field/key support. Do not require a separate application-LOV lookup solely because the source response lacks a field named SourceApplicationId. Explicit changes to existing input identity require their own supported operation and approval.

Evaluate dependencies for the current artifact phase. A proven missing set/value is a prerequisite preparation result, not an invalid reference. For a mapping-set artifact, validate its proposed sources/output and loader contract; for a dependent rule artifact, require persisted compatible mappings and successful readback. Never hand off a rule while its prerequisite is pending.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable evidence complete/current | Declared workflow steps only |
| Lookup or Verify | Supported read contract exists | Declared reads only |
| Blocked | Required input/contract/evidence/approval unavailable | Stop dependent work; retain verified results |

Pending receipts do not make an authored procedure incomplete. Evaluate them at the declared step; never assume success. Skip inapplicable branches and mutation-only prerequisites for reads. No FSM export or Account Rules dependency graph is required. Every batch row must pass; reduced scope needs an explicit request and fresh preview. Acceptance remains pending until requested status and semantic verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ADR.CHECK_DEPENDENCIES | decision | 70 | resolve_dependency | ready->ADR.APPLY_DEFAULTS;blocked->ADR.HANDLE_ERROR | ADR.VALIDATE_CONDITION | stop | Check applicable dependencies; retain design on blocked execution |
