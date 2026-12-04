# Input Validation

Collect business names and intended settings, not internal identifiers. This file owns required input, shape, mapping and package integrity. The bounded UI-aligned business policy is owned by ora_design_enforcement.md; do not duplicate other Fusion eligibility rules. A populated export constant or setup-page default is not an importer default.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and destination | PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS, target environment, project context, requested operation and selected business areas | Block request | Identify exact task and environment before export, validation or import planning | Every request |  |
| Source identity | UserTransactionSource | Block source creation | Obtain explicit intended source name; resolve existing identity separately | Source fixture | resolve_transaction_source_hierarchy |
| Document identity | DocumentName and parent source name | Block document creation | Obtain explicit document name and source relationship | Document fixture | resolve_transaction_source_hierarchy |
| Entry identity | Entry name, parent document and source names, expenditure type class name | Block entry creation | Obtain business names; resolve a technical class code only when the native field requires it. Do not ask the business user to discover SystemLinkageFunction | Entry fixture | resolve_transaction_source_input_codes |
| Commitment type | Explicit commitment type business meaning | Return commitment_type_required; no ZIP handoff until resolved | Ask for the intended type and resolve it through the current commitment lookup; never guess a default | Commitment source resolves to Yes | resolve_transaction_source_commitment_type |
| Intended values | User-supplied from date and class; processing size, accounting and document/entry settings supplied by the user or filled by verified preparation defaults before package capture | Block missing identity/date/class, unresolved native representation or required native value without a declared preparation default | Collect names and business choices, not technical codes. Native requiredness governs prepared CSV values, not whether every value must be asked of the user. Apply only documented absent-input preparation defaults, disclose them and preserve overrides; Fusion validates combinations | Supported new-user-defined create scope | resolve_transaction_source_input_codes |
| Native package | Current task-owned template and selected source/document/entry rows | Block construction | Verify exact task ownership, member/header sets and metadata | Package validation | verify_transaction_source_package |
| Qualification protocol | Explicit native_create_qualification, native_repeat_qualification or native_minimum_input_qualification request, independently confirmed non-production target, exact task/project/Run Book binding, immutable artifacts and six experiment-specific exception requests | Block qualification path | Follow the matching bounded procedure and guard in the owning manifest; repeat also requires original verified create evidence. Protocol labels and passing guards do not establish accepted exceptions or load approval | Explicitly requested bounded experiment only |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Document dates | Require a from date for a new document and valid calendar-date syntax for supplied dates. Fusion validates the date-range business rule; do not change either date to make a range valid | Document dates supplied |  |
| Existing-document date change | Unsupported update: refuse the operation under the current create-only scope. Do not add existing-expenditure reads or reproduce Fusion's date eligibility rules as a prerequisite for new-document creation | Existing-document date update requested | resolve_transaction_source_hierarchy |
| Source → document → entry references | Require each child to identify its intended parent uniquely; reject conflicting parent input | Fixture validation | resolve_transaction_source_hierarchy |
| Source CSV fields | Accept UserTransactionSource, BatchSize, Description, PreProcessingExtension, PostProcessingExtension, PredefinedFlag and template-declared attributes | Source row | verify_transaction_source_package |
| Document CSV fields | Accept DocumentName, Description, StartDateActive, EndDateActive, PredefinedFlag, AcctDuringImport, AcctSourceCode, AdjustAccJournalFlag, AllowBurdenFlag, AllowDuplicateRefFlag, AllowEmpOrgOverrideFlag, CostAccJournalFlag, CostedFlag, ImportCostAccFlag, ProcessFundsCheck, PurgeableFlag, SkipTxnControls, TiebackToSource, CommitmentFlag, CommitmentType, RevalidateFlag, ExpBatchApprovalFlag and AllowInactiveSuspAssgnFlag only in the native template representation | Document row | verify_transaction_source_package |
| Entry CSV fields | Accept DocEntryName, Description, DocumentName, SystemLinkageFunction, AllowAdjustmentsFlag, AllowReversalFlag, CcProcessFlag, ModifyInterfaceFlag, RelatedItemsFlag and PredefinedFlag only in the native template representation | Entry row | verify_transaction_source_package |
| Business names and coded choices | Preserve name-valued identity fields directly. Resolve class, accounting and commitment meanings through their declared destination services; use returned native codes, without needing proof that FSM also accepts the labels. Missing or conflicting service mappings remain preparation issues, not invalid business choices | Output serialization | resolve_transaction_source_input_codes |
| Boolean choice serialization | Resolve user-supplied or disclosed preparation-default business meanings through FND YES_NO for the supported member/field pairs. Preserve the returned Y/N as lookup_code and serialize native_value, including the two unchecked-field blank encodings in ora_reference_lookups.md. Defaults are applied before resolution, never as code fallback after a failed lookup. Exclude accounting, package-owned state and native-only fields; apply the bounded creation policy before remaining Fusion eligibility checks | Prepared binary business settings | resolve_transaction_source_boolean_setting |
| Optional field absence serialization | Retain all headers. After absent-input preparation defaults are applied, serialize remaining optional omissions using the known blank representation described below. The v4 blank-to-N outcomes are conditional observations, not universal defaults or reasons to restrict classes, accounting choices, numeric values or explicit mapped settings. Independently report actual importer-derived state | Optional business input omitted during create preparation | verify_transaction_source_package |
| Native-required and rejected-blank values | Prepared CSV must have nonblank BatchSize; mapped document AllowBurdenFlag, CostAccJournalFlag, AdjustAccJournalFlag, PurgeableFlag, AllowDuplicateRefFlag and CostedFlag; and mapped entry AllowAdjustmentsFlag, AllowReversalFlag and CcProcessFlag. A value may come from explicit user intent or a verified preparation default. These are serialization requirements, not mandatory questions or product combination rules; explicit blank/null is not absence and must not trigger defaulting | New source/document/entry preparation | resolve_transaction_source_input_codes |
| Types and bounds | Validate metadata-declared integer, date and string shapes, UTF-8 and package limits. Prepared BatchSize must be a metadata-compatible long integer, not just 10000; numeric create intake follows Processing Set Size Normalization in ora_design_enforcement.md before native serialization. Do not treat a Boolean as an integer. Fusion validates product-specific bounds, lengths and combinations. Do not invent limits, truncate text, clamp numbers or add lookup checks solely to duplicate server validation | Prepared values, including overrides | verify_transaction_source_package |
| Native metadata types | Current task metadata declares BatchSize as long, StartDateActive and EndDateActive as date, and the remaining source/document/entry attributes as string. Preserve downloaded declarations; metadata types alone do not establish requiredness, field lengths, accepted lexical values or importer defaults | Native schema validation | verify_transaction_source_package |
| Accounting import code is not a generic Boolean | Resolve the user's accounting meaning through the destination PJF_ACCT_IN_SRC_SYS lookup. Use the returned LookupCode for ImportCostAccFlag; never translate a generic Yes to Y or fall back to static N/R/RN/RB/RNB meanings. Lookup availability and FSM applicability still require destination qualification | Document accounting choice supplied | resolve_transaction_source_accounting_choice |
| Native active-date serialization | Preserve exact native YYYY/MM/DD representation and validate calendar-date syntax. Fusion owns date eligibility and ranges; do not compare dates to enforce a business rule locally. Blank EndDateActive is accepted under the Qualified Create Blank Contract and earlier explicit create/repeat evidence. Existing-date updates and clearing remain unsupported | Date serialization or package planning | verify_transaction_source_package |
| Native package member retention | Retain all six downloaded CSV members and ASM metadata. A member outside the proposed write scope keeps its exact heading row with no data rows; do not delete the file or infer that blank cells on a populated row mean no change. Preserve downloaded headers and metadata | Native ZIP preparation | verify_transaction_source_package |
| CSV member size and encoding | Preserve UTF-8 CSV data and exact numeric formats; each uncompressed CSV file must not exceed Oracle's documented 10 MB limit. This does not establish field-length or numeric-range limits | Native ZIP preparation | verify_transaction_source_package |
| Qualification input scope | Require exactly one synthetic source/document/USG entry, explicit fixed N processing flags, source BatchSize 10000, supplied valid start date, blank optional date/account/commitment/approval fields, no authored DFF/extension values, no translation data rows and unchanged native schema/metadata. These are explicit inputs, not defaults; the bounded verified combination below does not establish other combinations | Bounded Native Qualification | verify_transaction_source_package |
| Minimum-input experiment scope | The historical FSCR_TXNS_MIN experiment supplied identities, start date, class and PredefinedFlag N with other cells blank. It failed native required-field/setter validation; it is not a valid production preparation pattern. Preserve its diagnostics and reconcile persisted state before considering a separately approved corrected package | Historical Bounded Minimum-Input Qualification | verify_transaction_source_package |
| Exact-repeat input scope | Require the original verified create evidence and precisely its candidate CSV values, with fresh template metadata. The current baseline must retain the exact synthetic hierarchy and generated translations without extra children. Refuse any changed value, new fixture, release/schema change or drift; repeat requires its own user exceptions and fresh Core load approval | Bounded Exact-Repeat Qualification | resolve_transaction_source_hierarchy |
| Verified explicit new-record combination | One controlled import on build 11.13.27.01.0 accepted the qualification guard's fixed new source/document/USG-entry combination and independently re-exported all submitted base fields unchanged. This verifies that supplied N, 10000, date and blank combination only; it does not establish all accepted domains, bounds or defaults | Same bounded creation combination with target/release applicability evidence | verify_transaction_source_package |
| Verified exact-repeat combination | A separately approved unchanged repeat on build 11.13.27.01.0 completed successfully and independently preserved every base and translation row across all six CSV members. This qualifies the exact repeated values only; no general changed-value upsert, omission/null, clearing or failure-replay rule follows | Review of exact-repeat qualification evidence | resolve_transaction_source_hierarchy |
| Missing field, empty cell, explicit null and supplied value | Require every template column. Omitted columns, explicit-null requests, invented null sentinels and update clearing remain unsupported. Apply preparation defaults only when the business key is absent; an explicit blank, null, No, false or zero is not missing. Preserve supplied values and validate them without replacement. Serialize known remaining optional omissions blank; independently observe server-derived results | Import preparation before immutable capture | verify_transaction_source_package |
| DFF shape | Accept exact AttributeCategory and Attribute1 through Attribute15 keys independently at source, document and entry levels under the DFF Native-Column Contract below. Preserve UTF-8 strings, including explicit blanks, without coercion, trimming, defaults or code/meaning resolution. Refuse null, non-string, NUL and unknown keys. Fusion owns configured context, segment and value-set validation; populated FSM behavior remains unverified | Optional DFF on new user-defined rows; historical qualification fixtures retain their separate blank-DFF scope | verify_transaction_source_package |
| Translation shape | Preserve the exact native name, description, Language, SourceLang and nested-parent headers, with no candidate data rows. Authored translation writes are unsupported; refuse them. Importer-generated translation readback remains mandatory | Native package validation or authored translation request | verify_transaction_source_package |
| Importer-generated translations | Heading-only translation inputs did not prevent Fusion generating translation rows for the newly created hierarchy. Verify their base parent keys, names, descriptions and reported language/source-language values separately; no authored translation-write contract is established | Independent qualified-create readback | resolve_transaction_source_hierarchy |

