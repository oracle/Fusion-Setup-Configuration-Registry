# Defaulting Rules

## Default Sources

Propose omitted-field defaults during intake; apply them to a creation package
only after complete evidence establishes that the requested identity is absent.
Existing definitions are comparison-only and never receive create defaults.

| Source | Defaulting use |
|---|---|
| Approved client design | Preserve exact code, description, selected type, basis, life, set and detail scope. |
| Established Fixed Assets defaults | Apply only documented omitted-field proposals; no copied Value Sets module ID, type, length or case settings. |
| Current metadata | Map creation fields; a template supplies no existing values. |

## Standard Defaults

Use business-friendly field labels. Shared fields use one rule for each
applicable definition or detail; formula and flat-rate parent identities stay distinct.
Business Fields and Export Mapping in ora_reference_lookups.md owns the exact
column mapping; CSV Member Contract owns member names and order.
Internal identifies a technical serialization field; collect its business value
using the business label where applicable, without exposing technical IDs.

These are new-definition defaults and derivations only. No default means no
invented value; it does not establish that blank is accepted. A header-only template
establishes names and types, not Oracle defaults, requiredness or allowed values.
The explicit Create Blank Defaults below are an FSCR authoring policy and
satisfy blank serialization for their listed create fields; they do not assert
Oracle's resulting stored values. Other unresolved requiredness/serialization
for a selected field blocks packaging; unused subtype fields are not extra
mandatory questions.

| Field | Internal | Default Value | Applies When | Replace Explicit Client Value? | Resolver |
|---|---|---|---|---|---|
| Method Code | No | No default; require exact client code | Method definitions and applicable table-rate rows | No |  |
| Life in Months | Yes | For month-based life derive 12 times explicit years plus residual months; preserve explicit period counts unchanged; otherwise no default | Method definitions and applicable table-rate rows | No |  |
| Reference Data Set | No | Enterprise Set | Omitted during create preparation; preserve an explicit selection | No | resolve_method_reference_set |
| Depreciate in Year Retired | No | Propose Yes on create after applicability and target serialization are verified | Applicable new method definitions | No | resolve_method_export_metadata |
| Straight-Line Method | No | Calculated: fixed Yes (checked, disabled). Flat-rate and Formula: fixed No (unchecked, disabled). Table: default No (unchecked, editable); preserve explicit Yes or No | New supported method definitions | Reject a value conflicting with a fixed setting; do not silently replace it. Table: preserve explicit choice | resolve_method_export_metadata |
| Method Type | No | Map explicit Method Type; no type default | Method definitions and applicable table-rate rows | No | resolve_method_export_metadata |
| Calculation Basis | No | Calculated requires Cost; other supported types require an applicable explicit basis; no universal default | Applicable method definitions | No | resolve_method_export_metadata |
| Prorate Periods per Year | No | No default; use explicit applicable prorate-period count | Method definitions and applicable table-rate rows | No |  |
| Description | No | Use exact validated Method Code only when Description is omitted on create | Applicable method definitions | No |  |
| Unspecified DFF context and values | No | Blank only when Method DFF Resolution confirms no applicable requirement or returns NO_CONFIGURED_DFF; never invent required values or copy another owner's fields | After shared DFF resolution for a new header or Flat-rate row; never repair an immutable ZIP | No | resolve_method_flexfield_design |
| Created By | Yes | Apply Audit-Field Defaults | Every applicable definition and detail row | No |  |
| Creation Date | Yes | Apply Audit-Field Defaults | Every applicable definition and detail row | No |  |
| Last Updated Date | Yes | Apply Audit-Field Defaults | Every applicable definition and detail row | No |  |
| Last Updated By | Yes | Apply Audit-Field Defaults | Every applicable definition and detail row | No |  |
| Last Update Login | Yes | Apply Audit-Field Defaults | Every applicable definition and detail row | No |  |
| Polish Adjusted Calculation Basis | No | No default for Polish adjusted calculation-basis option | Applicable method definitions | No | resolve_method_export_metadata |
| Depreciable Basis Rule | No | Preserve an explicit fixed Flat-rule label; no automatic label or ID default; numeric import ID remains internal | Flat-rate method definitions only; not applicable to other method types | No | resolve_depreciable_basis_rule |
| Exclude Salvage Value | No | No default for salvage exclusion | Applicable method definitions | No | resolve_method_export_metadata |
| Delete Request | Yes | Apply Create Blank Defaults; no delete request | Applicable method definitions | No |  |
| Use Life in Periods | No | No default for life-in-periods option | Applicable method definitions | No | resolve_method_export_metadata |
| Disabled | No | Apply Create Blank Defaults when omitted on create | Applicable method definitions | No |  |
| Guarantee Rate Method | No | Apply Create Blank Defaults when omitted on create | Applicable method definitions | No |  |
| Japan Impairment Calculation Basis | No | Apply Create Blank Defaults when omitted on create | Applicable method definitions | No |  |
| Annuity Method | No | Preserve the supplied choice; serialize Yes as `Y`, No as `N`, and leave blank when omitted. Do not emit the column in other method headers | Formula method only | No | resolve_method_export_metadata |
| Formula Parent Method Code | Yes | Copy exact Method Code from the verified owning parent; never independently default child identity | Formula details | No | resolve_method_child_configuration |
| Formula Parent Life in Months | Yes | Copy exact Life in Months from the verified owning parent; never independently default child identity | Formula details | No | resolve_method_child_configuration |
| Formula Parent Reference Data Set | Yes | Copy exact Reference Data Set from the verified owning parent; never independently default child identity | Formula details | No | resolve_method_child_configuration |
| Formula Actual Expression | Yes | Prepare from the business formula through the maintained conversion profile, or preserve an eligible exact bundle; not a customer-required input | Formula details | No | resolve_method_formula_design |
| Formula Displayed Expression | No | No default; require approved user-facing expression | Formula details | No | resolve_method_child_configuration |
| Formula Parsed Expression | Yes | Prepare only through the maintained conversion profile, or preserve an eligible exact bundle; unsupported conversion is a framework gap | Formula details | No | resolve_method_formula_design |
| Original Rate | No | No default for original formula rate | Formula details | No | resolve_method_child_configuration |
| Revised Rate | No | No default for revised formula rate | Formula details | No | resolve_method_child_configuration |
| Guarantee Rate | No | No default for guarantee formula rate | Formula details | No | resolve_method_child_configuration |
| Flat-Rate Parent Method Code | Yes | Copy exact Method Code from the verified owning parent; never independently default child identity | Flat-rate details | No | resolve_method_child_configuration |
| Flat-Rate Parent Life in Months | Yes | Copy exact Life in Months from the verified owning parent; never independently default child identity | Flat-rate details | No | resolve_method_child_configuration |
| Flat-Rate Parent Reference Data Set | Yes | Copy exact Reference Data Set from the verified owning parent; never independently default child identity | Flat-rate details | No | resolve_method_child_configuration |
| Basic Rate | No | No default; require approved basic rate | Flat-rate details | No | resolve_method_child_configuration |
| Adjusting Rate | No | No default; do not assume zero | Flat-rate details | No | resolve_method_child_configuration |
| Adjusted Rate | Yes | After fraction-profile verification, use Decimal basic * (1 + adjusting) and populate the result; no rate default | Flat-rate details | No | resolve_method_child_configuration |
| Period Placed in Service | No | No default; use explicit addition/prorate-period coordinate | Table-rate details | No |  |
| Table Rate | No | No default; use approved table coordinate rate | Table-rate details | No | resolve_method_child_configuration |
| Year of Asset Life | No | No default; use explicit year of asset life | Table-rate details | No |  |

