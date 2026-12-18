# Formula import preparation contract

## Supported operation boundaries

Use ordinary transaction-tax formulas only after selecting RegimeTypeFlag=I
and then resolving TAXABLE_BASIS or TAX_CALCULATION. Withholding (W) is a
separate disposition, including W taxable-basis rows and compounding groups.
Do not silently narrow requested W scope. Require a confirmed W contract when
it is requested; ordinary lookup membership is not its validity test.

A code-clean source review is not a candidate approval. Keep the complete
original export, its bound environment/process receipt and hash. A prepared
candidate contains selected formula headers, exactly their linked detail and
translation rows, and no unrequested related data. Retain every native member,
header, XML type and metadata file. Native metadata inside a derived candidate
is retained packaging metadata; it is not a new completed-export receipt.

## Provenance correction

USER_DEFIEND is absent from the verified ordinary record lookup; USER_DEFINED
is present. This is a proposed correction, not a global alias or a mandatory
Oracle default. Obtain consent naming RecordTypeCode, old/new values and exact
selected records. Bind the local receipt to the original export SHA-256 and
scope=local_candidate_only. A changed source invalidates consent. Use the
specialized correction builder; do not edit the source export in place.

The builder changes only selected ordinary header RecordTypeCode cells,
preserves the six parent keys and every other header value, retains selected
children unchanged, and excludes unrelated rows. A calculation header with no
compounding detail is blocked, even when it exists in the complete source export. Revalidate the result and
show any additional finding. This does not approve a live target update.
Never apply the Regime/Tax/Status forced USER_DEFINED policy to formula rows:
that parent policy explicitly belongs to those other three tasks.

SUBSTRACT is the ordinary current lookup code for Subtract. Stored SUBTRACT
under W groups is classified as withholding evidence; it is never automatically
converted. Other unknown ordinary codes remain blockers for the selected row.

## Identity and update evidence

For an existing, same-target GCO provenance-only correction, use the original
completed export receipt, exact selected tuple/category, unchanged GCO owner
carriers and a value-level diff as identity evidence. No new owner is being
resolved or remapped. Require the same environment and an unchanged complete
baseline. A source from another target, changed owner, BU/LE scope or a changed
regime/tax needs the parent workflow's target identity receipts instead.

An existing exported calculation row may have a blank regime. Preserve it in
the baseline, but do not consider a compound-bearing import ready while it is
blank. The later native import observation below establishes a header-level
regime requirement independent of the child compounding regime. Similarly,
preserve existing enabled state, historical dates, flags and translations.
No create defaults run on this path. This preserves business values but does
not exempt an existing row from current importer validation: every imported
TAX_CALCULATION header requires linked compounding details. Without them, stop
and obtain the intended compounding tax/regime and rule. Never add arbitrary
children solely to make a provenance correction pass.

For general updates, require an explicit supported change set and complete
baseline; protect the six linkage fields. Identity changes, field clearing,
child deletion and general provenance rewriting are outside this verified
preparation path. Oracle's [26D FSM merge rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html)
explain native record merge and omission behavior but do not publish a full
formula-specific mutable-field list. Do not claim that list was verified.

The [27 November native source review](native-update-source-review.md) establishes
the ordinary importer's header lookup inputs and its new-ID branch when no
match is found. These inputs differ from the exported child-linkage carriers;
do not call an identity change a rename or assume the old header AltKey is used.
This source evidence does not resolve delegated blank/null handling, enable
child deletion, or prove equivalence to the selected target build.

## Narrow modifier-update acceptance test

### Lifecycle scope decision — 27 November 2026

Per the user's workflow policy, retire tax formula setup by end-dating rather
than deleting it. Clear/delete operation contracts are not required for skill
readiness. Do not prepare deletion, child removal or blank/null clearing as a
retirement candidate. The previous combined clear/delete/identity acceptance
case is superseded by an end-date lifecycle test; identity reassignment is also
outside that test and remains outside the verified update mapping.

For the replacement test, select one custom existing formula, preserve its
identity, flags, compounding and translations, and explicitly change only
`EffectiveTo`. Require a supported date-update mapping, a complete current
baseline and a valid end date on or after its start date within applicable
parent effectivity. Present the exact date and immutable candidate in the
Data Loader preview. After an approved load succeeds, verify the saved end date
and preserved settings through the declared read route. Use the separate
[controlled end-date mapping](end-date-update.md) and its dedicated builder;
the modifier-only builder remains unchanged. The controlled custom ordinary
GCO generic Line Amount test passed native import and the same-record API
end-date/selected-setting checks on 27 November 2026. Other date-update scopes
and reopening/revising an existing end date remain uncertified.

### Modifier-only mapping

For an explicitly requested custom USER_DEFINED ordinary GCO Line Amount update test, use
`scripts/build_modifier_update.py` to prepare only `BaseRateModifier`. This is
an offline candidate-preparation mapping, not certified general update support.

Require a completed current same-target native baseline and current template.
Bind the intent to the baseline SHA-256, exact six-column header identity,
expected current modifier, explicit new finite numeric modifier, task code and
`scope=local_candidate_only`. The builder rejects a stale before value,
ambiguous identity, seeded records, no-op, clearing, other fields, other owners, withholding,
and other basis/category combinations. Zero and negative modifiers are values,
not missing inputs. Every other selected header cell, child and translation is
preserved; unrelated source rows are omitted from the candidate without any
claim that omission deletes target records. Original sources are unchanged.