## Business Field Contract

Required business identity, from date and class have no preparation defaults.
Other native-required fields may be supplied or filled by a declared preparation
default; native requiredness does not make every field a mandatory user question.
Native headers must all remain even when a business value is optional. The current native metadata
provides types and hierarchy, not mandatory flags, defaults or LOV domains.
Read-only inspection of the verified fixture's setup forms confirmed required
markers for Document, From Date, entry Name and Expenditure Type Class. UI
markers do not establish how FSM treats omitted or blank cells.

The minimum-input native import on build 11.13.27.01.0 reported BatchSize,
AllowAdjustmentsFlag, AllowReversalFlag and CcProcessFlag as required and failed
the document CostedFlag setter on blank input. These are actual import failures,
not inferred UI business rules. A fresh, unsaved Create Source form separately
showed Processing Set Size required and initially 10000. A fresh Create Document
form showed Costed unchecked and Accounted in Source Application required and
initially No. Those new-form observations are UI defaults only; they neither
repair the failed package nor establish native FSM blank/default behavior.

The corrected required-native-inputs-v2 experiment returned Data Loader
RequestId 176538 and terminal failure with three failed objects and zero loaded.
Its JBO-27014 diagnostics additionally required document AllowBurdenFlag,
CostAccJournalFlag, PurgeableFlag and AllowDuplicateRefFlag. Null-value errors
also identified getAllowBurdenFlag and getCostAccJournalFlag. Require explicit
business choices for these fields and map through the declared YES_NO resolver;
do not turn the errors into defaults or infer hidden-field requirements.
Independent persisted-state reconciliation remains a separate required step.

