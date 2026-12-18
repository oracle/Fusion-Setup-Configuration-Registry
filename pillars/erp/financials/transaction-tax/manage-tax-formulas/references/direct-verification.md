> **BOSS execution route:** Use the [existing common-core client procedure](../../references/boss-read-workflow.md). Metadata interpretation and complete paging are assisted steps over existing public client functions; no batch/contract CLI mode or additional core helper is required.

# Direct formula verification

Use this procedure for an explicitly requested post-load check or exact formula
read. It reads existing records; it never creates an export job or retries a
load. Keep Data Loader completion and saved-record correctness separate.

## Completion handoff and result

Return the core Data Loader initiation response immediately after submission;
do not start automatic status polling. When a later requested status check finds
terminal import success, run this readback procedure in the same turn before
publishing the test result. Do not stop at "PARTIAL; verification pending" when
the declared read route can run. Verify every accessible requested assertion
even if another assertion lacks a read capability.

Persist `import_status` separately from `verification_status`. Set verification
to `PASS` only when every applicable requested assertion was independently read
and matches, `FAIL` for a confirmed mismatch, or `BLOCKED` when a specific required
assertion cannot be read. Retain passed assertions and name each blocker; a
verification blocker does not change a successful import into a failed load.
Update `noship/tests` with the observed result, without rewriting historical run
snapshots. Neither native success nor candidate contents replace saved evidence.

## Route selection

1. Resolve the active project, selected environment, expected formula identities,
   immutable candidate, and requested assertions. Reuse its confirmed Data Loader
   result when available. A request ID is correlation, not a formula identity.
2. For an API route, use the shared BOSS client and its live assisted instance-metadata
   procedure. Oracle 26D [Access Metadata](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html)
   documents module/resource discovery. 26D was the latest accessible release
   checked on 2026-11-26; the 27A topic was inaccessible.
3. Determine the applicable business controls from category, ordinary/withholding
   context, basis and feature before selecting assertions. The Tax Setup module advertises `taxFormulasView`,
   `taxFormulaCompoundingDetailsView`, and `taxFormulaTranslationsView`. Resource
   presence alone is insufficient. Require an advertised exact identity filter,
   owner, formula category, basis, dates, and complete parent-linked compounding
   operation/enforcement fields where applicable to the requested assertions. Paginate fully.
   Resolve deployment/locale from metadata; never hard-code them.
4. The inspected projections on 2026-11-26 omit required owner/basis/compounding
   controls and a searchable formula code/child-parent key. The standard FSCM
   resource inventory advertised no matching formula resource. These contracts
   cannot certify the full record. Do not scan broad collections, invent filters,
   query an unadvertised base object, or turn API incompleteness into a PASS.
5. Default to the same shared API contract workflow as other Transaction Tax
   tasks. When a required owner/basis/child projection or exact filter is absent,
   record a field-read-capability gap and stop the affected assertion. Do not
   automatically open a browser, request UI sign-in, or use UI inspection as a
   fallback. The assisted procedure below requires explicit user selection;
   existing attributed UI results remain historical evidence, not an API PASS.
   Data export is optional only when separately requested; do not propose or
   create an export as the default post-load verification path.

## Collection projections versus base components

### Reuse an existing approved baseline when available

Before leaving a field unverified, inspect an already approved, completed,
same-target setup baseline retained in the current project. Reuse it as
supplementary saved-state evidence for a uniquely matched selected formula;
verify its process/origin binding, completion, schema, full header/child linkage,
and observation time. Compare the immutable approved candidate's selected values
and retain the current API identity/lifecycle cross-check. State which fields
come from the snapshot rather than claiming new API projections. A known later
change to the selected record requires reconciliation of the affected values.

This does not start or authorize an export, establish create-duplicate absence,
or turn an absent snapshot row into target absence. An export that omits the
selected seeded formulas cannot prove their owners. On 27 November 2026 the
approved end-date update baseline resolved the custom Quantity and withholding
basis/owner/empty-compounding assertions. Seeded-owner assertions remained
unread, and the user subsequently excluded STANDARD_TC/PRORATED_TC owner
verification from creation readiness. Keep source timestamps and unsupported
scopes explicit without restoring that excluded prerequisite.

