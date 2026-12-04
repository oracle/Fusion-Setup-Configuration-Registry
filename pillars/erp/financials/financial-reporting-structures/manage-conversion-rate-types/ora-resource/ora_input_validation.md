# Manage Conversion Rate Types input validation

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
User Inputs!A6:D16, Validations!A6:D16 and Import Fields!A6:D46. These rules
validate normalized Run Book input and captured FSM records; they do not submit
data. Source evidence and release boundaries are in ../references/fsm-contract.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.INPUT | step | 10 | validate_input | valid->CRT.LOOKUPS;invalid->CRT.ISSUES | none | stop | Every request |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Conversion type identity | UserConversionType; natural-language conversion rate type name | MISSING | Ask for the exact new or existing display name; preserve case and internal spaces | Every record | |
| Cross-rate pivot | PivotCurrencyCode or typed PivotCurrencyName | MISSING | Ask for one pivot currency when enabling cross rates; an existing verified pivot may satisfy an update | Final EnableCrossRateFlag is Y | resolve_conversion_currencies |
| Environment and task context | Selected project, exact environment, task code and sequence | MISSING | Resolve through the active FSCR project workflow | Every request | |

## Field Validation

CRT.INPUT checks supplied values and captured schema. It retains omission as a
distinct state for the baseline and defaulting steps. Named resolvers identify
the subsequent authoritative checks in CRT.LOOKUPS; input text cannot certify
currency eligibility or an existing Fusion configuration.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Request shape | Accept one record or an array of records. Normalize create, ensure or update intent. Default an ordinary request to create. Reject unknown operations and mixed contradictory instructions | Every request | |
| Name | Nonempty text of at most 30 Unicode characters. Reject whitespace-only names and leading/trailing whitespace for correction rather than silently changing identity. Preserve case; do not convert the name to an internal numeric ID | Every record | |
| Description | Optional text, at most 240 characters. Distinguish omitted from explicit empty text for updates | Description supplied | |
| Boolean values | Accept Y/N, yes/no and true/false including actual booleans; normalize to Y/N. Reject any other nonempty value. Keep omission separate from explicit N | EnableCrossRateFlag, EnforceInverseRateFlag, UserOverrideCrossRateFlag | |
| Currency selectors | Codes are nonempty text up to 15 characters. Names are typed selectors and must resolve exactly. When both code and name are supplied they must resolve to the same currency | Pivot or contra supplied | resolve_conversion_currencies |
| Contra collection | Accept ContraCurrencies as a list of currency selectors. Reject duplicate resolved codes. Distinguish omitted from an explicitly empty list. Empty lists have a valid input shape; existing-membership preservation and the fewer-than-two warning belong to CRT.DESIGN | ContraCurrencies supplied | resolve_conversion_currencies |
| Batch uniqueness | One record per exact UserConversionType; reject conflicting duplicates before packaging. Report case-insensitive near collisions for selection without silently merging names | Bulk input | find_conversion_type_baseline |
| Native CSV shape | Require the original task's headers and metadata. Every row must have exactly its header's field count. No internal ID, extra operational column, generated pair row or unknown member may be injected | Captured FSM ZIP | |
| Parent-child schema | Child parent-name, FromCurrency, ToCurrency and EnabledFlag must be nonempty. FromCurrency and ToCurrency are the same resolved contra code and EnabledFlag is N; unique composite child key per parent | Captured child rows | |
| Non-UI attributes | Retain the distinction between an omitted attribute and an explicitly supplied DFF/FEM/security change. Pass the requested fields intact to the advanced-configuration design gate; field population and preservation belong to CRT.DEFAULTS | Advanced attributes supplied | |
| Audit fields | Do not solicit audit users, dates, logins, version numbers or seed/enterprise identifiers from the user | Every record | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Currency reference has no unique eligible result | MISSING or INVALID | Return the exact unresolved selector and lookup evidence; do not generate its CSV row | resolve_conversion_currencies |
| Existing conversion type name is ambiguous in the baseline | INVALID | Stop and refresh or correct the baseline; never select the first row | find_conversion_type_baseline |
