# Manage Bonus Rules: Design Enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create conflicts with an existing rule | Error | resolve_bonus_rule_identity | The existing definition differs | Show the differences and ask for a different name for creation | No automatic overwrite |
| Asset or category assignment | Error | | The request would change assignments or remove an assigned rule | Route assignment work separately; zero-rate relief requires an explicit business decision | No automatic reassignment |
| Scope expansion | Error | | The candidate changes unrelated records or uses fields outside the supported task | Keep only the approved change and required parent context | No extra setup changes |

Field validity belongs to Input Validation, defaults to Defaulting Rules, and
existence and package format to Reference Lookups. Operation scope belongs to
Input Validation.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_bonus_rule_identity | Existing-state decisions | Completed comparison result | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.ENFORCE_DESIGN | decision | 50 | design_enforcement | checked->BONUS.CHECK_FINAL_READINESS;blocked->BONUS.HANDLE_ISSUES | BONUS.SELECT_PACKAGE_SOURCE | stop | Enforce applicable identity, lifecycle and package rules before parent preview. |
