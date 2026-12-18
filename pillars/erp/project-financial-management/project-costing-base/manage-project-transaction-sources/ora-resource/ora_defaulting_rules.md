# Defaulting Rules

Skill preparation defaults fill absent business inputs and a blank Archive
After Import choice in a mutable create draft before CSV construction and Core
source capture. They are disclosed proposals with user
override, not claims that Fusion defaults blank CSV cells. The user-approved
creation policy below adds two bounded raw-import dependencies and qualified
unchecked-field encoding; Fusion owns remaining eligibility and UI behavior.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Source Processing Set Size / BatchSize | 10000 as a preparation value | New user-defined source draft; business key absent | Never override a supplied integer, including zero. Validate metadata long shape; Fusion owns product bounds. Record default and permit override | verify_transaction_source_package |
| Document Import Raw Cost Amounts / CostedFlag | Business meaning Yes when commitment source or burdened-cost import is Yes; otherwise No, locale en | New document draft; raw business key absent | Never overwrite supplied raw. Resolve the proposal through current FND YES_NO and disclose the dependency; an explicit conflict is blocked by ora_design_enforcement.md | resolve_transaction_source_boolean_setting |
| Document Allow Duplicate Reference / AllowDuplicateRefFlag | Business meaning No, locale en | New document draft; business key absent | Preserve overrides; resolve proposal through current FND YES_NO and disclose it | resolve_transaction_source_boolean_setting |
| Document Import Burdened Cost Amounts / AllowBurdenFlag | Business meaning No, locale en | New document draft; business key absent; observed initial control disabled | Preserve overrides. Initial disabled state supplies no eligibility or reset rule; resolve through FND YES_NO | resolve_transaction_source_boolean_setting |
| Document Allow Override of Person Organization / AllowEmpOrgOverrideFlag | Business meaning No, locale en only for the qualified Supplier invoice commitment profile below; otherwise none | New document draft; business key absent and complete qualified prepared profile matches | Preserve every supplied value. Outside that profile leave absent for blank serialization; resolve each proposal or explicit choice through current FND YES_NO | resolve_transaction_source_boolean_setting |
| Document Revalidate During Import / RevalidateFlag | None | New document draft; business key absent; observed initial control disabled | Leave absent for blank native serialization; preserve and resolve explicit choices. Do not simulate UI enabling or event propagation | resolve_transaction_source_boolean_setting |
| Document Requires Expenditure Batch Approval / ExpBatchApprovalFlag | None | New document draft; business key absent | Leave absent for blank native serialization; preserve and resolve explicit choices. Fusion validates feature eligibility; no opt-in lookup gate or automatic enablement | resolve_transaction_source_boolean_setting |
| Document Allow Inactive or Suspended Assignments / AllowInactiveSuspAssgnFlag | Business meaning No, locale en | New document draft; business key absent | Preserve overrides; resolve through FND YES_NO. Earlier blank-to-N evidence is distinct from this explicit preparation proposal | resolve_transaction_source_boolean_setting |
| Document Accounted in Source Application / ImportCostAccFlag | Business meaning No, locale en | New document draft; business key absent | Preserve supplied accounting meaning and resolve through PJF_ACCT_IN_SRC_SYS, never Boolean conversion or static N. UI requiredness does not prove native mandatory constraint | resolve_transaction_source_accounting_choice |
| Document Create Raw Cost Journals / CostAccJournalFlag | Business meaning No, locale en | New document draft; business key absent | Preserve overrides; resolve through FND YES_NO without enabling another journal option | resolve_transaction_source_boolean_setting |
| Document Create Adjustment Journals / AdjustAccJournalFlag | Business meaning No, locale en | New document draft; business key absent; observed initial control disabled | Preserve overrides; resolve through FND YES_NO. No class/accounting-dependent reset or eligibility rule | resolve_transaction_source_boolean_setting |
| Document Commitment Source / CommitmentFlag | None; unchecked native representation is blank | New document draft; omitted choice or an explicit choice resolved to No | Omission stays blank. Resolve explicit No through current FND YES_NO, retain code N and business intent in evidence, then emit blank native_value. Explicit Yes emits Y and activates required type/raw rules; no guessed type or class | resolve_transaction_source_boolean_setting |
| Entry Allow Adjustments, Allow Reversals and Process Cross-Charge / AllowAdjustmentsFlag, AllowReversalFlag, CcProcessFlag | Business meaning No, locale en for each independent field | New entry draft; individual business key absent | Preserve each override independently; resolve each supported member/field through FND YES_NO. No class-dependent correction or combination check | resolve_transaction_source_boolean_setting |
| Entry Modify Unprocessed Transactions / ModifyInterfaceFlag | None; unchecked native representation is blank | New entry draft; omitted choice or an explicit choice resolved to No | Omission stays blank. Resolve explicit No, retain lookup_code N and emit blank native_value; explicit Yes emits Y. No class-dependent correction | resolve_transaction_source_boolean_setting |
| Archive After Import / PurgeableFlag | Business meaning No, locale en | The new document draft omits the field or supplies empty or whitespace-only text | Preserve explicit Yes and No. Flag a null or an unsupported choice for correction. Resolve through current FND YES_NO and disclose the applied default | resolve_transaction_source_boolean_setting |
| Reconcile with Source / TiebackToSource | Business meaning No, locale en only for the qualified Supplier invoice commitment profile below; otherwise none | New document draft; business key absent and complete qualified prepared profile matches | Preserve every supplied value. Outside that profile retain optional blank; resolve each proposal or explicit choice through current FND YES_NO | resolve_transaction_source_boolean_setting |
| Names, parent relationships, from date and expenditure class | None | Required identity, date or class absent | Obtain missing business input. Do not invent names, today's date or Usages; derive repeated parent-name columns from supplied hierarchy | resolve_transaction_source_input_codes |
| Commitment type | None | Business type absent | Commitment source Yes requires the business type under ora_input_validation.md. Otherwise retain optional blank. Never infer External or another type | resolve_transaction_source_commitment_type |
| Optional descriptions and to date | None | Business value absent | Retain headers and known blank representation. Preserve supplied text/date; Fusion validates date-range eligibility | verify_transaction_source_package |
| DFF native-column values | None | Optional AttributeCategory or Attribute1 through Attribute15 at any supported new-row level | Preserve supplied strings exactly, including explicit blanks. Omitted keys serialize blank with all headers retained; no guessed label/context mapping or skill default. Use the input contract; Fusion may derive configured saved values | verify_transaction_source_package |
| Native-only fields, extensions and translation members | No business preparation defaults | Not exposed by supported intake mapping | Preserve declared blank native-only/extension cells and heading-only translation members. No guessed meanings, hidden flag changes or authored extensions/translations | verify_transaction_source_package |
| Existing records or copy/setup-page event requests | None; operation unsupported | Update, clearing, copy or UI event simulation requested | Do not apply create defaults or simulate event-dependent resets | resolve_transaction_source_hierarchy |

