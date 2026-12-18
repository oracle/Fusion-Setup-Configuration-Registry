# Corporate-card receipts and expense-type mappings

## Normalize workbook changes

On Report Templates or Expense Types, map the two receipt fields to
`receipt_rules.card_receipt_required` and `receipt_rules.card_receipt_threshold`.
Confirm the level if the request leaves it ambiguous. For edits, omit blanks
and retain the baseline value. Clear a threshold only on an existing record
whose resulting flag is No. A resulting Yes requires a finite threshold, and
zero counts as a value. New records use No and a blank threshold unless the
workbook supplies card receipt settings.

| Business fields | Template CSV | Expense type CSV |
|---|---|---|
| Require Corporate Card Receipts? | `CcReceiptReqFlag` | `CcReceiptRequiredFlag` |
| Corporate Card Receipt Threshold | `CcReceiptReqLimit` | `CcReceiptThreshold` |

The fresh export must expose both receipt columns in its CSV and XML metadata.
Setting receipt rules does not enable card mappings or alter the fallback card
expense type. Current workbook edits retain the type's existing tax and
Projects values.

## Template activation and fallback

On Report Templates, normalize Enable Corporate Card Mapping? to
`enable_card_mapping` and Fallback Card Expense Type to
`fallback_card_expense_type`. Omit blanks. An activation uses `Yes`.
The candidate writes `EnableCcMappingFlag=Y` and serializes the exact
persisted expense type name to `ExpenseTypeName`. A fallback-only edit
requires the template to have card mapping enabled already.

Require an existing template and one exact contextual fallback from the
baseline's expense types. When the template is currently disabled,
require one `DFLT_CC_EXP_TEMPLATE_ID` setting for that BU whose decoded
template name matches the existing template. The raw ID remains unchanged.
Block if another template in that BU has card mapping enabled. Use the
fresh task export to confirm the template and organization-setting schemas.
Import activation or fallback edits through the existing review and approval
flow. Add mapping rows only after the template is visible as card-enabled
in a fresh export.

An archived 26.10 task export confirmed the setting key and the template
attributes. A populated 27.04 task export confirmed that fallback names
resolve within the owning BU and template. Archived exports establish
schema and identity. Target-release import acceptance still needs a
governed import and fresh export.

Normalize Corporate Card Mappings rows to the v1.5 top-level `card_mappings`
array. Include each owning business unit and template in `templates`. An
identity-only entry is sufficient when only the mapping changes.

```json
{
  "card_mappings": [
    {
      "business_unit": "Example Operations",
      "template_name": "Travel",
      "card_expense_type_code": "EXAMPLE_HOTEL",
      "expense_type_name": "Hotel",
      "automatic_itemization": "Yes",
      "default_itemization_type_name": "Other Hotel Charge"
    }
  ]
}
```

The builder classifies each mapping by the exact corporate-card code and its
existing Business Unit + Template context. It verifies the card mapping node
and exact columns in the fresh archive. `Name` is the mapped expense type and
`Name1` is the default itemization expense type. A new mapping requires the
mapped type and an explicit automatic-itemization flag. An edit overlays
supplied fields on the existing row. A resulting Yes requires a default type
that matches the mapped type or one of its existing itemization children.
The default can only be set when the resulting flag is Yes.

The template must already have `EnableCcMappingFlag=Y`. The mapped type,
default type, and any required itemization relationship must already exist in
the selected template's baseline. If a dependency is new, complete and verify
its supported setup before submitting the mapping. Keep the full template
ancestor and all unrelated rows in the archive. The mapping member is rewritten
only when a mapped field changes. Include the mapping delta in the standard
CSV, ZIP, and Data Loader review.

## Destination lookup evidence