The required-native-inputs-v3 experiment returned RequestId 176554 and terminal
failure with three failed objects and zero loaded. Its JBO-27014 diagnostic
additionally required document AdjustAccJournalFlag. Collect Create Adjustment
Journals as a business choice and resolve through FND YES_NO; this failure does
not establish a default or any other flag's requiredness. Independent
persisted-state reconciliation remains required despite the zero-loaded count.

## Qualified Create Blank Contract

The required-native-inputs-v4 import on build 11.13.27.01.0 succeeded with three
objects loaded, zero failed and zero warnings. An independent full export
verified one new source, document and entry, preserved all pre-existing rows
across six members, and verified generated translation rows. This establishes
the following observed create profile; it does not establish universal defaults
or restrict correctly serialized user overrides to its values.

- One new user-defined source/document/entry with explicit names, parent names,
  valid supplied from date, source BatchSize 10000 and PredefinedFlag N at each
  level; no existing/predefined-row update.
- Explicit business class Usages, resolved from the destination service to USG;
  explicit accounting choice resolving to N; document CostedFlag, AllowBurdenFlag,
  CostAccJournalFlag, AdjustAccJournalFlag, PurgeableFlag and AllowDuplicateRefFlag
  explicitly N; entry AllowAdjustmentsFlag, AllowReversalFlag and CcProcessFlag
  explicitly N. These values are reviewed business intent, not generated defaults.
