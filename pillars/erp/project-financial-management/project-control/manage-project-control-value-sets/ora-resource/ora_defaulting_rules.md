# PJO Value Set Defaulting and Preparation

## Task Contract and Evidence Boundary

Apply the supported operations, field-presence rules, validation, safeguards and
core handoffs with this task's own identity and reviewed module associations.
The task-local resources are authoritative at runtime; do not dispatch to
another task, borrow its native metadata, or relabel their packages.

Historical imports, UI observations, fixture counts and verified-contract
sections retained below describe **PJC baseline evidence**, including any named
Cost Collection owner, PJC_YES_NO source or PJC project evidence path. They are
source-qualified common-framework contracts adopted for this task, not claims
that those campaigns ran under PJO. Test settings are never customer defaults.
The 2026-10-29 local inspection found matching six CSV headers and XML field,
type and path definitions in the generic export and all four task templates.
The generic export included this task's owners. Native NodeSequence differs
between the inspected PJC source and PJO templates: retain the selected task's
original metadata, scope, service version and object sequence unchanged.
Every operation still needs a current task plan, target-bound ownership and
baseline evidence, applicable field contracts and the selected core approval.
Unverified variants remain held exactly as in the baseline; source adoption is
not target-specific live acceptance or publication clearance.
Latest public framework documentation checked on 2026-10-29 is Oracle 26D.
The current Overview of Value Sets and FSM package/export guidance were retrieved;
retained 26C/26B topic references identify historical source evidence. The 26D
taxonomy GET and detailed planning/validation topic pages could not be retrieved,
so their older accessible references and target-response caveats remain explicit.

Source: reviewed PJC design v0.2, sections 4, 6 and 9,
and the previously inspected native task export/template (11.13.27.01.0).
Observed example settings are not universal PJO defaults.
Subset and conditional-attribute guidance additionally uses the approved HTML
source identified in ora_input_validation.md, sections 4 and 7. Its model-level
defaults do not establish native CSV omission or clearing behavior.
The developer-directed 2026-10-26 UI inspection described in
ora_input_validation.md adds unsaved form observations only; it did not perform
an import or save and does not establish native defaults.

Developer-approved adaptation: reuse the preparation pattern in COA's
ora_defaulting_rules.md and ora_bulk_intake.md, not their field defaults or
complete-export prerequisite. The PJO business requirements establish desired
settings; native task artifacts establish structure; current Fusion establishes
existing state. Do not copy GL ownership, segment naming, length 6 or blanket
blank-audit rules. The developer approved adapting COA's preparation guidance;
the candidate rules below are reviewable PJO conventions, not claims about
Oracle defaults or proof of native import acceptance. The invoking workflow owns package
assembly; this resource supplies field guidance, not a second importer.

Adaptation sources:
[COA defaults](../../../../financials/financial-reporting-structures/manage-chart-of-accounts-value-sets/ora-resource/ora_defaulting_rules.md)
and [COA package checks](../../../../financials/financial-reporting-structures/manage-chart-of-accounts-value-sets/ora-resource/ora_bulk_intake.md).

