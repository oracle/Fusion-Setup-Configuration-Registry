# Manage Lockbox — Reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_lockbox_in_export | Review of an existing lockbox | BankOriginationNumber, LockboxNumber, SetCode and current exact-task export | Require equality on all three text fields in the same environment and release. | Baseline row for review | Report no current match or enumerate distinguishing scope choices. Never promote an ambiguous match. |

The migrator resolves SetCode to SetId and derives the XML primary key for an existing LockBoxAltKey before XML import. Use the exact three-field business identity from the baseline for update and reconciliation. Never use a numeric internal identifier supplied by the implementor.

## Reference Evidence

| Reference | What can be verified | Additional evidence |
|---|---|---|
| Receipt method | Oracle publishes GET /fscmRestApi/resources/11.13.18.05/receiptMethods. | A name match alone cannot establish source eligibility or bank assignment. Use authorized target evidence. |
| Business unit | Oracle publishes GET /fscmRestApi/resources/11.13.18.05/receivablesBusinessUnitsLOV. | A visible BU does not establish membership in the lockbox set. Verify set assignment. |
| AutoMatch rule, application exception rule, rate type and flexfields | Ask for the target configuration or a routed lookup for the requested dependency. | Record the relevant effective scope and, for flexfields, the deployed context, segment mapping and value set. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.LOOKUP | decision | 20 | evaluate_result | pass->LB.DEPENDENCIES;needs_input->LB.CLARIFY | LB.INPUT | stop | Current package and requested record identity available |
