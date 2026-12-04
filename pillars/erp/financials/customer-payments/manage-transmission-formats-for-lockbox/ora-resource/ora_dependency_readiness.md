# Verify task, environment and prerequisites

| Evidence | Check before using it |
|---|---|
| Task catalog | Financials, Customer Payments, AR_MANAGE_TRANSMISSION_FORMATS_FOR_LOCKBOX; CSV flag Y |
| Environment | Match exact environment and release on the current-data package and template. Require a new binding after any target or release change. |
| Package | Confirm the XML task identity, three CSV members, column ordering, parent paths and node sequence against the task-bound template. Treat missing or unexpected members as a catalog/package mismatch. |
| User access | Verify the principal has the Set Up Receivables Transmission Format privilege through the governing workflow. Role documentation alone does not establish an individual's grant. |
| Request | Confirm the bank file specification, intended record layout, parent context, scope, and requested operation. Require export-backed uniqueness for comparisons, recording any ambiguity. |

The 26D documentation and 26.10 model corroborate header, record and field storage. The observed data and header-only template are from 27A. A header-only ZIP lacks the field labels, alternate-key flags, lengths and required markers of the separate CSV Template Report. External evidence must come from the authorized routed workflow.

Source: [Financial Application Administrator security reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oafrm/Financial_Application_Administrator_job_roles.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LBOX_DEPENDENCY | step | 20 | resolve_dependency | success->LBOX_DEFAULT | LBOX_INPUT | stop | true |