Documentation review: Oracle 26c
[planning value sets](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/considerations-for-planning-value-sets.html)
establishes business behavior; its
[extensible-flexfield import format](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/file-format-for-importing-extensible-flexfields.html)
documents a different, pipe-delimited loader. That format corroborates code
vocabulary but does not establish this task's FSM field-requiredness or defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJO.VS.DEFAULTS | step | 40 | apply_default | resolved->PJO.VS.DESIGN;issues->PJO.VS.ERROR | PJO.VS.DEPENDENCIES | stop | Apply only applicable preparation rules; do not rewrite supplied native packages or add defaults to read/export requests |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Task context | Project Financial Management / Project Control / ORA_PJO_MANAGE_VALUE_SETS | Every in-scope request | No; a different task is a scope mismatch |  |
| SQL projection role proposals | Retain explicit customer role assignments. With an explicitly agreed alias convention, VALUE, ID and DESCRIPTION output aliases identify those roles; map the underlying expression, not the output alias token. A single unassigned projection may be proposed as ValueColumnName. Clear business column names may support a reviewable multi-column proposal; keep that proposal pending until confirmed by the customer or approved context. Clarify other multi-expression projections. Never assign roles from SELECT order, guess a description/ID that was not supplied, or treat arbitrary aliases as the agreed convention | Interpreted TABLE requirements before native preparation; input validation owns structural extraction | No; supplied or confirmed roles win, and conflicting intent returns to clarification | |
| Code and module | Propose a code and owning business area for review; use the resolved module only after ambiguity is removed | Customer supplies a business name/purpose rather than a code | No | resolve_pjo_module |
| ValueSetCode and Description | Retain the reviewed code and supplied business description. If Description is absent for a new set, propose its customer-supplied business purpose, otherwise its business name, for review. Do not append a COA segment suffix or rewrite a supplied code | Definition preparation | No; proposed description may be revised | |
| ValueSetIdentifier candidate | Only when an identifier is explicitly requested or an established target contract requires one, propose an alphanumeric name from the reviewed ValueSetCode or business name: remove separators, capitalize the first letter and the letter after each separator, and retain other characters' case. Do not invent a prefix or truncate to repair an invalid candidate. A blank exported identifier alone is not a reason to generate one; native acceptance remains subject to the identifier contract below | New definition proposal needing an identifier; never rename an existing identifier | No; customer or SME may revise the candidate | |
| MaximumLength, Precision, Scale and typed limits | Carry only restrictions established by the customer's requirements or approved decisions into the corresponding applicable native fields; no length 6 or longest-choice-length fallback | Definition preparation with format restrictions | No | |
| UppercaseOnlyFlag, ZeroFillFlag and SecurityEnabledFlag | Retain explicit requirements. For a new standalone text list with these requirements absent, offer COA's N/N/N as one reviewable proposal: no forced uppercase, no zero padding, and no value-set security. Do not apply it silently or to an existing set. Technical representation and omission behavior remain subject to the native field contract | New Independent / VARCHAR2 / TEXT proposal only | No; use only after the business proposal is accepted and the applicable native contract is resolved | |
| IndependentValueSetCode | Use the verified controlling set's exact code only for applicable dependent/subset intent; do not manufacture a prerequisite | Preparation using an existing controlling set | No | resolve_pjo_controlling_set |
| Subset definition settings | Derive proposed ValueDataType and applicable character subtype from the resolved Independent parent. Treat its length, precision/scale, case/padding and ranges as inherited, not independently defaulted. Use only the evidenced native omission patterns in input validation's Verified Bulk Create Contracts and Verified Final-Contract Updates; preserve omission in a captured package rather than inserting copied fields. If the customer supplies conflicting restrictions, report the conflict rather than silently replacing the requirement. Populated typed-range inheritance at creation is verified; Verified Typed Range Updates additionally records propagation of compatible paired parent-bound changes and explicit lower-and-upper clears. Other fields and unverified variants remain separate | SUBSET preparation after parent resolution | No; incompatible supplied overrides block | resolve_pjo_controlling_set |
| Subset member settings | Use the selected existing parent members. The HTML describes description, translated display, availability, dates, ordering and value attributes as inherited; do not propose independent member overrides. Preserve parent existence versus current enabled/effective status as separate findings; existence alone does not establish runtime availability | SUBSET member preparation after parent/member resolution | No; report conflicting override requests | resolve_pjo_controlling_set |
| Native COA qualifier preservation | Do not add, default, clear or change SummaryFlag or FlexValueAttribute1–6 as PJO business configuration. COA qualifier authoring is outside the developer-confirmed scope. For existing native rows preserve these fields exactly when unchanged, including blank versus populated values; do not copy another row's values or replace unexposed fields with blanks. Native template columns alone do not require customer input. Keep the evidenced native shape for ordinary PJC creates without inventing qualifier defaults. Requested qualifier writes receive the design scope finding | PJO native preparation, with unchanged existing qualifier fields preserved separately | No | |
| Choice parent link, Value and Description | Link each proposed choice through FND_APP_FLEX_VALUE_SET.ValueSetCode to its reviewed parent code; carry the customer's stored choice and description separately. Typed/dependent fields still require the applicable native contract | Maintained choices accompany a new definition | No | |
| Numeric/date/timestamp representation | Normalize only unambiguous customer input, preserving the business value, using the canonical/typed-field checks in ora_input_validation.md. Record original input and proposed native representation; customers need not supply CSV syntax. Keep the evidence status of an unverified correction visible; do not treat formatting as a new business default or silently rewrite a supplied package | Preparing native choices from customer requirements | No; no rounding, date guessing or loss of time/offset information | |
| Existing fields and choices | An omitted customer requirement requests no change, not deletion or clearing. Preserve the verified baseline in preparation; do not assume that an empty native CSV cell preserves a value. Use only the applicable Description-presence, one-field and Verified Bulk Update Contracts in input validation. The latter verifies explicit Description clearing on eight Independent profiles and one changed choice preserving its omitted sibling; other update and clear variants remain held | Existing configuration changes | No | |
| Description change intent | Distinguish retain, explicitly clear, and replace-with-supplied-text before preparation. Map only the reviewed intent through the applicable verified Description-presence contract in ora_input_validation.md; do not serialize an unspecified requirement as an empty cell. Do not apply this update contract as a new-definition default | Existing Description preparation matching the verified update shape; remaining task/core gates still apply | No; explicit clearing requires requested clearing intent | |
| Verified precision clearing intent | For the recorded Independent Number update shape, present-empty and quoted-empty Precision cleared the stored restriction while preserving Scale and choices. Use only for an explicit request to remove precision; omission preserves it. Native whitespace also cleared precision, so reject ambiguous whitespace input instead of using it as a clearing/default mechanism. Do not clear MaximumLength or applicable flags under this rule | Existing Precision update matching ora_input_validation.md evidence; no new-definition default | No; explicit clearing intent required | |
| Description whitespace and literal null | In the recorded Independent/Text update shape, spaces cleared Description while the literal string null remained text. Preserve the distinction between requested clearing and supplied text, clarify whitespace-only intent, and keep literal null distinct from an empty cell. Use the selected native quoting contract for commas, quotes, newlines and Unicode; do not normalize these into clearing | Existing Description preparation matching the recorded update shape | No; do not silently clear or replace supplied text | |
| Verified description-only update preservation | For the Stage C shapes in ora_input_validation.md, retain verified non-description root values, all native headers/metadata and header-only child sections when no child change is requested. Present-empty identifier/audits and already-empty unused root fields were accepted; returned root IDs/settings, seven choices and TABLE metadata remained unchanged. Do not turn a currently populated field into an empty cell or infer stored native identifier preservation, omitted-column semantics or arbitrary updateability | Description-only changes matching the verified five profiles and baseline shape | No | |
| Exported blank ValueSetIdentifier | Preserve the blank as observed when reviewing an export. The inspected PJC export contains a definition with this field blank and children linked by ValueSetCode. Do not declare the export invalid or impose COA identifier generation merely because this field is empty | Export review and baseline capture; not evidence of create-time omission behavior | No | |
| Optional fields and audit values in a proposal | Mark each field as supplied, preserved, not applicable or unresolved. COA's blank-optional-field policy is a candidate for applicable new-set fields, not a universal CSV instruction. Do not populate unrelated ranges, controlling-set keys or security objects, and do not manufacture audit users/timestamps. Serialize blanks only after the applicable native rule is established | New definition preparation; existing rows use the preservation rule above | No | |
| Verified Independent create blanks | For the verified Independent profiles in ora_input_validation.md, present-empty identifier/audit columns and genuinely unused ranges/security-resource/parent/typed-value fields were accepted. Character profiles used their recorded length/flags; Number used Precision 6 / Scale 2 and blank character fields; Date/Timestamp used blank precision/scale and character fields. Preserve native headers and profile distinctions; do not blank a required input. This does not establish omitted-column or update/clear semantics | New definitions matching the evidenced unsecured Independent profiles | No | |
| New definition settings | Use the verified create-profile settings as evidence and the behavior proposals below for review, not universal defaults. Do not invent a default to satisfy an unresolved required-field contract. Input validation owns profile compatibility and field-requiredness; unresolved create combinations stop there rather than being silently filled or treated as wholly untested | New definition preparation | No | |
| Verified Stage B create representation | At the exact profiles recorded in ora_input_validation.md, present-empty identifier/audits and unused fields were accepted for FORMAT, DEP, SUBSET, the tested TABLE profile and additional-module Independent/Text creates. FORMAT blank SecurityEnabledFlag read back null; other branches explicitly supplied N. DEP/SUBSET explicitly supplied verified parent settings and canonical/typed associations. Do not infer missing-column behavior, inherited-field omission, stored native identifier/unused attribute values, or update/clear semantics | New definitions matching the recorded Stage B profiles | No | |
| Verified secured create representation | For the 25 secured profiles recorded in ora_input_validation.md, explicit security Y and reviewed nonblank resource names succeeded with the same native headers, present-empty identifier/audits and genuinely unused fields as their baseline shapes. DEP/SUBSET parents were already verified in Fusion. Do not blank the required security name, silently generate one, or extend this evidence to omitted columns, security transitions, saved-name changes or access policies | New definitions matching the recorded security-enabled fixtures | No | |
| Native value availability | Independent create evidence covers the eight recorded profiles and date shapes in input validation. Verified Bulk Update Contracts establishes the explicit combined Description/EnabledFlag N/start/end update on eight first choices, preserving each omitted sibling. Verified Final-Contract Updates additionally establishes individual Independent/Text re-enabling, separate date clearing and omitted availability preservation. Do not generate dates, treat blank flags as Y, or transfer create defaults to updates. Preserve the applicable input-validation shape rather than inventing defaults or arbitrary minimal headers. Stored availability is not proof of consumer runtime visibility | Native choice preparation matching the applicable evidence | No; clarify the business timing when relevant | |
| Observed UI value-row defaults | On 2026-10-26, a new unsaved row in the existing Independent Number set showed Enabled checked and blank Value, Description, Start Date, End Date and Sort Order. The draft was cancelled. Do not generate dates or infer defaults from existing fixture values | Interpreting the inspected UI create form only; not native serialization | No; requested availability still requires the selected-channel contract | |
| REST child-value availability | Delegate to Apps Common Value Sets. The documented child-create contract defaults EnabledFlag to Y and represents StartDateActive/EndDateActive as nullable date fields; do not generate dates or transfer this default to FSM | Eligible REST child-value create through the common capability | No | |
| Identifier and audit columns | Do not generate identifier or audit defaults and never equate numeric REST ValueSetId with native ValueSetIdentifier. Apply only the verified create omission masks and eight Independent Description updates omitting root identifier/audits recorded in input validation. Exposed creation metadata and all choices were preserved during those updates; normal update stamps may change. Native ValueSetIdentifier and LastUpdateLogin remain unexposed, so do not certify their hidden stored values. Other native field shapes must pass the input-validation presence contract; lack of hidden-ID readback is not a requirement for customer-entered IDs | Native package preparation | No | |
| HTML model defaults versus native input | Apply the preparation rule rather than assuming model defaults: retain reviewed explicit settings, use only evidenced omissions and reject supplied blank applicable definition flags. Omitted text flags read back N on the recorded profile; blank flags had inconsistent outcomes. Numeric root-only omitted/blank precision and scale read back null. Do not clear a field to request defaulting or copy model precision/scale defaults into the ZIP. Other profile-specific presence/transformations remain subject to input validation; runtime enforcement belongs to the consuming setup/transaction workflow and is not certified by readback | Preparing omitted or empty native create fields | No; retain explicit reviewed settings and stop on unresolved input contracts | |

