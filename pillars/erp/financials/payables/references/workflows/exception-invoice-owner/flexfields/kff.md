# Key flexfields and enterprise setup

Resolve the invoice or interface business unit, supplier/site, ledger, legal entity, currency and payment terms, together with the enabled target invoice-owner user identity. Keep interface load-request scope separate from persisted invoice scope. This template does not expose an arbitrary GL account-combination fact. Do not offer account-segment rules that its attribute dictionaries do not contain.

## Existing setup skills

Use these repository routes where their task contract covers the required setup:

- `pillars/erp/financials/payables/manage-common-options-for-payables-and-procurement/`
- `pillars/erp/financials/payables/manage-payment-terms/`

## Retrieval contract

1. Resolve the setup task from the effective FSCR offering/functional-area/task catalog. Use its supported retrieval/export contract and `core.data-loader` where that task provides it.
2. Retrieve the target setup values with their organization, ledger, structure instance, effective dates, enabled state and display-name/stored-value pair.
3. For KFFs, retrieve segment order, qualifiers, labels, value-set codes, allowed values and combination validation. Map the business meaning through the deployed structure, not through an assumed segment position.
4. Bind only the fields exposed by the selected workflow dictionary. Keep setup facts as lookup dependencies when the workflow has no selectable fact for them.
5. If no implemented retrieval route exists, request the specific setup export or an approved read-only service result. Do not invent an API or create a new setup skill solely to satisfy the lookup.

Return the resolved value, stored representation, owning setup domain and applicable scope to rule authoring. Refresh target IDs after migration and report ambiguous names before rule generation.
