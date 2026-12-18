# Revenue contingency design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | Match SetCode and ContingencyName together. Resolve the set in the same target. Preserve other definitions sharing the same name. |
| 2 | Review expected business behavior | Compare recognition before and after the removal event. A separate transaction test establishes the accounting outcome. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCONT.DESIGN | decision | 50 | design_enforcement | reviewed->ARCONT.PLAN;blocked->ARCONT.ERROR | ARCONT.DEFAULTS | stop | Check scope and return the proposed design for review |

The importer resolves SetCode through SetIdSetCodeKey before applying the alternate key to AR_DEFERRAL_REASON.xml. The service definition joins a reference-only set entity. DeferralReasonEO enforces a unique contingency name within a set. It specifies maximum lengths of 80 for ContingencyName, 240 for Description and 4000 for Notes. Its reserved ORA_ prefix restriction applies to nonseed creation. The entity default for PolicyAttached is NONE. Confirm the import behavior for an omitted field before using that default.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_REVENUE_CONTINGENCY::ContingencyName, AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes, AR_REVENUE_CONTINGENCY::PolicyAttached, AR_REVENUE_CONTINGENCY::RevrecEventCode, AR_REVENUE_CONTINGENCY::SetCode -->
<!-- fscr-update-fields: AR_REVENUE_CONTINGENCY::Description, AR_REVENUE_CONTINGENCY::Notes -->