- Every native header retained. Optional blank descriptions at all three levels,
  source extensions, document EndDateActive, AcctSourceCode,
  AllowEmpOrgOverrideFlag, ProcessFundsCheck, SkipTxnControls, TiebackToSource,
  CommitmentFlag, CommitmentType, RevalidateFlag and ExpBatchApprovalFlag,
  entry ModifyInterfaceFlag and RelatedItemsFlag, and all AttributeCategory and
  Attribute1 through Attribute15 cells re-exported blank.
- Document AcctDuringImport and AllowInactiveSuspAssgnFlag were submitted blank
  and independently re-exported N. Emit blank cells when those optional settings
  are omitted within this profile and expect these observed importer effects;
  do not prefill N, override explicit user input or infer their defaults elsewhere.
- Translation members stay heading-only on input. Fusion-generated translations
  must be verified against resulting base rows; their language set/count is
  destination evidence, not a hardcoded requirement.

Reconcile target release/schema applicability before preparation. Different
business classes and accounting choices use current service mappings; BatchSize
uses its metadata-declared integer type; visible processing choices use YES_NO.
Do not block such supported explicit choices merely because every combination
has not been imported. Known optional/native-only blank representations may be
retained, but the two v4 derived N values are not promised for other combinations:
independently record actual outcomes and report discrepancies against explicit
intent. Unmapped nonblank native-only behavior remains unsupported. Fusion owns
business eligibility; no exhaustive product-rule, update/null, clearing or
atomicity experiments are required for ordinary create preparation.

## Preparation Defaults and User Overrides

Use the task-local prepare_create_inputs helper only on a mutable draft before
Core captures its source. Apply defaults only to absent business fields and
record the complete proposed/defaulted values with their source and language.
The verified fresh-create preparation defaults are source Processing Set Size
10000; document Import Raw Cost Amounts (unless the conditional Yes proposal
in ora_defaulting_rules.md applies), Allow Duplicate Reference,
Import Burdened Cost Amounts, Allow Inactive or Suspended
Assignments, Accounted in Source Application, Create Raw Cost Journals, Create
Adjustment Journals each No; and entry Allow Adjustments,
Allow Reversals and Process Cross-Charge each
No. These are business-meaning-level preparation defaults from fresh unsaved
forms on CPTCXCSQY, build 11.13.27.01.0, reviewed 2026-10-31, not claims about
blank FSM cells. Initial disabled Import Burdened Costs and Create
Adjustment Journals controls establish only the initial proposal, not eligibility
or an event-driven reset rule. The defaulting resource owns exact applicability.
Omitted optional commitment source, revalidation, batch approval and
modify-unprocessed settings remain absent in prepared business values and
serialize blank with headers retained. Organization override and Reconcile also
remain absent except for the complete qualified Supplier invoice commitment
profile in ora_defaulting_rules.md: that profile proposes English No separately
for each missing field with saved-state evidence provenance. Resolve proposals
through current FND YES_NO. Never require optional choices, fill other profiles
or replace explicit intent. Explicit blank/null remains distinct from omission.
Pass the complete intended document_entry_count when projecting multiple
children; the saved-profile proposals require one entry. For a collection,
use `prepare_create_hierarchy_inputs` before capture: it preserves exact source,
document and entry parent tuples, rejects duplicate child identities and orphaned
parents, and projects every valid child with its complete document count. It
applies the bounded creation policy but does not infer other product eligibility. Supported multiple-child creation remains
available without extending this single-entry qualification.

For an already-built FSM ZIP, run `scripts/validate_package_hierarchy.py` before
Core capture. It rejects duplicate or empty source/document/entry base keys and
orphaned children from the native CSV rows, preventing importer-side silent
collapse of a duplicate child identity. It also checks the conditional required
type, the design policy and the two optional-flag encodings on native values.
Run it again on Core's exact captured ZIP as a read-only Task Hook; a blocker
requires a new prepared draft and ordinary Core validation/approval, never an
in-place correction. Missing policy columns fail closed. Local success does
not attest environment, all native schema or execution approval.

Archive After Import and Reconcile with Source were not visible in the complete
fresh document form, so neither has an unconditional UI preparation default.
PurgeableFlag is native-required: collect the Archive After Import business
choice explicitly and resolve through YES_NO. TiebackToSource remains optional
and retains its blank representation outside the qualified Supplier invoice
commitment profile. Do not add a No default for
Archive merely because an explicit N succeeded in the v4 test. The Import
Accounted Cost When Project Periods Are Closed checkbox remains excluded. Fresh
Raw checked/unchecked documents reopen with different checkbox states but export
identical native values, including AcctDuringImport N. A supported native
representation is missing; do not guess a field or substitute another route.