## Provenance and Applicability

Fresh unsaved source, document and entry create forms were inspected read-only
on CPTCXCSQY, build 11.13.27.01.0, on 2026-10-31. The document form was opened
under a user-defined source. Source Processing Set Size initially displayed
10000. Listed document and entry controls initially displayed unchecked/No;
Accounted in Source Application initially displayed No. Revalidate During Import,
Import Burdened Cost Amounts and Create Adjustment Journals were initially
disabled. This qualifies only an initial preparation proposal, not eligibility,
an override reset or a recreation of UI events.

Saved UI/native comparison on 2026-10-31 found that omitted optional organization
override, commitment source, revalidation, batch approval and modify-unprocessed
settings can remain blank even though their controls display unchecked. Those
five fields therefore receive no unconditional absent-input preparation default.
Outside the qualified exception below, keep their keys absent and retain native headers with
blank cells; do not invent a No meaning, a lookup fallback or default provenance.
Explicit Yes/No still requires complete current lookup resolution. For
CommitmentFlag and ModifyInterfaceFlag only, resolved No now emits a blank
native cell under the 2026-11-01 requested UI-aligned encoding. Retain the
business meaning, lookup_code N and serialization blank_for_unchecked in
resolver evidence; never substitute lookup_code for native_value. All other
flags retain their existing resolved encoding. A blank Archive After Import
choice follows its preparation rule above. Other blank inputs and null inputs
follow their field rules. This does not establish a
universal importer blank default. The narrowly qualified commitment exception
below applies independently to organization override and Reconcile only.

Archive After Import and Reconcile with Source were not visible in the complete
fresh document form. Archive uses the documented FSCR preparation policy. Reconcile has only the
qualified saved-state proposal below. Import Accounted Cost When Project Periods
Are Closed remains unsupported: the fresh checked/unchecked Raw pair reopens
with distinct UI states but exports identical native document values. Both have
AcctDuringImport N. This observed export representation gap contradicts mapping
that field to this checkbox; it does not prove every possible importer capability.

