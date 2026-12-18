# Expense type tax classification

Enter **Tax Classification Code** on the Expense Types sheet. Normalize the
exact code as `tax_classification_code` on an expense type in the v1.5 design.
Keep it as text, including leading zeros. Blank on edit retains the existing
code. Blank on create leaves it unset. Enter **Clear** on an existing type
and normalize that explicit request as JSON null. A release-matched FSM test
verified that sending a blank `EXM_EXPENSE_TYPE.csv.TaxClassificationCode`
clears the stored code while preserving the other business values. The
builder verifies the exact expense type node and XML attribute in the
fresh task export before writing the field.

## Destination evidence

For assignment of a populated code, use the selected destination and the shared REST client with
`REST-Framework-Version: 9`. Resolve the owning BU through the existing
`finBusinessUnitsLOV` contract. For each distinct BU and effective date,
retrieve all pages of
`GET /fscmRestApi/resources/11.13.18.05/taxClassifications`.
Use `finder=LookupTypeOrgIdAndDateFinder;bLookupType=ZX_WEB_EXP_TAX_CLASSIFICATIONS,bOrgId=<BU ID>,bTrxDate=<date>`.
Use the expense type's resulting Start Date, even when it is in the past.
On an edit with Start Date omitted, use the date retained from the baseline.
The Fusion setup `ExpenseTypeEO` validator binds the owning `OrgId` and the
row's `StartDate` to its `TaxClassificationsVO` accessor. A capture scoped to
today alone cannot establish availability on a historical start date.
Request `LookupCode`, `LookupType`, `StartDateActive`, and `EndDateActive`.
The builder requires one exact Expenses code and checks the effective dates.

Store `tax_classifications` as an array of captures in the
[destination evidence format](destination-reference-contract.md), one per
required BU and effective date. Add the actual query context to each capture:

```json
{
  "name": "LookupTypeOrgIdAndDateFinder",
  "bLookupType": "ZX_WEB_EXP_TAX_CLASSIFICATIONS",
  "bOrgId": 123,
  "bTrxDate": "2026-11-24"
}
```

Use this object as the capture's `finder` field. Keep each capture bound to
the same environment and baseline SHA-256. A company-wide list, another
lookup type, or a code observed in the baseline cannot replace the scoped
finder evidence. Resolve missing, inactive, or ambiguous codes before
candidate preparation.

A passing reference check establishes lookup eligibility. If Fusion rejects
the code during FSM import, inspect the changed child expense types and their
tax fields even when the log names the parent template CSV. Reconcile all
objects against a fresh export before replacing or isolating the rejected
change. Keep the requested code until the implementor selects a correction.

The archived task exports establish the classification column and the
existing representation. Oracle describes setting default tax codes in the
[26D Expense Types topic](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/expense-types.html)
and documents the BU/date finder in the
[26D Tax Classifications REST reference](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-taxclassifications-get.html).
The corresponding 27A pages were unavailable when checked. Verify persistence
on the destination through the approved FSM import and a fresh export.

## Assign Tax Product Category

Enter the exact active **Tax Product Category** code on an existing
expense type. Set **Expense Location** to **Required** unless the expense
type already has that setting. Normalize the code to
`tax_product_category_code` and the location to
`field_behaviors.expense_location`. A blank category cell preserves
the existing value. This workflow supports country-unspecified codes
whose code path equals the code.

Use the shared task-level exporter under Financials > Transaction Tax to
retrieve current data for both reference tasks. Bind the archive digests
and pass the archives to the builder.

| Reference task | Design digest | Builder argument |
|---|---|---|
| Manage Product-Based Fiscal Classifications | `tax_product_export_sha256` | `--tax-product-export-zip` |
| Manage Configuration Owner Tax Options | `tax_options_export_sha256` | `--tax-options-export-zip` |

The builder requires completed exports from the same destination and
release within 24 hours of the expense-template baseline. It checks the
enabled effective product category and one active Expenses report tax
option for the owning BU. The 27.04 FSM request 298646 and fresh export
300105792766186 verified that `SERVICES` and Required Expense Location
both persisted with other business values preserved.
[Oracle 26D Tax Product Category setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/how-to-assign-tax-product-category-to-an-expense-type.html)
