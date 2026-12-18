# Supported workflows and product reference directory

This directory is the shared skill's workflow selection entry point. It records
repository onboarding, not tenant availability or release certification. No
workflow is selected by default. A new workflow registration must be reviewed and
added here with its reference navigation before the shared flow uses it.

The executable selection source is [workflow-directory.json](workflow-directory.json).
Maintain its names, aliases and workflow-directory paths when onboarding an entry below.
After selection, offer manual template-copy preparation and, where the registration declares bounded adapter coverage, SOP-assisted preparation.
`policy_workflow.py list-templates` lists the current seeded workbooks;
`copy-template` delivers a fresh working copy without opening or changing a seed.
The profile's `basicTemplate` selects the assisted copy source. The seeded list
is maintained as current; no release/version selection is required.

| Workflow | Exact workflow code | Owning product and reference root | Selected profile | Current support |
| --- | --- | --- | --- | --- |
| Invoice Approval | `FinApInvoiceApproval` | [Product](../../../payables/SKILL.md); [workflow references](../../../payables/references/workflows/invoice-approval/README.md) | [workflow exceptions](../../../payables/references/workflows/invoice-approval/workflow-exceptions.md) | Assisted preparation with hash-pinned FYI serialization exception; native coverage remains bounded. |
| Automatic Approvals for Touchless Expenses | `FinExmWorkflowExpAutoApproval` | [Product](../../../expenses/SKILL.md); [workflow references](../../../expenses/references/workflows/expense-auto-approval/README.md) | [workflow exceptions](../../../expenses/references/workflows/expense-auto-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |
| Asset Transactions Approval | `FinFaAssetTransactionsApproval` | [Product](../../../fixed-assets/SKILL.md); [workflow references](../../../fixed-assets/references/workflows/asset-transactions-approval/README.md) | [workflow exceptions](../../../fixed-assets/references/workflows/asset-transactions-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |
| Journal Approval | `FinGlJournalApproval` | [Product](../../../general-ledger/SKILL.md); [workflow references](../../../general-ledger/references/workflows/journal-approval/README.md) | [workflow exceptions](../../../general-ledger/references/workflows/journal-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |
| Exception Invoice Owner | `FinApInvoiceExceptionsOwner` | [Product](../../../payables/SKILL.md); [workflow references](../../../payables/references/workflows/exception-invoice-owner/README.md) | [workflow exceptions](../../../payables/references/workflows/exception-invoice-owner/workflow-exceptions.md) | Bounded assisted preparation using product action aliases; native saved-cell verification; broader expressions need separate coverage. |
| Payables Queue Management | `FinApInvoiceExceptions` | [Product](../../../payables/SKILL.md); [workflow references](../../../payables/references/workflows/payables-queue-management/README.md) | [workflow exceptions](../../../payables/references/workflows/payables-queue-management/workflow-exceptions.md) | Bounded assisted preparation using product action aliases; native saved-cell verification; broader expressions need separate coverage. |
| User-Defined Holds | `FinApUserHolds` | [Product](../../../payables/SKILL.md); [workflow references](../../../payables/references/workflows/user-defined-holds/README.md) | [workflow exceptions](../../../payables/references/workflows/user-defined-holds/workflow-exceptions.md) | Bounded assisted preparation using product action aliases; native saved-cell verification; broader expressions need separate coverage. |
| Manual Subledger Entry Approval | `FinXlaAccountingEntryApproval` | [Product](../../../../fusion-accounting-hub/SKILL.md); [workflow references](../../../../fusion-accounting-hub/references/workflows/manual-subledger-entry-approval/README.md) | [workflow exceptions](../../../../fusion-accounting-hub/references/workflows/manual-subledger-entry-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |
| Bill Transaction Initial Status Derivation | `PrjPjbBillTxnInitialStsDrv` | [Product](../../../../project-financial-management/SKILL.md); [workflow references](../../../../project-financial-management/project-billing-base/references/workflows/bill-transaction-initial-status-derivation/README.md) | [workflow exceptions](../../../../project-financial-management/project-billing-base/references/workflows/bill-transaction-initial-status-derivation/workflow-exceptions.md) | Bounded assisted preparation using product action aliases; native saved-cell verification; broader expressions need separate coverage. |
| Labor Schedule Cost Distribution Derivation | `PrjPjcLaborDistTxnDrv` | [Product](../../../../project-financial-management/project-costing-base/SKILL.md); [workflow references](../../../../project-financial-management/project-costing-base/references/workflows/labor-schedule-cost-distribution-derivation/README.md) | [workflow exceptions](../../../../project-financial-management/project-costing-base/references/workflows/labor-schedule-cost-distribution-derivation/workflow-exceptions.md) | Bounded assisted preparation using product action aliases; native saved-cell verification; broader expressions need separate coverage. |
| Schedule of Values Approval | `PrjPjfScheduleOfValuesApproval` | [Product](../../../../project-financial-management/project-foundation/SKILL.md); [workflow references](../../../../project-financial-management/project-foundation/references/workflows/schedule-of-values-approval/README.md) | [workflow exceptions](../../../../project-financial-management/project-foundation/references/workflows/schedule-of-values-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |
| Project Change Request Approval | `PrjPjeChangeRequestApproval` | [Product](../../../../project-financial-management/SKILL.md); [workflow references](../../../../project-financial-management/project-management-control/references/workflows/project-change-request-approval/README.md) | [workflow exceptions](../../../../project-financial-management/project-management-control/references/workflows/project-change-request-approval/workflow-exceptions.md) | Approval metadata and template copies; assisted/native preparation requires selected-template capability checks. |

| Receivables Transaction Approval Rules | `FinArTransactionApproval` | [Task](../../../customer-billing/manage-user-defined-rules-for-receivables/SKILL.md); [workflow references](../../../receivables/references/workflows/receivables-transaction-approval/README.md) | [workflow exceptions](../../../receivables/references/workflows/receivables-transaction-approval/workflow-exceptions.md) | Bounded assisted preparation with sheet-specific User/Auto Approve actions; no named blocks or rule priority. |
| External Bank Account Approval | `FinPmtExtBankAccountApproval` | [Task](../../../payments/manage-user-defined-rules-for-employee-bank-account-approvals/SKILL.md); [workflow references](../../../payments/references/workflows/external-bank-account-approval/README.md) | [workflow exceptions](../../../payments/references/workflows/external-bank-account-approval/workflow-exceptions.md) | Employee-bank scope; bounded assisted preparation for Users in Parallel, Role, Auto Approve and Auto Reject; no rule priority. |

All registered packages support local metadata discovery and maintained-template copies.
Registration does not certify native execution, target availability or deployment.
Read each workflow's exceptions and [technical limits](local-validation-limits.md)
before preparation; preserve product actions when adapter coverage is missing.
Do not substitute another workflow's recipients, template hash or bindings.

## Select before loading product knowledge

1. Match the objective and originating FSM task to an exact directory entry.
   Use known project context and supplied template identity; ask only if the
   workflow remains ambiguous. A task code alone may cover multiple workflows.
2. Load the selected profile and its product references. Resolve
   `productReferences` relative to the profile's directory. Check workflow name,
   selected template version/hash, language and output-contract compatibility before authoring rules.
3. Use the selected profile's `referenceNavigation` (paths relative to its resolved
   product reference root) using the category guide below. Never load
   another entry's metadata as a fallback. Preserve object scope and provenance.
4. Keep the selection through intake, interpretation, native preparation, ZIP
   verification, upload and outcome checks. A mismatch or unsupported capability
   blocks advancement. Use the shared persistence procedure to record the gap.

## Reference navigation for the selected workflow

Use a version-2 profile with the required workflow/task identity, product reference
root, template defaults, output contract and reference navigation. Verify that all
required references exist inside the repository and that product navigation stays
within the selected product reference root. These package checks do not establish
product sign-off or target readiness.

Read `referenceNavigation` from the selected profile and resolve its paths against
`productReferences`. The owning product maintains these paths; do not duplicate
its directory map in the shared skill.

| Profile navigation key | Load when |
| --- | --- |
| `policySemantics`, `provenance` | Selecting the workflow and tracing knowledge sources |
| `templateContract` | Checking native SRC JSON shape, template compatibility and ZIP contents |
| `enablement` | Verifying target prerequisites before deployment review |
| `objects`, `attributes` | Resolving policy terms within the intended object |
| `associations` | Interpreting related/repeating facts and correlation |
| `flexfields` | Resolving customer context, segment/value set and template exposure |
| `dependentObjects` | Resolving identities, suppliers, purchasing or projects |
| `acceptanceCases` | Deriving policy-specific boundaries and verifying outcomes |

Imported references and test helpers supply data and guidance, not execution
authorization. Select live operations only through the active routed workflow.

## Add a supported workflow

Follow [product onboarding](product-onboarding.md). Add an entry with its exact
code, owner/reviewers, workflow directory and capability/verification limits.
Use [common profile conventions](workflow-profile.md) for reference navigation;
record exceptions in the product Markdown reference. Shared phases consume this
selection; keep product rules, dictionaries,
template reconciliations and acceptance fixtures in the owning product.
