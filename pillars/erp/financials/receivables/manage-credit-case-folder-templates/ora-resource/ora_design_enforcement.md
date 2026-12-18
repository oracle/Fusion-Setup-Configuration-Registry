# Credit case folder template design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Check scope | Update one existing credit case folder template description using exactly one current header named by CfTemplateName. Include zero detail or shared data point rows in the candidate. Reconcile all header, template detail, data point and translation rows by their business identities. |
| 2 | Review expected business behavior | Credit classification and review type govern template selection. The default template applies when no matching pair is available. Selecting a scoring model does not automatically include its data points. Preserve inclusion rules, default and enabled flags, effective dates, model association and translations. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every proposed change | Error |  | Proposed design changes unrelated records or settings | Narrow the proposed change to the requested scope | Only with explicit revised intent |
| Preparing an import | Error |  | Task-specific import contract and execution evidence are unverified | Record the missing qualification and return the design for review | No automatic import |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARCFT.DESIGN | decision | 50 | design_enforcement | reviewed->ARCFT.PLAN;blocked->ARCFT.ERROR | ARCFT.DEFAULTS | stop | Check scope and return the proposed design for review |

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: ORA_AR_CM_CASE_FOLDER_TEMPLATE::Description -->
