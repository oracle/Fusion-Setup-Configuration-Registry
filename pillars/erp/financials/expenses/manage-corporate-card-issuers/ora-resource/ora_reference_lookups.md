# Corporate card issuer reference checks

Use the declared GET and exact match rules in [verification route](../references/verification-route.md) through core.fusion-api.rest-api-client. Before a new issuer create, require no matching PartyNumber in authorized visibility. A duplicate-check waiver applies only to this check and must remain recorded. Do not claim global absence from an empty scoped result.

Evaluate the normalized, source-backed collections with scripts/check_issuer_readiness.py preflight as defined in [the evidence contract](../references/issuer-evidence-contract.md). Require fresh environment/design bindings, complete paginated visibility, global site ownership, enabled territory, tenant-required address components, exact length units, module overrides, address/geography validation and current identity/privilege evidence. A known existing party or site blocks this new-issuer mode. Do not treat a lookup limited to the proposed party as global site ownership evidence.

The reviewed source delegates geography validation to LocationEO. If the active shared reference workflow lacks a qualified resolver, preserve BLOCKED and its next action; do not invent an endpoint, receipt or source. Core Task Hook can separately govern a specifically approved nonproduction test waiver of unresolved reference evidence. It never turns the result into PASS, transfers an earlier waiver to new inputs, or authorizes production/import. No database or browser fallback is selected.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCI.REFERENCE | step | 2 | reference_lookup | success->CCI.DESIGN;failure->CCI.BLOCKED | CCI.INPUT | stop | New issuer: read the declared organization GET and evaluate exact matches; retain any explicit duplicate waiver |
