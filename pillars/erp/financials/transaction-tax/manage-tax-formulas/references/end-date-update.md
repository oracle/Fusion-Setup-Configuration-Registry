# Controlled custom-formula end-date acceptance test

Use `scripts/build_end_date_update.py` for an explicitly requested retirement
test of an existing custom ordinary GCO Line Amount taxable-basis formula with
no compounding details. It changes only `EffectiveTo` from blank to a nonblank
date. It does not reopen or revise an already end-dated formula, delete setup,
change identity, disable a record, or update any other field. This is a narrow
mapping. One controlled ordinary GCO generic Line Amount test completed native
acceptance and saved-date verification on 27 November 2026. Its exact scope,
candidate-specific privilege-evidence exception and API readback limits are
recorded in the [final test report](../../noship/tests/manage-tax-formulas/runs/20261127-end-date-final-verification/test_execution_20261127-end-date-final-verification.md).

## Source basis

Code reviewed on **FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64** on 27 November 2026
through the separately approved source browser. Target-build equivalence is
unproven. Relative root:
`fin/components/financialCommon/zx/configuration/rule/model/src/oracle/apps/financials/tax/configuration/rule/model/entity/`.

`TaxFormulaEO.xml:349–354` declares EffectiveTo as a DATE attribute outside the
observed header matching inputs. `TaxFormulaEOImpl.java:347–349` assigns it with
`setAttributeInternal`; `validateEffectiveTo` at 1392–1404 rejects a nonnull end
date before the start date. A separate system-date validator exists at
1411–1426, but its XML invocation is disabled by `OnCondition=false` at
`TaxFormulaEO.xml:1288–1294`; do not claim it is universally enforced. The
controlled test requires an explicit end date on or after its as-of date as
an FSCR test-preparation rule. The [native matching review](native-update-source-review.md)
shows EffectiveTo is not among the ordinary header lookup inputs. This is
preparation evidence, not proof of target acceptance or a general mutable-field
allowlist.

## Prepare and validate

Require the current target template and a completed same-target native baseline.
Bind the intent to its SHA-256, exact exported six-column selected header,
`field=EffectiveTo`, expected blank `before`, `after`, `as_of` and
`scope=local_candidate_only`. Dates must be real canonical `yyyy/MM/dd` values;
the end date must not precede the preserved start date or the explicit as-of.
The caller must verify that as-of is current for the target, with applicable
parent effectivity and overlap checks through the selected workflow. Do not
apply new parent scope to an existing generic formula.

The builder requires USER_DEFINED and the exact ordinary/GCO/Line Amount scope.
It preserves other selected header values, translations, native metadata and
empty compounding; it excludes unrelated rows without asserting deletion.
Source files are never modified. Run `--dry-run`, publish a separate candidate,
then validate current codes, exact target identity/baseline agreement, access,
package shape, dates and the selected project Run Book before core Data Loader.

Present the exact formula and proposed end date before entering the core preview.
The preview's approval is required before loading. Existing privilege exceptions
for other candidates do not transfer. Return the initiation result as core
requires; on a subsequent completion check, immediately verify the same saved
formula ID/code and EffectiveTo through the declared API, along with preserved
start, enabled state and accessible selected settings. Do not export for that
readback or infer a PASS from loader counts alone.
