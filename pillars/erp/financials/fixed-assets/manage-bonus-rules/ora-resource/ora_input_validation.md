# Manage Bonus Rules: Input Validation

## Creation Scope

This scope supports new rules and verification of an exact existing match.
Updates, deletes, clearing existing fields and adding rates to an existing rule
are outside the current scope. Return an out-of-scope result before live calls
or packaging for these requests. Do not change the operation or name silently.
Deferred update rules do not block independent creation. This scope boundary
does not claim that Oracle lacks update support.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation | Create, compare, validate, export or validate a supplied creation package | Clarify only if the intended action is unclear | Keep the requested operation | Every request | |
| Identity | Bonus rule name and reference data set | Ask for the name; apply Defaulting Rules for an omitted set | Verify the exact rule and set | Create/compare/validate | resolve_bonus_rule_identity |
| Definition | Description, choices and requested rate schedule | Apply Defaulting Rules, then ask for missing required values | Use Field Validation below | Create | |

## Required and Optional Fields

Apply the documented creation defaults before checking completeness. Ask only
for mandatory fields still missing after defaulting. A field becomes mandatory
when the selected choice or current flexfield definition requires it. Validate
supplied optional values; never replace an invalid supplied value with a default.
Omitted optional values do not require a separate acceptance investigation.
Defaulting Rules owns their defaults and blank serialization.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Both are required. Preserve text; do not truncate. Name precision is 30 and description precision is 80. The entity counts UTF-16 text units; supplementary characters count as two. Apply these established limits without a separate non-ASCII storage-proof gate; report any actual import validation error through Error Handling. | Supplied definition | |
| Reference data set | Accept a business name; resolve its code internally. | Identity | validate_reference_data_set_name |
| Bonus rate | Require a finite decimal and apply Rate Units below. Year rates must be between -100% and 100%, inclusive. Preserve the sign and decimal precision; zero is a supplied value. | Supplied rates | resolve_bonus_fsm_contract |
| Year range | Use whole numbers with four-digit precision. Starting year is required; ending year may be blank. A supplied end must be at least the start. For an ordinary Year schedule, the first start is 0 or 1; each later start must exceed the previous nonblank end. Do not require contiguous ranges or invent a final end. | Year rates | |
| Duplicate rate rows | Reject duplicate rate keys within the same rule and set, using the target-schema key defined in Reference Lookups. | Rate schedule | |
| One-Time | Accept Yes or No. Yes allows at most one rate row: start and end must both be 0 or both be 1. | Rule definition | |
| Calculation basis | Accept Basis used by depreciation method or Change in cost. Other country-specific fields outside the current template require a separately supported route. | Rule definition | resolve_bonus_fsm_contract |
| Rate type and periods | Accept Year or Period. Period requires a calendar and starting period; retain a supplied ending period. For Period only, verify the feature, calendar and fiscal-year references. Year skips those lookups. A period or calendar supplied with Year needs clarification, not silent removal. | Rule definition and schedule | resolve_bonus_period_references |
| Recapture years | Change in cost requires a nonnegative whole number with four-digit precision; zero is allowed. | Change in cost | |
| Depreciation factors | Each factor must be finite and between -999 and 999 inclusive. Ordinary Year rules cannot use both factors together. A factor sets the rate to 0, starting year to 1 and ending year to blank; show these effects and resolve conflicting input. Omitted factors use Defaulting Rules and do not trigger this check. | Supplied factors | resolve_bonus_fsm_contract |
| Additional information | Validate rule and rate values separately against their current flexfield definitions, required segments and value sets. | Create/package validation; comparisons with supplied values | resolve_bonus_dff_segments |

## Rate Units

Business rates are percentages: both 10 and 10% mean 10%. Divide by 100 once
when preparing the FSM rate value; 10% becomes 0.1 and 0.1% becomes 0.001.
Use exact decimal arithmetic without rounding. Retain the original input and
show the percentage in the business preview.

An explicitly supplied raw/stored value is already in FSM units: raw 0.1 stays
0.1 and displays as 10%. Exported rates and rates in supplied CSV/ZIP files are
also stored values; never divide them again or rewrite an immutable package.
Validate Year stored values against -1 through 1. Report invalid values in
their stated units; do not silently convert an invalid raw value into a valid
percentage. Compare exported rates with the expected stored values.

## Input Conversation

Use the Definition Proposal Preview in Defaulting Rules for every new rule,
including incomplete requests. Explain invalid values first, then ask one
combined question for the missing or conflicting business inputs. Reuse earlier
answers. Do not ask customers for internal identifiers or technical metadata.

After DFF discovery, ask for all missing required additional-information values
in one question, using the resolved business labels. Identify the rule and,
for rate fields, the year/period range. Do not ask for optional blank fields.
Accept values supplied with the original request or in a reply. Apply a common
rate-field value to multiple rows only when the customer explicitly gives that
scope; otherwise retain separate values for each range. An ambiguous label or
scope needs clarification, not a guessed assignment.

Return input pending while awaiting values, preserving the rule, set, schedule,
supplied DFF values and completed reference evidence. On reply, re-enter input
validation with the merged request, then revalidate the affected DFF values
against the retained current definitions. Follow Reference Lookups for export
reuse. A reply is input, not import approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BONUS.VALIDATE_INPUT | decision | 10 | validate_input | valid->BONUS.RESOLVE_REFERENCES;out_of_scope->BONUS.HANDLE_ISSUES;missing_required_input->BONUS.REQUEST_INPUT;invalid->BONUS.HANDLE_ISSUES | none | stop | Apply Creation Scope before any lookup, then Required Groups and Field Validation; use the Definition Proposal Preview from Defaulting Rules. |
| BONUS.REQUEST_INPUT | step | 25 | evaluate_result | requested->BONUS.INPUT_PENDING | BONUS.VALIDATE_INPUT | stop | Apply Input Conversation and render Definition Proposal Preview, including discovered additional fields. Request only missing or conflicting business inputs and return without further lookup or package work. Preserve completed checks when reached after reference discovery. |