## Verified Native Default Decisions

These are bounded FSM create/update outcomes already established by the
recorded imports, not a request for customers to supply CSV columns or IDs.
The invoking workflow must retain each selected native shape and its evidence
reference. Do not apply new-create behavior to updates. Input validation retains
the unresolved native contracts and continues to block requests that need them;
the decisions below do not waive those gates.

| Native field or group | Established preparation decision | Evidence boundary |
|---|---|---|
| New Independent Text definition flags | Keep reviewed explicit Y/N. Omission read back N for the recorded shape; present-empty is rejected in normal preparation because its observed acceptance is inconsistent. Do not replace a supplied blank with N or infer that blank means omitted | Consolidated Native Create Presence Evidence and Isolated Blank-Flag Comparison in ora_input_validation.md |
| New Independent Number precision and scale | When no restriction is requested in the recorded root-only create shape, preserve the reviewed omission/empty representation; both read back null. Do not synthesize precision 38 or scale 0, or infer effective runtime numeric behavior from stored null | Sixteen Numeric restriction presence combinations in ora_input_validation.md; no choices in these cases |
| New Independent choice availability | In the evidenced eight profiles, omitted EnabledFlag read back Y and omitted/empty start/end dates read back null. Preserve explicit N/Y and valid supplied dates; do not generate today's date or an end date. A supplied blank EnabledFlag is not an omission/default request | Text presence campaign and Verified Bulk Create Contracts; blank EnabledFlag was rejected on the Text shape and was not tested on the other seven profiles |
| Subset inherited root fields | Preserve the evidenced omitted-header masks rather than filling copied parent fields automatically. The omitted settings matched the resolved parent. Verified Final-Contract Updates confirms populated NUMBER, DATE and TIMESTAMP lower/upper range inheritance at creation with all eight canonical/typed range headers omitted. Verified Typed Range Updates separately records the tested parent-bound changes/clears propagating without submitted Subset rows; do not infer propagation of other fields | Eight same-profile settings and eight omission masks in Verified Bulk Create Contracts; three populated typed-range Subsets in Verified Final-Contract Updates and Verified Typed Range Updates |
| Independent native identifier/audits | Use the evidenced omission shape when applicable; no customer identifier or fabricated audit value is needed for those tested creates and Description updates. Preserve native metadata and unrelated field states; do not use REST IDs as replacement native fields | Four create omission masks per profile and eight Description updates omitting root identifier/audits; native-only stored identity is unexposed |
| Optional TABLE create fields | In the recorded Character source, omitted and present-empty optional fields read back null. Preserve supplied column/clause expressions; do not populate ID/description type/length from a fixture because Fusion derived that metadata | Verified TABLE Optional Contracts: 128 supplied/empty combinations and eight omitted-header cases; does not establish updates/clears or other source types |