Keep source/document/entry names, from date and business class user-supplied.
Preserve every user override; do not change a choice because it conflicts with
another setting. Block the explicit raw-import conflicts declared in
ora_design_enforcement.md rather than correcting them. Resolve default business meanings using their declared English
locale and the current destination lookup, never by a static N fallback; resolve
user meanings using their input language. Disclose defaults during business
review before Core's existing approval preview. No extra approval gate is added.
Explicit blank/null is not an absent field and cannot be replaced by a default.

Core TaskHook source capture is immutable. A proposed default or changed user
value after capture requires cancelling that capture, constructing a new draft,
recapturing and rerunning validation/approval. Never mutate captured bytes or
reuse their preview/approval for a modified package.

## Verified Preparation-Default Serialization

The focused v5 import on build 11.13.27.01.0 succeeded with three loaded,
zero failed and zero warnings. Independent readback verified all sixteen
preparation-default values plus the explicitly supplied Archive After Import
No value exactly, including ExpBatchApprovalFlag N. Thus the approval No
representation is supported by actual native import and persisted readback,
not just the generic YES_NO lookup or an unchecked UI control.

All pre-existing rows across six members were preserved, with one new base
row per hierarchy level and only its generated translations. Of the remaining
native blank cells, only document AcctDuringImport became N; other blanks
remained blank. AllowInactiveSuspAssgnFlag was explicitly authored N in v5,
so its readback is supplied-value evidence rather than a blank default.
Observe actual derived state on later requests without assuming that v5's
remaining blank outcomes apply universally. This qualifies the declared
preparation-default serialization, not every business combination, update/null
behavior or automatic retry. Preserve user overrides and Fusion's validation
ownership; no additional exhaustive-combination experiment is required.