### Qualified Supplier invoice commitment preparation

Run TXD1031090129 on CPTCXCSQY/build 11.13.27.01.0, 2026-10-31, saved two
matched pairs R0A/R1A and R0B/R1B. Each noncommitment document saved optional
organization override and Reconcile blank. Each Supplier invoice commitment
document saved both N. These were the only additional document differences
beyond CommitmentFlag and CommitmentType. Reopened UI confirms the disabled,
unchecked organization control; Reconcile remains hidden. Independent task export
300104806775412, SHA-256
00bb4ab3474582f05818b31b2a811a512626b141416254f7122972c663ce0409,
preserved all baseline rows across six members. This qualifies the complete
observed branch, not the internal UI event responsible or a universal default.

After initial preparation, recognize this profile using English business meanings:
Commitment Source Yes, type Supplier invoice, Import Raw Cost Amounts Yes,
Accounted in Source Application No, Import Burdened Costs No, Allow Duplicate
Reference No, Allow Inactive or Suspended Assignments No, both journal choices
No and explicit Archive After Import No; revalidation and batch approval absent.
Exactly one intended entry has class Supplier Invoices,
adjustments/reversals/cross-charge No, and modify-unprocessed absent. Names and supplied valid dates are business
identity, not fixed fixture restrictions. No other meaning, class, type or
processing combination is inferred from these observations. Supply the complete
intended document_entry_count to prepare_create_inputs when projecting a
hierarchy; the default of one describes its single-hierarchy interface. For a
multi-document collection, `prepare_create_hierarchy_inputs` rejects duplicate
child tuples and absent parents before it makes those projections. Counts above
one do not qualify these two proposals and do not prohibit supported
multiple-child creation. Mixed-child profiles remain unqualified.
This saved-state profile also covered blank DFF only. Any nonempty DFF input
at any projected level disables these two conditional proposals without
prohibiting DFF creation; explicit empty strings and omitted DFF keys retain
the blank profile. Preserve optional omissions instead of extending its evidence.

Only for that profile, propose No independently for absent AllowEmpOrgOverrideFlag
and absent TiebackToSource. Preserve explicit Yes/No, blank, null, Boolean, zero
and invalid input, retaining existing validation issues. The other target's
explicit value does not authorize replacement. Record profile, both pair
identities, run, environment/build, export hash and English meaning provenance;
resolve the proposal through the existing current YES_NO lookup. Never write N
as a fallback, correct another input, simulate an event or apply after Core
capture. Outside the profile, omissions remain absent/blank. Live skill import
and saved-state parity of these revised proposals remain pending the final
acceptance phase.

These observations establish skill preparation proposals for absent inputs,
not Oracle FSM defaults or proof of every combination. Recheck native schema
and destination applicability for a new package. Resolve each No proposal as an
English meaning using the declared locale-bound destination lookup; missing or
ambiguous current matches stop mapping. Resolve user meanings using their input
language and preserve user values.

## Draft Preparation and Capture Boundary

Use the task-local prepare_create_inputs helper only on a mutable draft before
Core captures its source. Absence means the business key is not supplied;
explicit blank, null, false, No or zero must not trigger replacement. Record
each default's business field, proposed value, provenance and language. Present
the resulting draft/defaults for business review before Core's existing exact
package approval preview; overrides must satisfy the declared creation policy.
No extra approval gate is added.

Do not change a supplied setting to satisfy another setting. Fusion validates
remaining eligibility and reports errors. The bounded raw-import dependency
gates are owned by ora_design_enforcement.md, not a general business-rule
engine. Different mapped classes, accounting choices, flags or type-compatible
BatchSize values do not require every combination to be imported before normal
preparation. Fixed qualification guards remain experiment tools, not production
input restrictions.

Core-captured bytes are immutable. A later suggestion or override requires
cancelling capture, preparing a new draft, recapturing and rerunning validation
and approval. Never modify captured bytes or reuse preview/approval/hash binding
for a different package.

When the node runs as a Core Task Hook after capture, verify the already prepared
values and default provenance only. It must not apply a new default to a captured
blank cell. Return an issue requiring a new draft if preparation is incomplete.

## Native Blank Behavior and Earlier Qualification