Use the shared REST client with the selected destination and
`REST-Framework-Version: 9`. Query
`GET /fscmRestApi/resources/11.13.18.05/genericLookups` with
`q=LookupType='EXM_CARD_EXPENSE_TYPE'`. Retrieve all pages, require one exact
lookup parent, and follow its same-origin `lookupCodes` child link. Retrieve
all child pages with LookupCode and EnabledFlag. A requested code must match
one enabled row exactly. Resolve missing, disabled or ambiguous codes before
building a candidate. A feed transaction code or merchant category code does
not substitute for this lookup code.

Retain the parent and child batches in the existing `--reference-evidence`
file as `card_lookup` and `card_expense_types`, respectively. Use the
[destination evidence format](destination-reference-contract.md)
and add `origin` to both batches from the configured REST base URL
(scheme and authority only). Include the parent `links` collection in
the retained parent item. Child `path` must match the returned same-origin
`lookupCodes` link. Keep capture evidence private.

## Release qualification

The sibling Corporate Card Expense Types Mapping task's source review
established that the shared ExpenseTemplateService importer resolves
`Name` and `Name1` in the owning template and resolves the default only
when automatic itemization is enabled. Its observed export and the current
target's fresh template export are separate evidence. The approved Data Loader
result and a fresh verification export establish persistence on the target
release.

Oracle documents receipt rules and automatic itemization in the 26D
[Expense Types](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/expense-types.html)
topic. The 27A topic was unavailable when checked. The
[26D Mapping Rules topic](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html)
describes feed transaction mapping and template expense type mapping as
separate setup steps.

## Switch the business-unit default template

Select **Set as Default? = Yes** on an existing card-enabled template.
The selected template must be currently effective, and the fresh baseline
must have exactly one existing `DFLT_CC_EXP_TEMPLATE_ID` setting for the
BU. Blank or No preserves the setting. This route does not activate
mapping as part of the switch.

Use the core REST client with `REST-Framework-Version: 9` to retrieve
`GET /fscmRestApi/resources/11.13.18.05/expenseTemplates` scoped by the
resolved BU's `OrgId`. Retrieve all pages needed to resolve both the
current and proposed templates. Request `ExpenseTemplateId`, `OrgId`,
`BusinessUnit`, `Name`, and `EnableCcMappingFlag`. Capture each BU
response as one entry under `expense_templates` in the
[destination evidence format](destination-reference-contract.md) with
the integer `org_id` from the request. Oracle may return `OrgId` and
`ExpenseTemplateId` as decimal strings or integers. Require exact names and IDs in the
same BU. The current ID must agree with the baseline setting, and the
proposed template must be card-enabled in both sources.

The builder updates only the selected organization's `SettingValue`
and `SettingValueDecoded` in `EXM_ORG_SETTING.csv`, using the resolved
target ID and exact name. The Expenses System Options source review
identifies the organization-setting importer's template-specific decoded
value handling. This route applies the same export representation and
preserves all unrelated organization settings. Use the usual candidate
review and approval for the default change.

Oracle documents changing to a card-enabled template in
[26D Options for Creating Expense Templates](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/options-for-creating-expense-templates.html).
The template identity fields are in the
[26D expense templates REST reference](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-expensetemplates-get.html).
The 27A REST topic was unavailable when checked. Verify the new default
in the fresh post-import export.

The 27.04 fallback clearing test sent a blank `ExpenseTypeName` on an
existing card-enabled, nondefault template with no mapping rows. FSM
request 298626 succeeded. Export 300105792766127 retained the original
fallback and showed no other business changes. The workbook continues to
accept populated fallback updates and preserve the stored value for an
empty cell.

## Disable card mapping

Select **Enable Corporate Card Mapping? = No** on an existing nondefault
template with no card-mapping rows. Leave the fallback cell blank. The
builder checks the BU default and the existing fallback's template and
preserves the fallback. An already-disabled template stays disabled.
Submit any card-mapping edits separately.

On 27.04, FSM request 298633 changed the flag from Yes to No.
Export 300105792765114 confirmed the original fallback, the BU default,
and all other business values were preserved. Assigning virtual cards
requires a separate execution contract. Row deletion is outside this skill.