Apply the Reference Data Set default before completeness checks and reference
lookup. Preserve an explicit selection. Show the selected
business name in the preview and resolve its technical code internally.

The Standard Defaults table owns create proposals. Follow
[Import Interpretation Boundaries](ora_reference_lookups.md#import-interpretation-boundaries)
when distinguishing omitted attributes from explicitly empty CSV fields.
Never replace an explicit selection or an existing-row value with a default.

## Create Blank Defaults

For a new method, default omitted `DisabledFlag`, `GuaranteeRateMethodFlag`,
`JpImpCalcBasisFlag`, and `MarkForDelete` to true zero-length CSV fields. Retain
their current same-task export headers; do not omit the columns or emit spaces,
`null`, `None`, or guessed Yes/No literals. This explicit policy resolves the
blank-default prerequisite for these four fields: do not block package
preparation solely because the export metadata lacks their blank/default
semantics. An explicit same-task constraint that rejects a blank remains a
technical mapping gap.

Preserve explicit client choices and validate their nonblank encoding. Reject
deletion requests through the existing design rule. Do not interpret a blank
as proven enabled, disabled, Yes, or No. Apply Disabled State Verification below
to the Disabled field; verify other explicitly requested target states after
import. All design, artifact-review, and submission approval gates remain in effect.

### Disabled State Verification

When the client did not explicitly request an Enabled or Disabled state, retain
the blank create default. A blank or null Disabled value in a complete successful
read-back means unspecified for this workflow: it is not a verification issue,
warning, limitation, or blocker and must not downgrade an otherwise passing result.
Do not claim that it proves Enabled = Yes or Disabled = No, and do not populate
or repair the flag merely to make verification pass.

Disclose an explicitly disabled method and preserve the existing no-silent-reuse
rule. When the client explicitly requested an Enabled or Disabled state, compare
it using proven target semantics; a conflicting or unresolved value remains a
verification finding. This exception applies only to the omitted Disabled choice,
not to failed/incomplete reads or other requested fields.

## Definition Proposal Preview

Apply Customer-Facing Preview Rules in ora_design_enforcement.md before
rendering this proposal. Omit nonapplicable fields and internal derivations.

For every new definition, render this Field/Value proposal in the active chat
before live lookup/package work, including incomplete requests. This supplies the
parent Input/Design preview; it does not add an approval gate. Preserve supplied
values and show Required for unresolved applicable fields.

Proposed <Method Code or new depreciation method> definition:

| Field | Value |
|---|---|
| Module | Fixed Assets |
| Method Code | Supplied exact Method Code, or Required |
| Description | Supplied text or documented create proposal |
| Method Type | Supplied supported choice, or Required |
| Calculation Basis | Supplied applicable choice, or Required |
| Reference Data Set | Explicit selection, or Enterprise Set for an omitted create value |
| Life | Supplied applicable life in business units, or Required; keep normalized month counts internal |
| Prorate periods and rate rows | Requested applicable scope, or None for definition-only |
| Formula | Approved displayed formula and applicable business selections, including Annuity Method when requested; keep actual/parsed expressions internal |
| Other method options | Supplied applicable selections and applicable create proposals |
| Technical validation | Passed or Unresolved; follow Customer-Facing Preview Rules in ora_design_enforcement.md |

Recommendations shown with the proposal:

- Review or change proposed values before package creation.
- Request only missing applicable inputs and stop before lookup/package/import.
- For Calculated life, follow [Calculated Life Intake](ora_input_validation.md#calculated-life-intake): ask for the unit first only when it is unresolved, then ask for a missing count. Explicit months, years/months, or periods already resolves the unit.
- A matching definition alone does not establish requested details.
- No ZIP/import is created here. Parent package-creation and Data Loader
  submission approvals remain authoritative.

Do not copy the Value Sets Independent/Character/Text default proposal. Method
type, basis, life, rates and formula have no interchangeable Value Sets defaults.
When selections change, apply the selected FSM Definition Field Matrix again.

## Method Identity Derivation

| Source Value | Derived Method Identity | Rule |
|---|---|---|
| TESTSL5; 5 years 0 months; selected verified set | Exact TESTSL5 plus 60 months plus resolved set | Normalize life only; preserve code/set and do not manufacture MethodId. |
| TESTSL5; 3 years 0 months; same set | Exact TESTSL5 plus 36 months plus resolved set | Different life is a different identity, not a reuse of the 60-month row. |
| Flat with no month-based life | Exact code/set plus verified blank life representation | Do not invent zero months or a calendar life. |

## Default Safety Rules

| Situation | What Happens |
|---|---|
| Business value absent | Apply only the applicable Standard Defaults; request remaining required values without guessing. |
| Business value supplied | Preserve case, spaces, punctuation and leading zeros; no Value Sets uppercase conversion. |
| Selected combination changes | Re-evaluate the FSM matrix and discard incompatible subtype/detail fields. |
| Existing state matches | Do not replace it with create defaults or put no-op rows in the change package. |
| Blank intentional | Serialize a true empty CSV field, never spaces, null/None text or escaped control text. |
| Approved default materially changes | Return to the parent preview/artifact approval workflow. |


### Audit-Field Defaults

| Situation | What Happens |
|---|---|
| Scope | Created By, Creation Date, Last Updated By, Last Updated Date, Last Update Login on each applicable method header, rate child, and formula child in the current export. |
| New header or detail | Use true zero-length CSV values, following the established Fixed Assets audit policy. Do not supply usernames, the current timestamp, null/None text, spaces, or donor audit values. |
| Template contains only headers | XML dateTime/string types and absent nullability do not establish a contradictory import constraint or a date pattern. Any explicit same-task constraint conflicting with this policy is a technical mapping gap. |
| Already reviewed immutable ZIP | Validate its bytes without altering audit fields. Any material edit requires the parent's new artifact review and approval. |

Do not infer a reference set, useful life, calculation basis or retirement
option from an example. Do not copy another method's rates or formula as a
business default.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.APPLY_DEFAULTS | step | 40 | apply_default | applied->DEPM.RESOLVE_DFF | DEPM.LOOKUP_EXISTING | stop | Identity absent: apply new-definition proposals only. Existing definitions and missing details cannot enter this branch. DFF blanks remain provisional until DFF resolution. |
