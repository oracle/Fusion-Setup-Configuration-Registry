# Manage Products Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPR.DESIGN | step | 50 | design_enforcement | allowed->MPR.GATE;issues->MPR.ISSUES | MPR.DEFAULTS | stop | Preparation policy and owning-workflow boundaries |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Product scope | Keep PJT requirement-owning products distinct from other product masters |
| 2 | Business validation ownership | Apply native-business-layer deferral without initial reference queries |
| 3 | Presence and source | Preserve intent and bind the actual task package |
| 4 | Handoff | Apply the error resource's execution identity and context gates before the owning process |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Product input | Error | | Required/type/length or source-shape rule fails | Correct the demonstrated field/member issue without truncation | Business/input correction |
| Reference validation | Review | | Initial target-reference or uniqueness check is imposed as a prerequisite | Record deferred_to_native_business_layer; native results establish validity | No initial reference validation |
| Native representation | Error | | Required native code representation is absent | Report MPR.MAPPING_REQUIRED under the reference resource boundary | No invented mapping |
| Native binding | Error | | Members, headers/order, parent prefix or exact task metadata differ from acquired contract | Use the actual native schema and unchanged task metadata | No fabricated package |
| Unrelated update | Review | | Established before-state or explicit affected scope is missing, or parent/translation values conflict | Hold the affected serialization only; apply Description Presence Policy for ProductDesc and Product Name Change Policy for names in ora_defaulting_rules.md | No silent reset |
| Description clear | Error | | Clear intent or selected description/language scope is ambiguous, before-state is incomplete, identity changes, or an unrequested value would be altered | Apply Description Presence Policy; review the exact empty-field candidate through core.data-loader and independently verify the native result | Scoped description-clear candidate only; no invented null marker or assumed success |
| Product-code change | Error | | An existing product-code change is requested, including one hidden as an ordinary edit | Report MPR.EXECUTION_UNSUPPORTED as an invalid unsupported operation for this task; do not substitute a new product row | No code change or assumed identity migration |
| Product-name change | Review | | Rename scope, established before-state or qualified native parent binding is missing, carriers conflict, or an unrequested value would change | Apply Product Name Change Policy in ora_defaulting_rules.md; disclose the specific missing intent, mapping or preservation fact and hold only the affected rename carrier | Scoped name change with qualified binding, unchanged ProductCode and independent saved-state verification |
| Import handoff | Error | | Core Data Loader, Task Hook, execution identity/context or exact-artifact approval is bypassed | Use documented owning workflows and the error resource's process-bound sign-in handoff | No alternate service or direct framework-function call |

A reused code may match an existing product. Do not predict universal duplicate
rejection, create-only behavior, no-op or global rollback. Retain actual native
outcomes and independently verify saved state. Delete is not established by this
task. Product-name changes follow Product Name Change Policy; do not present an
unqualified native binding as executable or infer success from preparation.
Product-code editing remains an invalid unsupported operation. A description-clear
candidate establishes neither a successful native update nor preservation;
verify both after the operation.
