# Reference Lookup Rules

Use only lookup routes declared by the active workflow. Resolve references against the selected target environment through the shared clients. Do not use direct database queries or infer routes from export or extract names.

## Tax Regime

When a regime is supplied or required, use the authorized shared BOSS client to resolve an exact code match. Require one unambiguous result; retain only the fields needed for validation. Skip when optional and absent. Stop on missing, duplicate, malformed, or unavailable results.

## Ledger and Chart of Accounts

When a ledger is supplied or required, resolve its exact name or source ID using the authorized shared Fusion REST client. Require one exact target result and retain its returned ledger identity and chart reference as evidence; do not derive target identifiers from names. For the current FSM import contract, serialize the returned target ledger name into the root `Name` field, which the loader consumes as a Ledger BO reference. Keep the factor-set display name in `DetFactorTemplName`. Never copy the set code or display name into generic `Name`. Confirm these field semantics in the selected task export before preview. Serialize a chart value only when the current import metadata exposes a declared chart field. Stop if a supplied or required ledger is missing, ambiguous, or cannot be represented through the confirmed mapping.

## Determining Factor Class

Resolve the supplied class code or meaning against the complete active standard lookup for determining factor classes. Compare after trimming and case normalization; require one exact active match and use its canonical code. If no exact match exists, suggest candidates only from the complete active response and require the user's confirmation. Stop on incomplete, missing, or ambiguous results.

## Determining Factor Name

After resolving the class, query the workflow-authorized class-filtered determining-factor LOV through the shared BOSS client. Match the supplied name or code against the returned display name and code. Serialize only the canonical code returned by that LOV.

If exact matching fails, suggest candidates only from the complete result set for that class. Show the candidate name, code, and match basis, then wait for user confirmation. Never infer a code, search another class, or use a crosswalk. Stop if the response fields differ, pagination is incomplete, results are ambiguous, or the code is null.

Confirm access, field mapping, and pagination for the selected environment before interpreting absence or generating suggestions. Keep candidate-specific values and lookup evidence with the candidate artifact, not in this reusable guidance.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| TDFS.LEDGER_LOOKUP | step | 2 | reference_lookup | exact_ledger_and_chart_found->TDFS.TAX_REGIME_LOOKUP;missing_ambiguous_or_no_chart->TDFS.BLOCKED;ledger_not_required->TDFS.TAX_REGIME_LOOKUP | TDFS.INPUT | stop | Resolve a supplied or required ledger to one target ledger. For this import contract, serialize the returned target ledger name in root `Name`; block if required mapping is missing or unclear. |
| TDFS.TAX_REGIME_LOOKUP | step | 3 | reference_lookup | exact_regime_found->TDFS.FACTOR_EVIDENCE;regime_not_supplied->TDFS.FACTOR_EVIDENCE;missing_mismatched_or_ambiguous->TDFS.BLOCKED | TDFS.LEDGER_LOOKUP | stop | If `TaxRegimeCode` is supplied, verify one exact target match; skip only when regime is optional and absent. |
| TDFS.CLASS_AND_FACTOR_LOOKUP | step | 5 | reference_lookup | exact_match->TDFS.CSV_RELATIONSHIPS;suggestion_requires_customer_confirmation->TDFS.RETURN_MAPPING_CONFIRMATION_REQUIRED;unverified_incomplete_or_ambiguous->TDFS.BLOCKED | TDFS.FACTOR_EVIDENCE | stop | Resolve the active class and factor within its complete target LOV; use a suggestion only after customer confirmation. |