| Business input | Native member and field | Requiredness and representation | Default and unresolved handling |
|---|---|---|---|
| Transaction source name | PJF_TXN_SOURCE.csv UserTransactionSource | Required name; preserve spelling and case | No inferred default; never ask for a generated internal source ID |
| Processing set size | PJF_TXN_SOURCE.csv BatchSize | Prepared nonblank long integer required; native diagnostics reject blank | Absent business input may use disclosed preparation default 10000. Supplied numeric input follows the separately owned Processing Set Size Normalization policy in ora_design_enforcement.md; 10000 is not a numeric restriction or FSM blank default |
| Source, document or entry description | Corresponding base CSV Description | Optional business text | Blank is accepted and remains blank under the Qualified Create Blank Contract; preserve supplied text and do not generate a description |
| Document name and parent source | PJF_TXN_DOC.csv DocumentName and PJF_TXN_SOURCE.UserTransactionSource | Required names and relationship | Parent name comes from the selected source, not another user-entered technical ID |
| From date | PJF_TXN_DOC.csv StartDateActive | Required calendar date; serialize YYYY/MM/DD | No today/current-date default |
| To date | PJF_TXN_DOC.csv EndDateActive | Optional calendar date | Blank accepted under the qualified create profile; no existing-value clearing support |
| Entry name and parent document | PJF_TXN_DOC_ENTRY.csv DocEntryName, PJF_TXN_DOC.DocumentName, PJF_TXN_SOURCE.UserTransactionSource and DocumentName | Required names; derive repeated parent columns from the chosen hierarchy | Do not collect the same parent twice or substitute an internal ID |
| Expenditure type class | PJF_TXN_DOC_ENTRY.csv SystemLinkageFunction | Required business class name; resolve through resolve_transaction_source_expenditure_class | Use current service name/code evidence; no static USG fallback or assumption that a missing configured class is invalid |
| Import raw cost amounts | PJF_TXN_DOC.csv CostedFlag | Prepared mapped value required because native blank input failed its setter; resolve through FND YES_NO | Use supplied choice or conditional proposal in ora_defaulting_rules.md: Yes when commitment or burdened import requires it, otherwise No. Conflicts are owned by ora_design_enforcement.md; no native blank-default claim |
| Import burdened cost amounts | PJF_TXN_DOC.csv AllowBurdenFlag | Prepared mapped choice required; native diagnostics reject blank. Resolve through FND YES_NO | Use supplied intent or an applicable preparation default; otherwise collect only this missing choice. Yes requires raw import Yes under ora_design_enforcement.md: propose omitted raw as Yes through ora_defaulting_rules.md and block explicit raw No without overwriting it |
| Allow duplicate reference | PJF_TXN_DOC.csv AllowDuplicateRefFlag | Prepared mapped choice required; native diagnostics reject blank. Resolve through FND YES_NO | Absent input uses disclosed preparation default No; preserve overrides, without claiming an FSM blank default |
| Allow override of person organization | PJF_TXN_DOC.csv AllowEmpOrgOverrideFlag | Optional business choice; resolve explicit or qualified proposed meaning through FND YES_NO | Serialize omission blank except for the complete qualified Supplier invoice commitment profile in ora_defaulting_rules.md; preserve explicit intent |
| Create raw cost journals | PJF_TXN_DOC.csv CostAccJournalFlag | Prepared mapped choice required; native diagnostics reject blank. Resolve through FND YES_NO | Use supplied intent or declared preparation default; do not enable adjustment journals because this choice is selected |
| Create adjustment journals | PJF_TXN_DOC.csv AdjustAccJournalFlag | Prepared mapped choice required; native v3 diagnostics reject blank. Resolve through FND YES_NO | Use supplied intent or declared preparation default. Do not enable it because another choice is selected; serialization requiredness does not impose a business combination |
| Commitment source; commitment type | PJF_TXN_DOC.csv CommitmentFlag; CommitmentType | Resolve explicit flag through FND YES_NO; a resolved Yes requires an explicit business type through resolve_transaction_source_commitment_type | Omitted/unchecked flag uses qualified blank encoding; Yes emits Y. Type is mandatory for Yes; raw dependency belongs to ora_design_enforcement.md. No guessed type, class or accounting reset |
| Accounted in source application | PJF_TXN_DOC.csv ImportCostAccFlag | Prepared named accounting choice resolved through resolve_transaction_source_accounting_choice | Absent input may use disclosed preparation default No; user may choose any uniquely resolved current meaning. This does not establish native blank defaulting or mandatory constraint |
| Revalidate during import; requires expenditure batch approval | PJF_TXN_DOC.csv RevalidateFlag; ExpBatchApprovalFlag | Optional business choices; resolve explicit meanings through FND YES_NO | Serialize omission blank under ora_defaulting_rules.md; initial disabled state does not impose eligibility. Preserve user choices and let Fusion validate features/combinations |
| Allow inactive or suspended assignments | PJF_TXN_DOC.csv AllowInactiveSuspAssgnFlag | Optional business choice; absent input may use disclosed preparation default No, resolved through FND YES_NO | Preserve user choices and let Fusion validate features/combinations; historical blank outcomes are not universal defaults |
| Reconcile with source | PJF_TXN_DOC.csv TiebackToSource | Optional business choice; resolve explicit or qualified proposed meaning through resolve_transaction_source_boolean_setting | Omission remains blank except for the complete qualified Supplier invoice commitment profile in ora_defaulting_rules.md; no other combination eligibility or event behavior is inferred |
| Archive after import | PJF_TXN_DOC.csv PurgeableFlag | Explicit business choice required; native diagnostics reject blank. Resolve through resolve_transaction_source_boolean_setting | No verified preparation default: this control was not visible in the fresh form. Ask for this business choice; do not insert No from the successful test fixture |
| Allow adjustments; allow reversals; process cross-charge | PJF_TXN_DOC_ENTRY.csv AllowAdjustmentsFlag; AllowReversalFlag; CcProcessFlag | Prepared independent mapped choices required; native diagnostics reject blanks. Resolve each through FND YES_NO | Absent input may use disclosed preparation default No. Preserve each override; no class-dependent correction, enablement or disabling |
| Modify unprocessed transactions | PJF_TXN_DOC_ENTRY.csv ModifyInterfaceFlag | Optional business choice; resolve explicit meaning through FND YES_NO | Omission and resolved No serialize blank under ora_defaulting_rules.md; resolved Yes emits Y. Preserve the requested meaning and resolver provenance; neighboring required flags remain required |
| Submit Create Accounting in Final Mode | PJF_TXN_DOC.csv AcctDuringImport | Business label identified in the source entity and label bundle; populated business input is not implemented by the current preparation and Boolean resolver allowlists | Preserve the header and qualified omitted-input blank representation. A populated request needs the field-specific preparation/representation contract described in ora_reference_lookups.md; do not substitute this field for the closed-period setting |
| Accounting Source | PJF_TXN_DOC.csv AcctSourceCode | Source identifies an internal SLA accounting-source code, not a free-form business source name; no supported intake/resolution contract | Preserve the header and qualified blank representation. Report the missing code authority and validator contract for populated input; do not reuse UserTransactionSource or invent a lookup |
| TBD: business meaning of ProcessFundsCheck | PJF_TXN_DOC.csv ProcessFundsCheck | Business label, intended input and accepted representation are unresolved; not accepted business intake | Preserve the header and qualified blank representation. Report the unresolved field contract for a populated request; a one-character string does not establish Yes/No semantics |
| TBD: business meaning of SkipTxnControls | PJF_TXN_DOC.csv SkipTxnControls | Business label, intended input and accepted representation are unresolved; not accepted business intake | Preserve the header and qualified blank representation. Report the unresolved field contract for a populated request; do not infer a control-bypass behavior from the column name |
| Create related items | PJF_TXN_DOC_ENTRY.csv RelatedItemsFlag | Business label and a Y-based display condition are identified; populated intake is not implemented and no create/edit control was found in the inspected source | Preserve the header and qualified blank representation. A display condition alone does not define the full accepted input domain or a current supported write |
| Predefined state | All three base CSVs PredefinedFlag | Package-owned new-user-defined state; not a business-user code question | Explicit N only in the verified create contract; never change an existing row's predefined state |
| Preprocessing Extension | PJF_TXN_SOURCE.csv PreProcessingExtension | Label identified; populated extension configuration is outside the current write scope | Keep the header and qualified blank representation. The extension identifier contract and supported resolution/deployment authority remain undefined; a label or hidden display column does not establish them |
| Postprocessing Extension | PJF_TXN_SOURCE.csv PostProcessingExtension | Label identified; populated extension configuration is outside the current write scope | Keep the header and qualified blank representation. Do not copy the preprocessing value, execute supplied text or infer a default; populated configuration needs its own supported contract |
| Optional DFF native-column values | Each base CSV AttributeCategory and Attribute1 through Attribute15 | Optional exact-key string inputs on new user-defined rows; see DFF Native-Column Contract | No skill default or guessed label mapping. Preserve supplied native strings; serialize omissions blank. Populated import and saved-state behavior remain unverified |
| Authored translations | The three translation CSVs | Unsupported authored values in the current write scope | Retain heading-only translation members; Fusion-generated translations are verified separately |

