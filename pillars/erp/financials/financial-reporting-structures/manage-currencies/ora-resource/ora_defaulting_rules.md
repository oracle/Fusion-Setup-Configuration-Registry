# Manage Currencies defaults

Source: the user's revised Currency-only/defaults instruction. The developer
explicitly authorizes preparation defaults below. Apply them in CSV generation
without another default-confirmation question. They are FSCR preparation policy,
not a claim that Fusion supplies or validates those values automatically.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.DEFAULTS | step | 20 | apply_default | resolved->CUR.LOOKUPS;unresolved->CUR.RETURN_ISSUES | CUR.INPUT | stop | Apply declared defaults to omitted inputs after four mandatory fields pass; preserve explicit supported values and optional blanks |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | Y; write explicitly in CSV | New create with omitted enabled choice; explicit disabled/no/N writes N | No | |
| CurrencyFlag | Y; Type=Currency; write explicitly in CSV | New create with omitted type; explicit Statistical Unit/N is rejected as unsupported | No | |
| IsoFlag | Y; write explicitly in CSV | New create with omitted ISO choice; explicit non-ISO, no ISO, unchecked/no/N writes N | No | |
| CurrencyCode, Name, IssuingTerritoryCode, Precision | No default; mandatory user business inputs, with territory name resolved to code | Every new currency; Precision 0 counts as supplied | No | |
| ExtendedPrecision | 5; write resolved integer in CSV | New create with omitted ExtendedPrecision; otherwise preserve supplied integer including zero or explicit optional blank. Validate defaulted and supplied integers against Precision before generation; if 5 is too low, ask for a compatible user value, never increase automatically | No | |
| Description, DigitalCurrencyCode, Symbol, MinimumAccountableUnit | Empty CSV cell | Omitted optional input; preserve explicit Unicode, integer/decimal values and zero without replacing with defaults | No | |
| StartDateActive, EndDateActive, DeriveEffective, DeriveType, DeriveFactor | Empty CSV cell | Omitted optional input; never default dates to today or invent a Euro relationship | No | |
| CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate, LastUpdateLogin | Empty CSV cells; no copied or fabricated audit identity | System-managed, optional for create input; validate package locally, and leave audit assignment to the approved Fusion import | No | verify_currency_fsm_contract |
| Existing records | No create defaults on an update or no-op; preserve all unspecified fields after update semantics are verified | Explicit existing-record operation | No | verify_currency_fsm_contract |

No default may synthesize CurrencyCode, Name, Issuing Territory, mandatory
Precision or audit identity. Include applied defaults and their source (this
user-authorized policy) in the existing preparation result. Preserve the full
22-column header and order; empty optional cells must not shift later values.
An explicit blank for required resolved flags is invalid, not an instruction
to emit null. Existing-record updates never inherit create defaults.

For a new-currency preparation request, apply these defaults only to a separate
candidate row. Keep the original supplied/omitted/blank values for comparison.
If later evidence identifies an existing record, discard the candidate's create
defaults before comparing or reporting a no-op/update; never apply them to the
existing record. Unknown optional values serialize as empty cells, never as
placeholder text. Preparation is not a target existence or import-readiness claim.
