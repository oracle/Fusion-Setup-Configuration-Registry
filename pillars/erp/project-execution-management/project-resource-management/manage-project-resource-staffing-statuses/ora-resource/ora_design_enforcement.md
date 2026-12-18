# Staffing Status Design Enforcement

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PSS.DESIGN | step | 50 | design_enforcement | allowed->PSS.GATE;invalid->PSS.ISSUES | PSS.DEFAULTS | stop | Candidate definition and translation scope reviewed |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Definition scope | Keep setup terminology distinct from a staffing transaction |
| 2 | Custom shape and authority | Preserve RESOURCE family, custom defaults and allowed human setters |
| 3 | Preservation and language | Compare any supplied native context and selected translations; preserve unrelated source values |
| 4 | Core route | Delegate native FSM import and approval to the existing owning workflows |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Proven delivered RESOURCE row | Error | | Actual current row is seeded and request attempts an ordinary field edit | Preserve delivered definition and use new custom terminology | No automatic rewrite |
| New custom setter | Error | | UsedBy is SYSTEM or an unsupported populated value | Select PM, RM or PMRM from the intended business authority | Business input correction |
| Classification/initial/workflow change | Error | | Request treats preserved or insert-only native control fields as an ordinary update | Retain existing controls; assess a separately supported operation rather than inventing a transition | No automatic rewrite |
| Translation | Error | | Parent link conflicts with selected ObjectType/StatusName or row language identity is genuinely ambiguous | Correct the evidenced parent/language conflict | Business input correction |
| Import | Error | | Candidate bypasses core.data-loader, adds a generated code column or substitutes a transaction endpoint | Use native task FSM artifact and existing Data Loader/Task Hook workflow | No alternate execution route |
