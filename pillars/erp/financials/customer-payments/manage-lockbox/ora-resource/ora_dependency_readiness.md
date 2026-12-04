# Manage Lockbox — Dependency readiness

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| LB.SOURCE | Eligible receipt source | Conditional | Business request selects a receipt source | Verify | Target receipt source and BU-to-set assignment |  | An eligible source uses manual type, automatic numbering, a default receipt method and default bank account. | Ask which eligible source to use in the applicable BU. | BatchSourceName and BUName only as evidenced |
| LB.CREATE | Create qualification | Required for create design | Request proposes a new lockbox | Unqualified | Lockbox view attributes and application-module import resolution |  | The view requires Status, SetCode, SetId and BatchSourceSeqId. The import resolves SetCode to SetId, BUName in enterprise context to OrgId, and BatchSourceName plus OrgId to BatchSourceSeqId. | Request the status, set, BU and eligible receipt source. Verify its method, bank and numbering configuration. Record any missing evidence; do not emit a create candidate. | Business references and outstanding qualification only |
| LB.CLAIMS | Claim investigation setup | Conditional | Request enables claims | Verify | Receipt method bank-account setup and Receivables system options |  | Non-invoice-related claims require both AutoMatch and AutoApply disabled at the lockbox and system level. | Verify the configuration and record any prerequisite as a separate task. | Reviewed prerequisite outcome |
| LB.DFF | Deployed segment metadata | Conditional | Request names a local or global flexfield | Verify | Target context, segment and value-set definition |  | CSV storage names do not identify a deployed business segment. | Request the exact target segment and context; keep preexisting values intact. | Reviewed mapping only |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LB.DEPENDENCIES | decision | 30 | resolve_dependency | pass->LB.DEFAULTS;missing->LB.CLARIFY | LB.LOOKUP | stop | Evaluate dependencies requested by the business design |