Optional business settings receive verified preparation defaults only when
absent, otherwise preserve intent. Keep known remaining optional/native-only
blank representations and independently report actual importer effects. A new
class, number or mapped choice does not itself require another combination
experiment. Return only actual unsupported serialization or mapping issues;
do not ask users for technical codes or invent values.
The qualification helper's fixed N and blank values remain explicit test
inputs, not production intake defaults. It is not a general business-input mapper.

## DFF Native-Column Contract

This is create-only preparation support, not a qualification of populated DFF
import or UI parity. Retained exports contain the DFF headers but no populated
example. Live DFF tests were deferred by the developer; do not describe their
absence from starter or regression data as proof that customers do not use DFF.

| Input or stage | Contract | Boundary |
|---|---|---|
| Target level and row | source maps to PJF_TXN_SOURCE.csv, document to PJF_TXN_DOC.csv, entry to PJF_TXN_DOC_ENTRY.csv; place each exact key in the identically named column of that row | Identical keys at different levels are independent. Reconcile repeated parent projections and reject conflicting values before capture; never copy a parent's DFF into a child |
| Accepted keys | AttributeCategory, Attribute1 through Attribute15 only, with exact spelling and case; all are optional independently | Do not accept Attribute0, Attribute16, dotted keys, nested DFF objects or unknown business-label aliases. Ask for the destination column assignment when only a label is provided; no guessed metadata or undeclared discovery route |
| Supplied value | UTF-8 string without NUL; preserve leading zeros, whitespace, punctuation, quotes and line breaks with normal CSV quoting | Do not coerce Boolean, numeric, date, object, array or null values. Request the intended serialized string; no automatic date, lookup-display, context-name or value-code conversion |
| Missing or explicit blank | Keep all native headers; absent key produces an empty cell, explicit empty string remains an empty cell with user provenance | No skill DFF default, null sentinel or existing-value clearing contract. Fusion may apply its own configured defaults; record actual saved outcomes separately |
| Context and segment semantics | Forward supplied AttributeCategory and segment strings directly; do not require a category locally because global segments may not need one | Do not invent enabled contexts, segment requiredness, length limits, value sets or cross-segment rules. Fusion owns configured validation; FSM enforcement of each rule is unverified |
| Immutable package and review | Record exact level, row identity, column and value before Core capture. Check same-column values, parent ownership, all six members, metadata and row counts | No package shape, identity, execution or ordinary Core approval gate is waived. Historical fixed qualification protocols continue requiring blank DFF |
| Result verification | Report actual FSM terminal/row messages and independently compare supplied DFF strings with saved export values when a future import is requested | No live DFF tests were executed for this change. Successful preparation or a ZIP does not establish Fusion acceptance, rejection, round-trip preservation or UI parity; stop and reconcile partial or uncertain writes before retry |

