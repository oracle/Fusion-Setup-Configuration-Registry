# Revenue scheduling rule input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Setup identity | Rule name and reference data set | Return missing identity | Ask for the missing business key | Every request |  |
| Requested behavior | Specific settings and intended operation | Return missing intent | Ask for the change to review and its intended outcome | Every request |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Task-specific inputs | For a fixed schedule, require the defined number of periods and a complete ordered allocation totaling 100 percent. For a variable schedule, the period count belongs on the transaction. | Design review |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARSCH.INPUT | decision | 10 | validate_input | valid->ARSCH.DEPENDENCIES;invalid->ARSCH.ERROR | none | stop | Review identity and requested changes |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::Percent -->
<!-- fscr-create-fields: AR_ACCOUNTING_RULE::Name, AR_ACCOUNTING_RULE::SetCode, AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.Name, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.SetCode, AR_ACCOUNTING_RULE_SCHEDULE::PeriodNumber, AR_ACCOUNTING_RULE_SCHEDULE::Percent, AR_ACCOUNTING_RULE_SCHEDULE::RuleDate, AR_ACCOUNTING_RULE_SCHEDULE::SetCode -->