The native-input checks and complete reconciliation used for this review are
retained in project/pjc-value-sets-test under bulk-contracts-20261026:
bulk-analysis.json (278 definitions/532 choices), update-analysis.json
(32 definitions/64 choices), and table-analysis.json (136 definitions/table
rows). PJC_Bulk_NoIdAudit_261026.zip and PJC_Bulk_Update_NoIdAudit_261026.zip
each contain eight roots without ValueSetIdentifier or root audit headers;
their code and ModuleId fields remain populated. Successful import/readback
for these exact shapes establishes that customers do not need to supply those
omitted identifiers. It does not certify unrelated native identity semantics.

## Behavior Proposals

These are interpretations of explicit customer intent, not silent defaults.
The verified native profiles in ora_input_validation.md cover INDEP / VARCHAR2
with all five character subtypes, plus INDEP / NUMBER, DATE and TIMESTAMP at
their tested settings. Stage B also verifies the recorded FORMAT, same-profile
DEP/SUBSET and one TABLE create shape. The behavior proposals below still need
the customer's actual requirements; these fixtures do not establish universal
defaults or every combination.

| Customer intent | Proposal | Unresolved decision |
|---|---|---|
| Maintain a standalone list of text choices | Independent; INDEP / VARCHAR2 / TEXT | Confirm applicable length and translation needs; do not derive a universal maximum from sample choices |
| Allow any entry meeting format restrictions | Format-only; FORMAT | Confirm actual data type and applicable format/range restrictions |
| Choices depend on a controlling list | Dependent; DEP | Identify the independent controlling set and each choice's controlling value |
| Select part of an existing independent list | Subset; SUBSET | Identify the existing independent set and selected members |
| Values already maintained in application data | Table-validated; TABLE | Collect the intended source and applicable column/clause inputs; resolve remaining native field-mapping gaps without inventing derived metadata. Fusion owns import-time SQL validation; do not turn this into a manually maintained list |

