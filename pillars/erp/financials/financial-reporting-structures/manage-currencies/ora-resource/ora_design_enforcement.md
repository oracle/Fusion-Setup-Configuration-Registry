# Manage Currencies design enforcement

Sources: supplied prompt and Oracle references in ../SKILL.md#oracle-sources-and-evidence-limits.
Only this file owns cross-field business rules and identity decision policy.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CUR.DESIGN | step | 50 | design_enforcement | passed->CUR.DONE;blocked->CUR.RETURN_ISSUES | CUR.DEPENDENCIES | stop | Applicable reference and import-contract evidence available |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Consistent business choices | Check dates, precision, independent flags and derivation |
| 2 | Identity disposition | Apply conflict/no-op/create/update policy to batch and verified target results |
| 3 | Preparation readiness | Preserve format and audit boundaries; report all unresolved choices/contracts |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Both active dates supplied | Error | | EndDateActive precedes StartDateActive | Ask for corrected date range; optional dates need no invented boundary | No automatic change |
| Both precisions supplied/resolved | Error | | ExtendedPrecision less than Precision, including defaulted 5 | Omitted ExtendedPrecision defaults to 5; preserve user-specified valid values. Block CSV generation and ask for a compatible ExtendedPrecision if default or supplied value is below Precision; never increase automatically. Explicit blank stays optional; zero is valid | Apply 5 only when omitted; other changes require user input |
| CurrencyFlag and IsoFlag resolved | Error | | CurrencyFlag is not Y, or IsoFlag is not Y/N | Currency-only scope; apply independent ISO default Y or explicit non-ISO/N; reject statistical requests | Apply declared defaults; never convert a statistical request |
| DeriveType blank | Error | | Derivation factor/effective date supplied without a relationship | Ordinary currency leaves derivation settings blank; ask about inconsistent supplied values | Explicit correction only |
| DeriveType EURO | Error | verify_currency_fsm_contract | DeriveFactor populated or target constraints unresolved | Euro currency has no factor; do not manufacture derivation data | Explicit correction only |
| DeriveType EMU explicitly supplied | Error | verify_currency_fsm_contract | Supplied relationship cannot be validated against current task requirements | Derivation fields are optional and blank by default; an explicit EMU relationship still requires a supported consistent contract; do not demand derivation input for ordinary currency creation | No inferred relationship values |
| Batch or target identity check | Error | check_currency_identity_conflicts | Conflicting CurrencyCode or Name, batch duplicate, failed/partial paging or all-rows finder unavailable | Compare code and name independently. No-op requires equivalent supplied values; use separately authorized FSM data only for comparison fields absent from LOV. No match requires both complete query streams | Never silent update or active-only absence |
| Explicit update | Error | verify_currency_fsm_contract | Preservation and omitted-versus-explicit-clear behavior unverified | Retain unspecified values; block update until supported behavior established | No silent clear |
| Prepared FSM artifact | Error | verify_currency_fsm_contract | Copied baseline records/audit values, altered metadata/header/member set, invalid defaults, or missing applicable business checks | Use a compatible same-target template/spec baseline and the declared preparation policy. All 22 columns remain; audit and omitted optionals blank; ordinary create needs no extra audit metadata service or trial import | Only declared preparation defaults and blanks; never fabricate live verification |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| check_currency_identity_conflicts | Every identity disposition | Independent code/name results from currenciesLOV all-rows finder, complete paging, language and supplied-field comparison evidence | ora_reference_lookups.md |
| verify_currency_fsm_contract | Before handoff; conditional derivation/update rules when applicable | Native same-task template/package checks and declared create/default/blank policy; separate evidence for updates and special derivation | ora_reference_lookups.md |