Validate fields and filters against the advertised GET collection's
`items.items` schema after resolving local references, not against every shared
component in its OpenAPI document. On 2026-11-27 the compounding document's
base `TaxFormulaCompoundingDetail_item-fields` included a searchable
`taxFormula` relationship, but `taxFormulaCompoundingDetailsView` projected
only the detail ID, compounded Tax and regime. The shared client correctly
rejected `taxFormula.id` before querying child data. That base relationship
alone is not a supported linked-read contract. Likewise, neither the current
formula item projection nor its base fields expose formula owner or basis.

To verify an empty compounding region by API, require a currently advertised
exact parent binding and complete successful pagination with zero linked rows.
A metadata rejection, failed read, unlinked collection or empty source file
does not establish an empty saved region. Preserve confirmed header/flag/date
assertions and report the missing projections as capability findings.

## Assisted UI procedure

Use only when explicitly selected by the user. An API-only verification request
does not select this alternative.

Use the user's authenticated Fusion browser session on the exact selected origin.
Authentication, if needed, belongs to the shared OAuth/onboarding workflow.

1. Open the existing Fusion tab, confirm its origin, and navigate through the
   visible application to Setup and Maintenance → Financials → Transaction Tax
   → Manage Tax Formulas. Use observed navigation/labels; do not guess deep links.
2. Select Transaction Tax and the required formula category. Search by the exact
   formula code, resetting prior search criteria. Match configuration owner and
   any requested regime/tax context. Require exactly one matching record; a
   truncated, filtered, or ambiguous result is not proof of absence or identity.
3. Open the matching existing record for inspection. Read the code, displayed
   category, name, configuration owner, basis type, regime, tax, enabled state,
   start date and end date. Record blank dates explicitly as null. Interpret the
   visible date using the displayed application format, not the host locale.
4. Inspect the complete compounding region. Record every row's referenced regime,
   tax, applicable rule and enforcement state, or record an explicitly empty region. Scroll
   or paginate it to completion. An unavailable region is not an empty list.
5. Where supplied, also inspect modifier/discount/charge controls and translations.
   Report uninspected fields as unverified; do not copy expected values into the
   observation or claim a transaction calculation test.
6. Leave with Cancel/Done/Back without changing or saving the record. Search input
   is permitted; creating, editing, enabling or deleting a formula is not.
7. Persist an attributed observation under the selected project's artifacts:
   origin, UI route, observation time, inspected sections/completeness, and the
   actual displayed values for each exact formula. Attach safe screenshots or
   observed field text where available. Never include credentials or tokens.

### Compounding rule applicability

For ordinary transaction-tax `TAXABLE_BASIS / PRIOR_TAX`, the basis is the
referenced prior tax amount. `ADD` is not a separate configurable business rule
on the evidenced ordinary Prior Tax page. Verify the basis, scoped formula,
complete referenced taxes, enforcement, enabled state and dates. Do not require
an Add dropdown or a raw-code read as an additional business-setting gate.

