# Payables DFF policy mappings

Global segments apply across contexts of the same descriptive flexfield. Context-sensitive segments apply only for their selected context. A field caption such as Region has no universal storage slot. Oracle's localization/global-descriptive-flexfield family (`GLOBAL_ATTRIBUTE*`) is separate from the concept of a global segment in an ordinary DFF.

The following Payables descriptive flexfields use application `200`:

| AP object | Seeded DFF code | Storage | Context discriminator |
| --- | --- | --- | --- |
| Invoice Header | `AP_INVOICES` | `AP_INVOICES_ALL.ATTRIBUTE1` through `ATTRIBUTE15` | `ATTRIBUTE_CATEGORY` |
| Invoice Line | `AP_INVOICE_LINES` | `AP_INVOICE_LINES_ALL.ATTRIBUTE1` through `ATTRIBUTE15` | `ATTRIBUTE_CATEGORY` |
| Invoice Distribution | `AP_INVOICE_DISTRIBUTIONS` | `AP_INVOICE_DISTRIBUTIONS_ALL.ATTRIBUTE1` through `ATTRIBUTE15` | `ATTRIBUTE_CATEGORY` |
| Invoice Holds | `AP_HOLDS` | `AP_HOLDS_ALL.ATTRIBUTE1` through `ATTRIBUTE15` | `ATTRIBUTE_CATEGORY` |

Resolve business names, enabled contexts and segment definitions from the active target configuration. Storage columns such as Attribute1 have no universal business meaning. Retrieve localization and customer configuration when the policy uses global or context-sensitive segments. For `Global Descriptive Flexfield*` and `Global Attribute Category`, identify the owning localization definition and context before assigning meaning.

To resolve an existing or newly customized customer segment:

1. Select the owning object and its DFF code above. Resolve `AP_MANAGE_PAYABLES_DESCRIPTIVE_FLEXFIELDS` (Manage Payables Descriptive Flexfields) through the current FSCR task catalog.
2. Use `core/fusion-api/apps-common/descriptive-flexfields/` and its `references/descriptive-flexfields.md`. Its setup-data retrieval route delegates to `shared/setup-export/task-level-export/` after checking both export/import flags for the exact task. Request current setup data, not an empty template, when the mapping is needed; obey the owning route's scope limits.
3. From the authorized current setup, read global/context-sensitive status, context code/name, segment code/prompt, storage column, enabled/deployed state, value-set identity and permitted stored values/meanings. A template or deployment-status response alone does not supply current segment mappings.
4. Join the verified storage slot to this package's object-qualified SRC code: for example, header `ATTRIBUTE1` maps to `InvoiceHeader.attribute1`. Verify that the target workflow/template exposes that slot and type. Re-fetch after customer customization or deployment changes; the slot's meaning can change by context.
5. Resolve value-set metadata and values through the existing read-only `core/fusion-api/apps-common/value-sets/` contract when applicable, preserving parent/dependent values and display meanings. Unknown mappings stay unresolved.

Supplier and supplier-site DFFs are owned outside AP; use their [supplier](../dependent-objects/supplier-flexfields.md) and [site](../dependent-objects/supplier-site-flexfields.md) dictionaries and obtain their owning setup definitions. Do not reuse invoice DFF slot meanings for them.
