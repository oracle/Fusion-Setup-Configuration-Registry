# Manage Currencies input validation

Source: supplied prompt as revised by the user's Currency-only/defaults instruction,
same-task CSV/XML types, and reviewed Oracle references
mapped in ../SKILL.md#oracle-sources-and-evidence-limits. These checks own input shape; design
policy, lookups and defaults have separate owners. No resource-local processor.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.INPUT | step | 10 | validate_input | valid->CUR.DEFAULTS;invalid->CUR.RETURN_ISSUES | none | stop | Every request; require four mandatory business inputs; omitted defaultable flags proceed to defaults |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Explicit identity | CurrencyCode and Name | Block affected record | Ask for the missing business code/name; never synthesize | Every new identity | |
| Issuing territory | IssuingTerritoryCode or an explicit issuing territory name | Block affected record | Ask for a territory name or code; derive the code through the declared resolver | Every new currency | resolve_currency_territory |
| Explicit precision | Precision | Block affected record | Ask for precision; accept explicit 0; do not default mandatory Precision to 2 | Every new currency | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| CurrencyCode | Nonblank string, maximum 15 in reviewed evidence; no three-letter-only restriction; preserve explicit code | All records | |
| Name | Nonblank string, maximum 80; preserve language context for later conflict check | All records | |
| Description | Optional string, maximum 240; blank remains blank, never copy Name automatically | Supplied or blank | |
| EnabledFlag | Optional input; Enabled maps to Y, Disabled to N; omitted values use the defaulting resource; reject internal X | Supplied/resolved | |
| StartDateActive and EndDateActive | Optional valid calendar dates serialized YYYY/MM/DD; no default to today; reject invalid dates | Supplied | |
| IssuingTerritoryCode | Mandatory code or territory-name selector; reviewed code length 2; write resolved code, never the display name, in CSV | Every record | resolve_currency_territory |
| Symbol | Optional Unicode string, maximum 12; preserve exact supplied value | Supplied | |
| Precision | Mandatory nonnegative integer; explicit zero is valid. Do not infer UI digit width as a numeric maximum or claim every currency uses 2 | Every record | |
| ExtendedPrecision | Optional nonnegative integer or explicit blank; omitted value follows the defaulting resource; zero is not missing | Supplied/resolved | |
| MinimumAccountableUnit | Optional exact decimal denomination; reject nonnumeric/nonfinite data; preserve decimal accuracy, never infer zero or a power of ten | Supplied | |
| CurrencyFlag | Only Type Currency / Y is supported; reject Statistical Unit or N rather than converting it; omitted type follows defaulting | Supplied/resolved | |
| IsoFlag | Optional input; checked/yes maps to Y; non-ISO, no ISO, unchecked/no maps to N; omitted value follows defaulting independently of CurrencyFlag | Supplied/resolved | |
| DeriveType | Blank for no selection; Euro derived maps to EMU; Euro currency maps to EURO; other codes require target-supported evidence | Supplied/resolved | verify_currency_fsm_contract |
| DeriveEffective | Optional valid calendar date serialized YYYY/MM/DD; blank by default; supplied derivation settings remain subject to consistency checks | Supplied | |
| DeriveFactor | Optional exact finite decimal; blank by default; no binary floating-point conversion | Supplied | |
| DigitalCurrencyCode | Optional integer Numeric Currency Code; not a digital-asset flag. No synthesized number or required text zero-padding; reviewed table precision 3 is schema evidence, not UI width | Supplied | |
| Audit fields | CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin are system-managed, not editable business inputs; preserve verified import handling only | All imports | verify_currency_fsm_contract |
| Unknown/regional input | Report Regional Information, Argentina/Russia contexts and flexfields out of scope; reject unknown columns rather than discard | Supplied | |
| CSV shape | Exact 22-column same-task header/order and XML type alignment; standard CSV quoting for comma, quote and newline; Unicode round-trip and exact decimals; preserve explicit zero versus blank versus omitted intent | Prepared artifact | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Territory selector supplied | Lookup | Resolve before substituting a code | resolve_currency_territory |
| Currency identity check not performed | Preparation ZIP blocked | Query currenciesLOV for CurrencyCode and Name independently with CurrencyCodeAllRowsFinder and complete paging | check_currency_identity_conflicts |
| Native package not validated | Data Loader handoff blocked | Apply declared defaults and optional/audit blanks and validate locally. Ordinary create needs no unspecified contract-discovery call; special derivation/update evidence is conditional | verify_currency_fsm_contract |
