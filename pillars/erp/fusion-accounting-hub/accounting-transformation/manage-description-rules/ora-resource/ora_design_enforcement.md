# Manage Description Rules Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and contract | Check exact target, REST operation and registered Data Loader mapping |
| 2 | Compatibility | Check ownership, assignments, order, references and changed condition semantics |
| 3 | Preview handoff | Return a complete diff and blockers to the active workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any live action | Blocking | resolve_task_contract | Operation, privileges, loader registration or parent-child mapping is unverified | Complete target metadata | No |
| Complete rule Data Loader create | Blocking | resolve_task_contract | Rule-to-priority or priority-to-detail linkage is unproven. | Prove both registered links, including how server-owned root keys are handled, before preview. | No automatic fix |
| Create | Blocking | find_description_rule | Final code exceeds 30, final Name exceeds 80, exact application/DEFAULT/C/code or name already exists, or returned new rule type differs from C | Preserve explicit values; never silently switch POST to PATCH | No automatic fix |
| Generated create identity | Blocking | resolve_description_rule_create_naming | Missing meaningful intent or unproved absence of a generated candidate | Resolve generated collisions before preview and disclose final Name/code | Only generated values before preview |
| Priority/detail mutation | Blocking | find_description_priority | Wrong parent, missing child, duplicate positive sequence or unreviewed reorder | Reconcile complete sibling scope | No automatic fix |
| Source or formula detail | Blocking | resolve_source_formula | Missing or conflicting exact finder tuple or incompatible header/line use. | Validate role eligibility with available evidence and disclose any backend-only check. Use S with SourceTypeCode F for a formula. | No automatic fix |
| Formula definition diagnosis | Blocking when requested | resolve_formula_definition | Definition disagrees with a finder tuple or status is known inactive | Reconcile exact definition; do not replace finder eligibility with a formula row | No automatic fix |
| Condition replacement | Blocking | resolve_condition_sources_operators | Any operand, literal, connector, grouping or known datatype check fails, or the proposed scalar differs from the captured expression | Reconcile the full typed expression and preserve target parser rejection; validate changed meaning on readback | No automatic fix |
| Condition clear | Blocking | find_description_priority | Caller did not explicitly request removal of every condition | Require deliberate null/blank clear for exact priority | No automatic fix |
| Seeded rule mutation | Blocking | find_description_rule | DescriptionRuleTypeCode S or rule not editable | Preserve seeded object | No automatic fix |
| Disable or delete | Blocking | resolve_assignment_impact | Known ownership or assignment restriction is violated, or affected scope is unclear | Review exact operation and affected scope; disclose unexposed JERS checks as backend-enforced | No automatic fix |
| Semantic verification | Blocking | find_description_detail | Parent or affected child scope is incomplete or differs from approved request | Re-read and compare exact mutable values and condition meaning | No automatic fix |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_task_contract | Before live preparation | Operations, fields, child keys and registration | ora_reference_lookups.md |
| find_description_rule | Create or existing-rule action | Exact parent, ownership and status | ora_reference_lookups.md |
| resolve_description_rule_create_naming | Root create with omitted Name or code | Final unique pair and provenance | ora_reference_lookups.md |
| find_description_priority | Priority/detail mutation or condition clear | Exact parent-scoped priority and siblings | ora_reference_lookups.md |
| find_description_detail | Detail mutation or semantic verification | Exact priority-scoped detail and siblings | ora_reference_lookups.md |
| resolve_source_formula | New/changed source detail | Full source identity and eligibility | ora_reference_lookups.md |
| resolve_formula_definition | Formula detail | Formula identity, level and assignment compatibility | ora_reference_lookups.md |
| resolve_condition_sources_operators | New/changed nonempty Conditions | Operand and grammar evidence | ora_reference_lookups.md |
| resolve_assignment_impact | Disable/delete or assigned-rule change | Usage and lock evidence | ora_reference_lookups.md |

A complete new-rule request uses one Data Loader source containing the rule, priorities, and details. A parent-first stage requires an explicit request for that scope; never treat a failed intra-file child mapping as permission to split the create. A usable complete-rule request needs at least one priority and one detail in each requested priority; this is skill policy, not an EO minimum. No automatic unconditional fallback, copy, reorder, compile or activation REST action is established.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DR.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->DR.HANDOFF_GATE;blocked->DR.HANDLE_ERROR | DR.APPLY_DEFAULTS | stop | Before preview and after exact lookups |