The initial all-blank import rejected BatchSize and three entry flags and failed
the CostedFlag setter. Corrected experiments identified required AllowBurdenFlag,
CostAccJournalFlag, PurgeableFlag, AllowDuplicateRefFlag and AdjustAccJournalFlag.
These govern prepared values, not whether each must be asked of the user.
Apply the FSCR preparation default for omitted or blank Archive After Import before
capture. The policy uses the observed successful create with explicit N and
the PNTIFAQQY setup-data export, where all 29 predefined documents had N.
Fresh UI behavior and Fusion importer defaulting remain unverified.

V4 succeeded with explicit BatchSize 10000, Usages/USG, accounting N, six
document N values and three entry N values. Independent readback preserved all
old setup, verified new base rows and translations, and found all optional blanks
unchanged except document AcctDuringImport and AllowInactiveSuspAssgnFlag, which
became N. These are conditional blank outcomes, not universal defaults or
restrictions to 10000/No/Usages. Preparation defaults are explicit CSV values,
not absent native cells.

Retain known remaining optional/native-only blank representations for ordinary
create preparation and independently record actual importer-derived state.
Do not promise v4 outcomes for every combination, prefill hidden flags or
override user intent. The seven additional exported fields have field-specific
meaning and remaining-contract details in ora_reference_lookups.md. None has a
new skill preparation default or accepted populated input from that source
review. In particular, AcctDuringImport means Submit Create Accounting in Final
Mode; its historical blank-to-N result is not a closed-period setting or a
universal No default. Preserve omitted-input blanks and report the specific
unimplemented or unresolved contract when populated input is requested.
Updates, null/clearing, authored extensions/translations and rollback
guarantees remain outside scope; they do not add required ordinary-create tests.

## Verified Prepared-Default Package

The historical v5 package on build 11.13.27.01.0 applied the then-current sixteen
preparation proposals and an explicit Archive After Import No choice. Native
import completed with three loaded, zero failed and zero warnings. Independent
export verified every authored value exactly, including ExpBatchApprovalFlag N,
preserved all pre-existing rows across six members, and found only the intended
new source/document/entry and their generated translations.

The only remaining blank that became nonblank was document AcctDuringImport,
which re-exported N. Other remaining blanks stayed blank. Allow Inactive or Suspended
Assignments was explicitly authored as AllowInactiveSuspAssgnFlag N; this is
not blank-default evidence. This closes the field-specific approval No
serialization verification gap. It establishes the prepared package's native
representations, not universal importer defaults or proof of every business
combination. Current lookup resolution, preserved overrides, ordinary Core gates
and independent result verification remain required.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.APPLY_DEFAULTS | step | 3 | apply_default | explicit_values->PTXS.CHECK_DEPENDENCIES;missing_contract->PTXS.RETURN_ISSUES | PTXS.VERIFY_PACKAGE | stop | Prepare documented defaults only in a mutable draft; after Core capture verify prepared values and provenance without changing captured input |

## Test Scenarios

| Scenario | Given and when | Expected result |
|---|---|---|
| Missing defaultable setting | Fresh draft omits verified-default business key | Record/disclose proposal, resolve meaning through current lookup and preserve user override before capture |
| Missing optional checkbox setting | Optional checkbox business key is absent outside the qualified Supplier invoice commitment profile | Keep key absent and native cell blank; no invented No meaning or applied-default provenance; preserve explicit choices |
| Qualified commitment omissions | Complete qualified prepared Supplier invoice profile matches and organization override or Reconcile is absent | Propose each missing No independently with branch evidence provenance; dynamically resolve; preserve all supplied values; other profiles remain unchanged |
| Explicit value | User supplies No, another meaning, zero, blank or null | Preserve supplied values and apply field validation. A blank Archive After Import value follows its documented preparation default |
| Missing or blank archive choice | New document draft omits Archive After Import or supplies empty or whitespace-only text | Prepare and disclose No, resolve through current FND YES_NO, and preserve any explicit supported choice |
| User override | Processing size, class, accounting or flag differs from observed UI state | Preserve supported serialization; Fusion owns eligibility and business bounds |
| Initially disabled control | Control initially disabled and No | Apply absent-input proposal only; do not reject override or implement enabling/reset rule |
| Lookup failure | No proposal has no unique current match | Stop mapping without static N fallback, security change or guessed translated meaning |
| Change after capture | Suggestion would modify Core-captured bytes | Cancel, prepare/capture new draft and repeat validation/approval |
| Native blank observation | Import derives values for remaining blanks | Record actual independent results, never universalize v4 observations |
