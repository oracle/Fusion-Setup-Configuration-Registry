# Revenue scheduling rule design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | A schedule change must retain unrequested periods and preserve the set and rule name. Fixed allocations must total 100 percent, while daily schedules need transaction start and end dates. |
| 2 | Review expected business behavior | For daily schedules, distinguish using the daily rate for every period from using it for partial periods only. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARSCH.DESIGN | decision | 50 | design_enforcement | reviewed->ARSCH.PLAN;blocked->ARSCH.ERROR | ARSCH.DEFAULTS | stop | Check scope and return the proposed design for review |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::Percent -->
<!-- fscr-create-fields: AR_ACCOUNTING_RULE::Name, AR_ACCOUNTING_RULE::SetCode, AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.Name, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.SetCode, AR_ACCOUNTING_RULE_SCHEDULE::PeriodNumber, AR_ACCOUNTING_RULE_SCHEDULE::Percent, AR_ACCOUNTING_RULE_SCHEDULE::RuleDate, AR_ACCOUNTING_RULE_SCHEDULE::SetCode -->