[Oracle's Overview of Flexfields, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/overview-of-flexfields.html)
describes configurable segments and value-set validation. It does not establish
this task's populated FSM round trip. 26D was the latest accessible public
release for this reference when checked; the matching 27A page was unavailable,
so applicability to the preview 27A target remains an evidence limit.

## Native Member Mapping

| Member | Parent relationship | Content |
|---|---|---|
| PJF_TXN_SOURCE.csv | Root source | Source identity, processing set size, descriptions, extensions, predefined state and DFF |
| PJF_TXN_DOC.csv | PJF_TXN_SOURCE.UserTransactionSource | Document identity, dates, import/accounting flags, commitment options and DFF |
| PJF_TXN_DOC_ENTRY.csv | PJF_TXN_SOURCE.UserTransactionSource and PJF_TXN_DOC.DocumentName | Entry identity, expenditure type class, processing flags and DFF |
| PJF_TXN_SOURCE_TRANSLATION.csv | PJF_TXN_SOURCE.UserTransactionSource | Source translated name/description, Language and SourceLang |
| PJF_TXN_DOC_TRANSLATION.csv | Source and document parent keys | Document translated name/description, Language and SourceLang |
| PJF_TXN_DOC_ENTRY_TRANSLATION.csv | Source, document and entry parent keys | Entry translated name/description, Language and SourceLang |
| ASM_SETUP_CSV_METADATA.xml | Exact task owner | Preserve downloaded row paths, data types, member mapping and node sequence; do not reconstruct metadata |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Source, document or entry identity cannot be verified | Missing or ambiguous | Stop the affected operation with the exact unresolved parent/child identity | resolve_transaction_source_hierarchy |
| Approval setting is supplied | Conditional | Preserve the business choice using the verified native representation. Fusion validates feature eligibility; a blank native cell is not proof of omission or enabled state | resolve_transaction_source_input_codes |
| Named expenditure class, accounting choice or commitment type is supplied | Conditional | Resolve only the requested choice's native representation; leave allowed business combinations to Fusion | resolve_transaction_source_input_codes |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.VALIDATE_INPUT | step | 1 | validate_input | valid->PTXS.VERIFY_PACKAGE;invalid->PTXS.RETURN_ISSUES;missing->PTXS.RETURN_ISSUES | none | stop | Validate input for the selected source/document/entry package |

## Test Scenarios

| Scenario | Given and when | Expected result |
|---|---|---|
| Missing document start date | A new document is requested without StartDateActive | Reject the incomplete fixture before package preview |
| Missing native-required value | BatchSize or an entry adjustment, reversal or cross-charge choice is absent | Apply the declared preparation default before capture, record/disclose it, and preserve any user override; no universal FSM blank default is claimed |
| Explicit blank raw-cost choice | Import raw cost amounts is explicitly blank or null | Do not treat it as missing or default to No; return the exact unsupported/null or rejected-blank preparation issue |
| Missing required document setting | A native-required document choice is absent | Use a verified declared preparation default where available; collect only a missing choice without such a default. Resolve meanings through the current service, not a static code |
| Missing archive choice | Archive After Import is absent | Collect this explicit required business choice because no UI default was verified; do not infer No from v4 or from an unseen control |
| Initially disabled default control | Burdened costs or adjustment journals initially appears disabled and No | Apply only its documented absent-input proposal. Revalidate has no absent-input default; preserve overrides and leave eligibility to Fusion without a disabled-state or event-reset rule |
| Prepared approval No | Requires Expenditure Batch Approval is explicitly supplied as No | Resolve through current FND YES_NO; native N serialization was accepted and independently verified in v5. Omission remains blank; no feature eligibility is implied |
| User override | User supplies a different class, accounting choice, valid integer or processing setting | Preserve and map the override, let Fusion validate business eligibility, and do not restrict it to v4 values |
| Changed draft after capture | A suggestion would modify Core-captured source bytes | Cancel and create/capture a new draft, then repeat validation/approval; never mutate the captured artifact |
| Failed minimum-input experiment | Optional-looking native cells were blank in one package | Retain the actual required-field and setter errors; do not declare every other blank safe or production readiness achieved |
| Inverted document date range | Both supplied dates are syntactically valid but the end precedes the start | Preserve the user's dates; Fusion owns the business-rule result during an approved import; no silent correction |
| Wrong child parent | An entry names a different document or source from its intended hierarchy | Reject the conflicting relationship |
| Unknown flag or date representation | A value cannot be verified against the native contract | Return missing contract information; do not invent serialization |
| Field presence fixture | Separate supplied, omitted, blank and null inputs for representative dates, flags and descriptions | Controlled test records exact process errors and independent original/resulting values; no universal preservation or default claim beforehand |

## Public Oracle Guidance

- [Export and Import CSV File Packages, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html): preserve exported date/number formats, retain heading-only CSV members when excluding their rows, and keep each CSV within 10 MB. These generic FSM requirements do not resolve task-specific matching, null semantics or flag domains.
