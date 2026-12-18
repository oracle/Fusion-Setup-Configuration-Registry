# Distribution design checks

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Existing header edit | Error |  | Target is ambiguous, untouched line linkage cannot be preserved, or the affected existing allocations do not sum to 100 | Obtain a complete baseline or resolve the targeted allocation discrepancy separately | No |
| Line or create design | Error |  | Target ledger, status, chart, or pre-existing enabled account is unresolved | Return the proposed design and evidence gap before producing an import ZIP | No |
| Scope or lifecycle change | Error |  | The request changes identities, audit fields, derived total or an unqualified lifecycle field | Clarify the intended supported operation and preserve other setup | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARDS.DESIGN | decision | 50 | design_enforcement | reviewed->ARDS.PLAN;blocked->ARDS.ERROR | ARDS.DEFAULTS | stop | Validate the proposed distribution design |
<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_DISTRIBUTION_SET::Description -->
