# Key flexfields and enterprise setup — reviewed copy

An asset book, ledger, chart-of-accounts structure, asset-category structure, asset-key structure and asset-location structure are separate setup entities. The general names, exact codes and stored values below must not be substituted for each other.

| Requirement | Authoritative source / owning setup | Scope to retrieve | Supported retrieval method |
| --- | --- | --- | --- |
| Asset book | Manage Asset Books | Book code and identifier, book class, linked ledger, chart of accounts, transaction approval setup and security | Approved task inquiry/export or read-only setup service available in the target environment. |
| Ledger | Ledger setup linked to the asset book | Ledger identifier/name, ledger currency, chart and access scope | Manage Primary/Secondary Ledgers or approved ledger export; confirm the Assets book link. |
| Accounting KFF (GL#) | Chart of Accounts setup and the asset book’s configured chart | Exact chart structure/instance, enabled segments, order, labels, qualifiers, value-set IDs/codes, dependencies, eligible stored/display values and valid combinations | Manage Chart of Accounts Structures/Structure Instances, Value Sets/Values and Account Combinations; use only a retrieval/export contract actually available. |
| Asset category KFF (CAT#) | Asset Categories and Assets category-flexfield setup | Category structure instance, segment order, configured labels/value sets; proposed versus existing category | Manage Asset Categories and Assets key-flexfield setup. |
| Asset key KFF (KEY#) | Asset Keys and Assets key-flexfield setup | Structure instance, segment order, enabled values and value sets | Manage Asset Keys and Assets key-flexfield setup. |
| Asset location KFF (LOC#) | Asset Locations and Assets location-flexfield setup | Structure instance, segment order/value sets and the selected source/destination location | Manage Asset Locations and Assets key-flexfield setup. |
| Cost-center manager | Department cost-center information and HR workforce setup | Cost-center value, optional balancing value, designated manager, current effective dates and manager’s primary assignment | Department cost-center information and authorized HR inquiry/export; verify chart, balancing and effective workforce scope. |
| Retirement reason | Assets lookup and reference-data-set setup | FA_RETIREMENT_TYPES reference group, FA_RETIREMENT_TYPE lookup, common set 0 plus book-assigned set | Target lookup/reference-data-set setup or registered read-only lookup result, explicitly constrained to the target book. |
| Supplier | Supplier information recorded on the proposed addition’s source detail | Source approval detail and book; any supplier/site/BU needed to disambiguate a supporting lookup | Authorized staged addition inquiry/export; supporting supplier master lookup must be reconciled to the staged snapshot. |
| Person/workforce setup | HR-owned primary assignment, job, grade, position, person names and application users | Explicit role/side, current effective dates, business group/reference set, language and profile-dependent record selection | Authorized HR/person/user setup inquiry or approved read-only export. |
| Business unit / Project | No corresponding selectable fact/attribute in this template | May be external lookup context only when the actual retrieval requires it | Do not manufacture SRC fields or map these concepts to a ledger, HR organization, asset book or unverified flexfield. |

## Account and segment resolution procedure

1. Resolve the Assets book first and retain its ledger and configured chart of accounts. Read the deployed chart segment order and qualifier-to-segment mapping; do not assume segment 1 is company, segment 2 is cost center, or that GL_ACCOUNT occurs in a particular position.
2. For a natural-account/cost-center/balancing policy, select the corresponding qualified field on the intended source/receiving/clearing-account object. For a numbered-segment policy, select only that position after verifying its configured label and value set.
3. Retrieve the stored segment string using its exact value set, dependencies, effective dates and enabled/security filters. An identical display label in another value set is not the same entity. Preserve leading zeros.
4. For account-combination policies, validate the combination separately; these facts expose individual segments rather than a universal full-account string. An internal account-combination identifier cannot be used as a segment String value.
5. Resolve CAT#, KEY# and LOC# independently from GL#. Check the associated structure instance in Assets system setup. Customer names for segments require a deployed definition and are not reusable aliases across structures.
6. Ask for clarification when one label matches several books, ledgers, structures, value-set values or persons. Record the resolved IDs as evidence, while writing the field’s required stored representation into the rule.

## Retrieval availability in this folder

The original file refers to `manage-asset-books`, `manage-asset-categories`, chart-of-accounts and shared data-loader skill directories. Those implementations are **not present in this supplied pillars folder**. Treat them as repository route references, not callable skills or verified integrations. Use the supported target setup tasks/export or a configured read-only service; if none is accessible, request the specific export. Do not invent a REST endpoint, authorization, SQL execution facility or a new setup skill to fill the gap.

No target environment was supplied, so the actual book/ledger IDs, enabled KFF structures, labels, value sets, configured country and tenant entities remain unresolved. This is an evidence boundary, not proof that a setup does not exist.
