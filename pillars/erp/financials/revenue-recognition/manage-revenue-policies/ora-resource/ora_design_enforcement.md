# Revenue policy design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | Only the approved policy settings may differ. Changing a refund threshold must preserve monetary minimum refund settings and other shared system options. |
| 2 | Review expected business behavior | For an extended payment term, compare the latest installment with the threshold. Equality does not exceed the policy. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPOL.DESIGN | decision | 50 | design_enforcement | reviewed->ARPOL.PLAN;blocked->ARPOL.ERROR | ARPOL.DEFAULTS | stop | Check scope and return the proposed design for review |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_SYSTEM_OPTIONS::PaymentThreshold, AR_SYSTEM_OPTIONS::StandardRefund, AR_SYSTEM_OPTIONS::CreditClassification1, AR_SYSTEM_OPTIONS::CreditClassification2, AR_SYSTEM_OPTIONS::CreditClassification3 -->
