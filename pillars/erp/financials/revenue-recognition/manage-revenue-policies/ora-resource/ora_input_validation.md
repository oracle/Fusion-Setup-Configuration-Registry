# Revenue policy input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Setup identity | Full business unit name | Return missing identity | Ask for the missing business key | Every request |  |
| Requested behavior | Specific settings and intended operation | Return missing intent | Ask for the change to review and its intended outcome | Every request |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Task-specific inputs | Obtain a BU and at least one explicit change among payment threshold, refund period and up to three credit classification levels. Keep days separate from amounts. | Design review |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.INPUT | decision | 10 | validate_input | valid->ARPOL.DEPENDENCIES;invalid->ARPOL.ERROR | none | stop | Review identity and requested changes |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_SYSTEM_OPTIONS::PaymentThreshold, AR_SYSTEM_OPTIONS::StandardRefund, AR_SYSTEM_OPTIONS::CreditClassification1, AR_SYSTEM_OPTIONS::CreditClassification2, AR_SYSTEM_OPTIONS::CreditClassification3 -->
