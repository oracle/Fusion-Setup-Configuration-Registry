# Burden Cost Code Dependency Readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| code_state | Current code state | Yes | Create, compare or update | Lookup | Complete fresh populated task CSV export bound to selected target | find_burden_cost_code_by_exact_code | Enforce explicit operation and preserve every omitted update field | Refresh through declared task export when needed | Complete six-field exact state or verified absence; operation-specific disposition |
| expenditure_type | BTC expenditure type | Conditional | Effective nonempty type after baseline overlay | Verify | Complete exact-name reference read | verify_burden_expenditure_type | Native service resolves name; entity requires BTC | Retain supplied name; no optional-input questions | Unique identity and BTC evidence |
| create_start | Supplied start or confirmed-business-timezone default | Conditional | New create start omitted | Verify | Confirmed workflow business IANA timezone and one aware batch capture | resolve_burden_code_start | Resolve a business date without task UI; no target-clock parity claim | Request missing context or an explicit date | Frozen date and timezone/capture provenance |
| grants_state | Grants offering enablement | Conditional | Effective reporting Y after baseline overlay | Verify | Current target-bound Features REST result from the declared reference step | verify_grants_offering_enabled | Require the approved Grants offering prerequisite before preparing Y | Complete the declared REST read; distinguish not_enabled from unknown evidence and retain the requested batch | Resolver outcome and sanitized read provenance |

Evaluate dependencies in the listed order. Satisfied means applicable current
evidence exists; blocked means required evidence is missing, ambiguous or failed;
not applicable means the condition is false. An effective blank type or N flag needs no
corresponding lookup; update omission preserves baseline values before deciding. No prerequisite configuration is created by this task.
Operation capability is owned by ora_design_enforcement.md. Dependency evidence
cannot grant an otherwise held mutation. Evaluate type/Grants conditions against
the business desired row including explicit clear intent, not the old value of
a field requested for removal. A desired blank type has no type lookup dependency.

Project binding and active Run Book readiness belong to the routed FSCR workflow,
not to a fabricated dependency resolver. A complete rule graph alone does not
grant loader access or prove current target readiness.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BCC.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->BCC.DEFAULTS;blocked->BCC.ISSUES | BCC.REFERENCES | stop | References evaluated; apply only conditional dependencies |
