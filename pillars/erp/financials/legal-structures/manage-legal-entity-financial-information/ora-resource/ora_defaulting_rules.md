# Defaulting rules

These are conservative FSCR input-handling rules, not Oracle application defaults. No universal country, calendar, company type, activity or financial-segment default is established by the task name, catalog flag or template.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Explicitly supplied financial value | Retain the valid supplied native value, including zero | Every supplied mapped financial value | No | |
| Parent Name | Use the exact freshly resolved parent Name; never rename it | Native row requires parent identity context | No | resolve_legal_entity_financial_parent |
| LeInformationContext | No inferred context; require supplied compatible context when the mapped native operation needs it | Context-dependent input | No | |
| TerritoryShortName | Fill the exact validated short name for the established existing legal country. This is required native parent context, not a country default or change; use only the compatible template's existing string column | Every submitted parent row | No | resolve_financial_owner_evidence |
| GeographyCode and TerritoryCode | Optional country carriers; leave blank when unnecessary. If supplied under the supported mapping, require consistency with the same existing-country receipt. Neither code replaces TerritoryShortName | Native parent-row preparation | No | resolve_financial_owner_evidence |
| Unrequested native parent fields | Leave optional native cells blank; do not synthesize a value, copy historical state or require all other parent fields to be supplied | Template row preparation | No | |
| Other package CSVs | Header-only with the original native headers; no related setup rows | Financial-only package | No | |
| Explicit clear request | No implicit clearing or invented null sentinel | A blank/clear is explicitly requested | No | |
| Preferred Electronic Invoice Delivery Method | No automatic enablement and no Paper default | Delivery method is not supplied | No | |
| Country, calendar, company type and activity | No generic business-value default | A context-specific business input is absent | No | |
| Configured segment default | Apply only an explicit compatible literal/typed default whose DefaultType establishes literal semantics and whose value passes the same field/reference validation; otherwise return the precise required input | Applicable required field is omitted and current configuration establishes a default | No | resolve_financial_field_contract |
| Context column token | A column-reference token such as LE_INFORMATION_CONTEXT is not a literal context value; blank DefaultType with that token establishes no country default | DFF context-definition metadata | No | resolve_financial_field_contract |

## Defaulting boundaries

Oracle's [UBL delivery setup](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/xml-ubl-2-1-transaction-delivery-and-final-printing.html) describes a Paper default for the customer account's Preferred Delivery Method. That is a different field on a different object. Do not copy it into the legal entity's financial information.

A template establishes schema, not current stored values. No financial before-state snapshot or financial-task data export is selected. The qualified parent-owner dependency export may supply only the missing context whitelisted by reference lookups; it is not a source of defaults or unrequested financial values. Do not reuse historical exports or direct Fusion UI inspection to fill missing inputs. Request precise mandatory business input only if the declared permitted reads cannot supply it.

Retain all template columns. Complete the mandatory parent-country encoding check before treating other omitted cells as optional. Omitted intake leaves another optional native cell blank; this is ordinary template preparation and does not require a preservation experiment or full-record snapshot before import. It is not an explicit clearing request or proof that every target attribute is preserved. Native processing owns blank-cell handling; stop for an unresolved parent-country contract, another known applicable conflict, missing required input or an unsupported intentional clear. Terminal counts establish processing acceptance; they do not establish attribute readback.

Do not execute SQL, expression, bind-variable or sequence defaults from exported configuration. Such a default needs its owning supported contract; an unevaluated expression is never serialized as the financial value. UI acceptance of an explicit blank does not establish a CSV clearing sentinel or change this import boundary.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LEFI.DEFAULTS | step | 40 | apply_default | preserved->LEFI.DESIGN;unverified->RETURN_ISSUES | LEFI.DEPENDENCIES | stop | Validated financial-only change intent |
