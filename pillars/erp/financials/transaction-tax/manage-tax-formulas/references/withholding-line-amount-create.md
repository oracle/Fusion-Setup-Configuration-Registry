# Source-backed withholding Line Amount create acceptance

This narrow preparation branch selects one existing same-target, user-defined
GCO withholding taxable-basis Line Amount row with no compounding and prepares
a distinct custom formula. It does not certify native create acceptance before
the approved test runs. Migrated groups, other categories/bases/owners,
withholding compounding, updates and transaction calculation remain separate.

Oracle's [26D withholding formula feature](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/reporting-only-taxes-and-calculation-formulas-in-withholding.html)
documents the Line Amount business basis. 26D was the latest accessible topic
checked on 2026-11-27; its 27A equivalent was inaccessible. Exact native mapping
in this branch comes from the selected target export and live parent/source
reads, not from an assumption that the deployed revision equals that release.

## Source and package checks

Use the existing completed native formula export and current target template.
Bind the source to its SHA-256 and select exactly one source code with
RegimeTypeFlag W, FormulaTypeCode TAXABLE_BASIS, TaxableBasisTypeCode LINE_AMOUNT,
GCO owner carriers, USER_DEFINED provenance and explicit native Y/N flags.
Require the source's exact parent tuple to have no detail rows. Do not reuse a
seeded or existing identity as a create candidate.

Run `scripts/review_withholding_candidate.py::review_withholding_candidate`.
It checks the native structure using the ordinary reviewer's package checks,
then evaluates W only under this separate source-bound contract; it never
changes W to I or treats ordinary W deferral as an import PASS. Bind an explicit
change set for new code/name/description and start/end dates. Preserve all
other business values, including modifier and explicit true/false values;
clear source audit/program attributes for a new record. Require one linked US
translation and no unrequested related rows. Preserve native metadata/member
shape and the untouched original export.

## Current target checks

Use the parent Transaction Tax shared BOSS live-contract workflow to resolve
the exact regime, Tax and GCO subscription. Require the actual regime type W,
matching owner/regime/tax and valid date intervals. Resolve the regime ID from
that read, never a source-carried ID.

Read all `taxFormulasView` pages with equality only on that exact regime ID,
using the formula code/regime fields in the API duplicate contract. Require a
positive exact source-code/type/scope/lifecycle match to establish that this
view covers the selected withholding source. The new code must have zero
matches across all returned owners. Missing source visibility, incomplete
pagination, wrong regime or any new-code match blocks this branch. Do not use
the ordinary-only absence helper by changing a W classification to I.

Refresh TAXABLE_BASIS, LINE_AMOUNT and USER_DEFINED in the existing declared
standard lookups. These exact values are source-backed for this selected W
shape; this does not extend ordinary code lists to withholding group codes.
No compounding operation lookup/default applies because there are no details.

## Preview and outcome

Use the retained core Data Loader FSM session and evaluate captured sources,
not reopened ZIPs. Current privilege evidence or a user-approved exception
must cover this new candidate; another formula's exception is not reusable.
Show the fresh helper preview before uploading and wait for later approval.

Native completion and saved-record verification are separate. Use current API
projections for independent fields; missing owner/basis/child readback stays
unverified. Do not automatically use UI or export, and do not mark the complete
case PASS from import success alone. No parent Tax default is reassigned by
creating this isolated formula.
