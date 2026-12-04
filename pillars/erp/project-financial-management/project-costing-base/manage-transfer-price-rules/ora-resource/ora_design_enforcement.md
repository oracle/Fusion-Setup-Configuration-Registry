# Transfer Price Rule Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and identity | New unique names only; identical existing state is a no-op and conflicting state is held |
| 2 | Calculation consistency | Enforce basis/method combinations, percentage precision and mutually exclusive schedule fields |
| 3 | Native artifact | Materialize every native field and validate complete target-bound template/metadata before preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any existing-record change | Block | inspect_transfer_price_rule_baseline | Existing requested values differ, or update/rename/end-date/reactivate/delete/replay is requested | Preserve the rule and create a separate reviewed change proposal | No automatic change |
| External Recognized Revenue | Block | resolve_transfer_price_rule_codes | Method is not Basis Only A | Require a valid combination; do not silently convert the supplied method | User correction only |
| Basis Only A | Block | | Either schedule name is supplied/nonempty | Neither schedule is needed | User correction only |
| Apply Burden Schedule B | Block | resolve_transfer_price_burden_schedule | Burden name absent/ineligible, or rate name present | Supply one eligible standard burden reference and no rate reference | User correction only |
| Apply Rate Schedule R | Block | resolve_transfer_price_rate_schedule | Rate name absent/incompatible, or burden name present | Supply one uniquely compatible rate reference and no burden reference | User correction only |
| Resolved new input | Block | | Invalid percentage, missing start date, end before start, blank required values, precision loss, unsupported extra fields or DFF input | Correct input before native packaging | Disclosed defaults only |
| Native package | Block | inspect_transfer_price_rule_baseline | Task/target/schema mismatch, duplicate names, missing original metadata/header, ID columns, unexpected members or raw omission/null/delete variants | Rebuild only from current target template and normalized new rows | Before preview only |
| Referenced existing rule | Advisory | | Proposed pricing change could affect future transaction pricing | Prefer a new replacement name with explicit later schedule reassignment/effective date; this skill does not perform that reassignment | Separate approved scope only |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| inspect_transfer_price_rule_baseline | Every proposal | Absence/no-op/conflict and preservation baseline | ora_reference_lookups.md |
| resolve_transfer_price_rule_codes | Every new rule | Current supported Type/Basis/method | ora_reference_lookups.md |
| resolve_transfer_price_burden_schedule | Method B | One current eligible standard schedule | ora_reference_lookups.md |
| resolve_transfer_price_rate_schedule | Method R | One compatible typed rate schedule | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.DESIGN | step | 50 | design_enforcement | valid->PJFTPR.GATE;issues->PJFTPR.ERROR | PJFTPR.DEPENDENCIES | stop | Resolved new-row design and native package |