## Proposal Review Examples

Synthetic review examples, not tested import fixtures. Acceptance of a business
proposal does not waive technical preparation checks or core execution approval.

| Supplied requirement | Proposed preparation | Review result |
|---|---|---|
| Project Control Category; standalone text choices; Project Control | Independent / VARCHAR2 / TEXT; module through resolve_pjo_module; description from the business purpose/name | Resolve the code and applicable length; offer unspecified flags together in business language; do not require identifier generation from a blank alone |
| Code PJO-Category with an explicit request for an identifier proposal | Candidate PJOCategory under the naming convention above | Show the derived candidate; do not claim uniqueness, native validity or import success from derivation alone |
| Customer supplies a length or explicitly requests uppercase-only values | Retain the customer requirement instead of the COA proposal | Never substitute length 6 or N for an explicit requirement |
| Change only a description | Preserve current identity, format, security and unrelated choices | Do not run new-set naming or default proposals against the existing set |

For the REST-only availability fact, Oracle 26c endpoint documentation could
not be retrieved during this review; the accessible
[26b child-create contract](https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-valuesets_id-child-values-post.html)
is the cited evidence. The common capability still owns target-contract validation.

## Inspected Native Structure

The six CSV sections and metadata below were observed. Preserve a current native
template's own headers, empty sections and metadata. Do not stitch metadata from
different exports or treat this inventory as a complete executable payload schema.

| Native section | Known role |
|---|---|
| FND_APP_FLEX_VALUE_SET.csv | Definition: ValueSetCode, ModuleId, ValueSetIdentifier, Description, validation/format/security and applicable typed limits |
| ORA_FND_APP_FLEX_VALUE_SET_VALUE.csv | Maintained choices; FND_APP_FLEX_VALUE_SET.ValueSetCode links to the intended parent; stored Value and Description remain distinct |
| ORA_FND_APP_FLEX_VALUE_SET_VALIDATION_TABLE.csv | Conditional table-validation definition |
| ORA_APPLICATION_FLEXFIELD_VALUE_SET_VALIDATION_VIEW_OBJECT.csv | Conditional view-object validation definition |
| ORA_APPLICATION_FLEXFIELD_RELATED_VALUE_SET.csv | Conditional related-set relationship |
| ORA_APPLICATION_FLEXFIELD_RELATED_VALUE_SET_VALUE.csv | Conditional related-value mapping |
| ASM_SETUP_CSV_METADATA.xml | Native task metadata; inspected task is ORA_PJO_MANAGE_VALUE_SETS with APPLICATION/PJO scope |
