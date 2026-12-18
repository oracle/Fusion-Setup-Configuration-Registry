# Resolve business references

For ITEM details, resolve OrganizationCode and ItemNumber together. For MEMO_LINE, resolve SetCode and the detail Name. A revenue rule uses RuleName with RuleSetCode. Ask for missing context and stop on zero or multiple matches. Do not substitute an environment-local numeric ID. Verify classification against ORA_VRM_OBLIG_CLASSIF_CODE and satisfaction method against ORA_VRM_SATISFACTION_METHOD. Verify the requested currency and enabled-status value in the target.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IPOB.LOOKUP | decision | 20 | reference_lookup | resolved->IPOB.READY;missing->RETURN_ISSUES | IPOB.INPUT | stop | After input validation |
