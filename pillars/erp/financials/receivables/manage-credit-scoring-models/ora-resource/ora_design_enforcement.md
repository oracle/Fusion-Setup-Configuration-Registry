# Credit scoring model design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | Update one existing credit scoring model description using exactly one current header named by Name. Include zero detail, range or shared data point rows in the candidate. Reconcile all headers, weights, character and numeric ranges, data points and translations. Preserve blank inactive range endpoints. |
| 2 | Review expected business behavior | The scoring model uses its currency, null-value policy, weighted scorable data points and ranges to calculate credit scores. Preserve scoring rules, currency, flags, all range endpoints, scores and translations. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCSM.DESIGN | decision | 50 | design_enforcement | reviewed->ARCSM.PLAN;blocked->ARCSM.ERROR | ARCSM.DEFAULTS | stop | Check scope and return the proposed design for review |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: ORA_AR_CM_SCORING_MODEL::Description -->
