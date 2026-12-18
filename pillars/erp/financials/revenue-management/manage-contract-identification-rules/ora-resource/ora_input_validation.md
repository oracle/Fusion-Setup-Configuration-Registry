# Manage Contract Identification Rules — input validation

Match a rule by its exact Name and check Priority against the baseline before using either value in a package reference. Reject duplicate names, missing targets, short CSV rows and contradictory operations. Description maps to VARCHAR2(240). Keep technical identifiers out of business input. Require an explicit business value for an intended change.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.INPUT | decision | 10 | validate_input | valid->CIR.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: ORA_VRM_CONTRACT_RULE::Description -->
