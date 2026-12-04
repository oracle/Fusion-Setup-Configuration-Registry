# Corporate Card Expense Types Mapping Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Candidate | Blocking | resolve_mapping_template | Action conflicts with current mapping existence or exact identity | Correct explicit input | No automatic action conversion |
| Candidate | Blocking | resolve_mapping_expense_types | Missing/ambiguous/cross-template type or invalid itemization association | Correct selected names | No automatic dependencies |
| Candidate | Blocking | resolve_enabled_card_expense_type | Missing, disabled or ambiguous card code | Correct code using owning task | No inferred issuer substitution |
| Package | Blocking | | Candidate changes keys/audits, unrequested mappings or dependency entities; schema/task identity mismatch | Require exactly the existing template ancestors for requested mapping scopes, unchanged business values and blank audits; reject missing/extra/changed ancestors. Require adapter structural validation, deterministic build, exact field counts and preservation | Regenerate before approval only |
| Release | Blocking | | Fresh template/current package schema or source contract differs | Verify exact headers, metadata and semantics. Record target release separately from branch release; live qualification requires reconciliation | No release relabeling |
| Template enablement | Review | resolve_mapping_template | EnableCcMappingFlag is not Y | Explain this task preserves template settings; route a requested enablement separately | Never hide parent updates |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | References | Validate captured template, mapping identity, expense types, itemization and enabled code before normalization |
| 2 | Package | Validate task metadata, exact schema, allowed fields and preservation using the task adapter |
| 3 | Core handoff | Return results to core.data-loader for its immutable preview and approval; this skill does not submit |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_mapping_template | Every candidate and Task Hook | Exact template context and existing mapping business values | ora_reference_lookups.md |
| resolve_mapping_expense_types | Every candidate and Task Hook | Contextual mapped/default types and allowed itemization relationship | ora_reference_lookups.md |
| resolve_enabled_card_expense_type | Every candidate and Task Hook | Exactly one enabled fixed-type card code | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCETM.DESIGN | step | 50 | design_enforcement | success->CCETM.RETURN | CCETM.DEFAULTS | stop | Validate exact artifact, contextual references, source applicability and preservation before core preview |