This conclusion combines Oracle's
[26D Prior Tax example](https://docs.oracle.com/en/cloud/saas/financials/26d/faitx/examples-of-taxable-basis-tax-formula.html)
with the [26D Derived Factor procedure](https://docs.oracle.com/en/cloud/saas/financials/26d/faufa/use-the-derived-factor-formula-for-complex-inclusive-taxes.html),
which enables the selectable Compounding Rule column for the distinct
`Line amount with special rate factor and base adjustment` basis, and the
2026-11-26 same-target read-only UI evidence. The latter showed only regime,
tax and enforcement, with an empty Hidden Columns list in Manage Columns.
This is an applicability assessment of the business control; neither the
documentation nor UI proves a raw stored code or that the importer ignores it.
26D was the latest accessible topic checked; the 27A equivalent was inaccessible.

Keep the candidate's native `CompoundingTypeCode=ADD` unchanged. Its presence
does not make it a mandatory business input or prove its persisted value. Do
not add/default ADD to ordinary Prior Tax merely because the template has that
column. The existing calculation-create ADD default is a different context.
Withholding, tax calculation, the special adjustment basis and other feature
contexts retain their own rule applicability and required observations.

The offline comparator defaults to `--verification-scope business_setup`. Its
narrow exclusion covers an ordinary GCO Prior Tax formula with one referenced
tax, matching observed category/basis, native ADD, and attributed evidence that
the independent rule control is not exposed. Record that UI fact with
`compounding_operation_control_exposed: false` and
`compounding_operation_control_evidence` containing the actual column evidence.
It reports the operation as `not_applicable` to this scope and the stored value
as `not_observed`; it never fabricates an observed ADD. Missing evidence, other
codes/contexts, and observed contradictions do not receive this exclusion.

Use `--verification-scope selected_stored_values` when the request explicitly
requires the selected raw comparison fields. A raw `CompoundingTypeCode=ADD`
assertion still needs a same-target saved-record read that exposes the actual
operation and links its child to the formula. This scope compares the helper's
selected fields; it does not inspect every native CSV column. A display meaning
requires a same-target lookup receipt mapping it to the raw code.

If an applicable business control or explicitly requested raw field is missing, report a
`catalog_or_metadata_mismatch` at the field-read-capability stage, with the
missing attribute, confirmed surfaces, and required supported read contract.
Keep the previous successful field checks and import completion intact. A
missing applicable read capability blocks that scope's verification; it does not prove an
import failure or invalidate unrelated supported create paths. A renewed
browser session addresses authentication only and is not itself a remedy for
a projection that omits the field. Do not export, recreate, reimport, change
the formula category or save a record to manufacture verification evidence.

Use `scripts/compare_formula_observations.py` to compare a native expected
candidate with these attributed observations. It makes no Fusion calls. Its
output identifies verified, mismatched and incomplete records. The UI performer
is responsible for truthful observation; JSON or a local comparison alone does
not prove that a live record was read. Keep that limitation in the report.

An ordinary successful create check verifies exact saved identity and values.
It does not certify updates, other basis choices, other owners, special features,
or actual tax-calculation behavior.


## Requested modifier and option readback

When the requested assertions include the modifier or charge/discount options,
run the comparator with `--include-options`. Record the actually observed
modifier as `base_rate_modifier` and mapped flag observations as an `options`
object keyed by native CSV field name, using JSON booleans. The comparator
checks every explicitly populated mapped flag and the supplied modifier;
missing observations remain unverified. It compares finite numeric modifiers
by value and preserves explicit false. Blank native optional cells do not
become false or zero. Do not map a hidden control from a similarly named
visible control or infer a saved value from the candidate.

In particular, `VolumeDiscountApplFlag` and `TransferChargeApplFlag` are not
proven by the observed freight, commercial-discount or cash-discount controls.
Their absence from a page does not establish nonapplicability or a stored N.
The default comparator scope remains selected core fields; use the options
switch for a modifier/flag acceptance case and retain any partial outcome.

### API enrichment for saved options

The `taxFormulasView` resource metadata exposes these read-only mappings:

| Native field | Advertised API field | Type |
|---|---|---|
| VolumeDiscountApplFlag | applyVolumeDiscountFlag | boolean |
| TransferChargeApplFlag | applyTransferChargesFlag | boolean |
| BaseRateModifier | baseRateModifier | decimal string, nullable |

The earlier absence of these controls from the inspected UI does not imply
absence from the API. Reconfirm the fields using the shared BOSS live contract
resolver. Resolve the parent regime first, then read all pages using only exact
`taxRegime.id` equality, as in the create duplicate contract. Compare formula
codes locally across all owners and require exactly one match. Match regime,
category, enabled state and dates against the immutable candidate; retain the
metadata hash, timestamp and complete-pagination receipt. Do not add Tax or
category filters that could hide a same-code record.

Use `scripts/check_formula_saved_options.py::assess_saved_options` for the
selected option comparison. The collector consumes unrelated rows in memory
and preserves only match/count and contract evidence. This helper performs no
HTTP and cannot authenticate a receipt. It neither resolves owner nor infers it
from the associated Tax. Preserve the attributed direct UI owner/basis/child
checks separately and state each method and observation time when combining
assertions. If identity cannot be joined unambiguously, the overall formula
verification remains incomplete even if option values match. This read does
not establish general updates, generic/blank-regime duplicates, or withholding.

### Bound exact-ID enrichment for a blank-regime update

For an ordinary GCO formula whose regime and tax are both explicitly blank,
the exact-regime enrichment above does not apply. A complete same-target update
baseline and a unique exact-code assisted UI observation can instead establish
a narrow saved-option read through `taxFormulasView`:

1. Reconfirm the live resource contract: searchable `timeCreated` and `id`,
   plus code, name, category, dates, enabled flag, regime/tax associations and
   requested option projections. Retain its structural receipt.
2. Use the selected baseline's full `CreationDate` as an exact locator, never a
   date window or type-wide query. BOSS requires a zone-qualified timestamp
   literal; the zone-less native rendering is not accepted by the observed
   service. Require same-target evidence for its UTC mapping, retain the raw
   source timestamp, and record any locator interpretation. Do not enumerate
   time zones, round timestamps or widen the search after an empty or ambiguous
   result. An API error or no match does not establish absence.
3. Resolve the GET through the existing common-core BOSS client with assisted metadata interpretation, with
   equality on **only** mapped `created: timeCreated`, complete pagination and
   no extra business filters. Compare the returned exact code, name, category,
   dates, enabled state, explicit null regime/tax and creation time against
   the selected baseline/candidate and the attributed unique UI record. Require
   exactly one matching ID. The timestamp is a locator, not a business key or
   configuration-owner assertion.
4. Reconfirm that ID using another metadata-resolved GET with equality on
   **only** mapped `formula_id: id`. Require exactly one row, complete pagination,
   the same identity/lifecycle/creation time and explicit null associations.
   Missing association fields are unverified; an explicit null object may map
   its nested ID/code to null. Never copy the ID from another environment.
5. Use `assess_saved_options(..., identity_mode='bound_exact_id')` with the
   attributed identity binding and both live receipts. This checks the exact-ID
   shape and option values without claiming owner/basis/children are projected.
   Join it to the separately attributed UI observation, retaining each method
   and timestamp, then run the comparator with `--include-options`.

This route was verified for a modifier-only Line Amount update on 2026-11-26:
one exact creation-time match followed by one exact-ID match, with both requested
flags returned as boolean false. The source UTC mapping was corroborated by the
same-target original submission receipt and the returned creation time and full
selected identity. It is not create duplicate clearance, generic seeded-formula
reconciliation, an owner lookup, arbitrary mutable-field certification, or a
transaction calculation test. No shared null-filter support or broad scan is
introduced. Keep inaccessible/unrequested native fields explicit.

### Seeded-source reconciliation with tentative ID locators

For read-only reconciliation of explicitly selected seeded source rows, a source
formula ID may be tried as a tentative locator through the same metadata-resolved
`taxFormulasView` contract, using equality only on searchable `id`. It is not
assumed portable and must never be copied into an import as a resolved identity.
Complete pagination and compare the returned code, category, regime/tax and
lifecycle with the source. A wrong-code, absent, failed or ambiguous result is
unresolved, not proof of absence and never permission to create a replacement.

For an exact positive match, retain the returned target ID. Under the user's
current creation scope, reconciliation of STANDARD_TC and PRORATED_TC is limited
to their already-confirmed existing identities and exposed lifecycle/category.
Their owner assertions are excluded from creation acceptance and remain unread;
do not convert that exclusion into an owner PASS or a creation blocker. A future
explicit owner investigation may verify only supported observations and must
not silently switch to UI. Seeded STANDARD_TC and PRORATED_TC are existing
records to reconcile, never create candidates or replacement records; do not
update or end-date them in this workflow. Seeded classification alone is not
target owner evidence. This procedure reconciles existing
selected identities; it does not clear create duplicates across all owners,
authorize a seeded update, or extend the exact-regime create-absence contract.