Use `--dry-run` first, then publish a new candidate without overwriting existing
files. Revalidate target identities, effectivity, codes, access and native
package before Data Loader. Obtain that session's own immutable approval;
a local intent file is not load approval. Only native import results and
independent saved-field readback can pass the live update case. Do not extend
this mapping to clearing, child deletion or identity changes.

## Create defaults and optional controls

Before a regime-scoped create, require the fresh, complete
[API duplicate check](api-duplicate-check.md). A browser search or a populated
setup export does not satisfy this create gate. Preserve the native template;
derive new rows from supported source mapping and confirmed dependencies.

Require explicit owner, code/name, business start date, formula category,
enabled intent and source-backed provenance. Resolve active codes through the
task's declared lookups. The applicable LINE_AMOUNT and ADD defaults and mapped
false flags are explicit FSCR preparation rules, not omitted-cell importer
behavior. Optional end date/modifier remain blank when omitted. An unobserved
optional control may remain blank only when native import requiredness also
permits it (see the special-adjustment exception below); its lack
of a default does not authorize inventing one. Packing charge false mapping,
disabled feature controls and new feature combinations require evidence only
when the requested operation uses them.

## Governed preview and verification

### Special-adjustment native flag requiredness

An ordinary GCO special-adjustment taxable-basis create failed on 2026-11-26
with JBO-27014 for seven blank header attributes: CashDiscountApplFlag,
VolumeDiscountApplFlag, TradingDiscountApplFlag, TransportChargeApplFlag,
TransferChargeApplFlag, InsuranceChargeApplFlag and OtherChargeApplFlag.
The complete direct exact-regime read subsequently found no matching formula.
These are native import requirements even if corresponding UI controls are
hidden; UI applicability does not make import attributes optional.

For I / TAXABLE_BASIS / LINE_AMOUNT_WITH_ADJUSTMENT imports, require explicit
Y/N on all seven before preview, using the source reviewer's pure
`invalid_special_adjustment_flags` helper on captured rows. Preserve supported
explicit Y/N and update baselines. This evidence does not establish defaults,
other basis/withholding requiredness, or a successful special-adjustment create.
For a scoped no-discount/no-charge correction, select N explicitly and record
the seven changes, original/candidate hashes and local-correction authority.
Keep all other members byte-identical and obtain a fresh Data Loader preview
and subsequent approval; never retry the failed package automatically.

### Submission boundary

Before Data Loader starts, refresh the project's local task-context artifacts
through the project initializer if they predate this task skill. Preserve the
active Run Book binding; a local refresh does not update Oracle's Run Book.
Verify exact task code, selected environment and native package identity.

Pass the immutable candidate to core.data-loader in its persistent FSM session.
Evaluate captured native sources against these rules without reopening files.
Return actual rule results; never mark unperformed privilege/dependency checks
as passed. Complete the normal core validation and immutable preview. Local
correction consent is not the later session-bound import approval.

Use the target's role evidence for View/Create/Update Taxable Basis Formula or
Tax Calculation Formula as applicable, plus the selected core loader's upload
and initiation rights. Oracle's [26D security reference](https://docs.oracle.com/en/cloud/saas/financials/26d/oaahm/Financial_Application_Administrator_job_roles.html)
identifies these functional privileges and Tax Rules Import/Export services;
it does not prove that the current account holds them. Do not invent privilege
codes or infer import authority from successful export/UI access.

After an approved import, use core status/error handling and the [direct-record verification procedure](direct-verification.md) on a verification request. Use a complete confirmed API read contract or the declared assisted UI inspection to compare the exact saved identity, fields, linked children and dates. A routine post-load check does not authorize or require a new data export. Export snapshots remain available only when separately requested and approved; the candidate's retained metadata is never saved-state evidence. Keep the method, inspected fields and any gaps explicit.

## Live acceptance boundary

A native import on 2026-11-25 processed six selected ordinary headers and
reported one calculation row error, ZX_FORMULA_COMPND_DET. The other five had
no reported row error at that stage; target readback determines actual saved
values. The local reviewer and preparation graph now block calculation headers
without compounding details. This is observed importer validation, not a
required-field inference from an empty child template or unsaved UI.

The observed failing calculation row was enabled. The preparation guard
conservatively requires details for every imported ordinary calculation header;
an exemption for inactive rows has not been tested and is not assumed.

Target readback for that run verified five taxable-basis provenance corrections
and confirmed that the failed calculation header retained its original value.
Other selected business fields and all twelve selected translations were
unchanged. This verifies the ordinary GCO taxable-basis provenance-only update
path; it does not certify calculation imports, creates or arbitrary updates.

## Formula header regime with compounding details

A later native calculation-formula update containing a compounding child was
rejected with ZX_FORMULA_TAX_REGIME_REQUIRED: Enter a tax regime code when there
are formula compounding details. Its child CompoundingTaxRegimeCode was present,
but the header TaxRegimeCode was blank. The earlier guidance to preserve a blank
legacy calculation header does not exempt a compound-bearing import from this
validation. The preparation guard now requires a header regime whenever an
ordinary candidate carries compounding details; the observed failing case was
an enabled calculation update.

Do not fill the header regime merely because it equals the chosen compounding
regime. The header field changes formula scope and belongs to the protected
six-column parent tuple. A safe correction needs explicit scope intent, supported
create/update matching semantics and synchronized header/child/translation keys.
Without that contract, stop rather than creating a new regime-scoped identity or
silently replacing the existing generic formula. A prior preview or compound-row
approval does not authorize that identity change.
