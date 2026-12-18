# Key flexfields and enterprise setup

Resolve the subledger entry ledger and its GL chart of accounts before interpreting line account-segment values. Keep application, ledger, source, category and accounting period scope. Do not infer segment labels from segment position or use a source-environment account-combination ID after migration.

## Existing setup skills

Use these repository routes where their task contract covers the required setup:

- `pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-structures/`
- `pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-structure-instances/`
- `pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-value-sets/`
- `pillars/erp/financials/financial-reporting-structures/manage-chart-of-accounts-value-set-values/`
- `pillars/erp/financials/financial-reporting-structures/manage-account-combinations/`
- `pillars/erp/financials/general-ledger/manage-primary-ledgers/`
- `pillars/erp/financials/general-ledger/manage-secondary-ledgers/`

## Retrieval contract

1. Resolve the setup task from the effective FSCR offering/functional-area/task catalog. Use its supported retrieval/export contract and `core.data-loader` where that task provides it.
2. Retrieve the target setup values with their organization, ledger, structure instance, effective dates, enabled state and display-name/stored-value pair.
3. For KFFs, retrieve segment order, qualifiers, labels, value-set codes, allowed values and combination validation. Map the business meaning through the deployed structure, not through an assumed segment position.
4. Bind only the fields exposed by the selected workflow dictionary. Keep setup facts as lookup dependencies when the workflow has no selectable fact for them.
5. If no implemented retrieval route exists, request the specific setup export or an approved read-only service result. Do not invent an API or create a new setup skill solely to satisfy the lookup.

Return the resolved value, stored representation, owning setup domain and applicable scope to rule authoring. Refresh target IDs after migration and report ambiguous names before rule generation.
