# Reference Lookups

All reference operations are read-only. Resolve authority, route and target through the active FSCR workflow before any external request. No direct setup REST resource has been established for this task. A failed read is not an absent row.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_transaction_source_boolean_setting | A supplied or documented missing-only defaulted Yes/No business meaning maps to a supported document or entry flag | Exact target, request language, lookup evaluation date, business meaning and supported native member/field pair from the input contract | GET /fscmRestApi/resources/11.13.18.05/genericLookupsLOV through core.fusion-api.rest-api-client; finder=LookupTypeFinder;ApplicationCode=FND,LookupType=YES_NO,ActiveDate=<YYYY-MM-DD>; fields=ApplicationCode,LookupType,LookupCode,Meaning; onlyData=true; limit=100; offset=0, completing all contiguous pages until hasMore=false | ApplicationCode, LookupType, LookupCode, Meaning, count, offset, hasMore | Use scripts/resolve_boolean_setting.py for its exact member/field allowlist, complete response validation and unique normalized Meaning match. lookup_code must be Y or N. For CommitmentFlag and ModifyInterfaceFlag only, resolved N produces blank native_value under ora_defaulting_rules.md. ImportCostAccFlag, PredefinedFlag and native-only fields are excluded | Write native_value to the selected flag; retain lookup_code, serialization, business meaning, user/default provenance and acquisition evidence | Missing, ambiguous, malformed, partial or unsupported responses stop mapping. Resolve proposals through the lookup; no Boolean coercion, static fallback or automatic adjustment of another supplied field |
| discover_transaction_source_field_lookups | Explicit read-only authoring qualification of expenditure-class and commitment lookup identities | Selected CPTCXCSQY qualification target, candidate lookup names and public lookup collection contract | GET /fscmRestApi/resources/11.13.18.05/genericLookupsLOV through core.fusion-api.rest-api-client; q=LookupType LIKE '%LINKAGE%' OR LookupType='PJC_CMT_LINE_TYPE'; fields=ApplicationCode,LookupType,LookupCode,Meaning; onlyData=true; limit=100; offset=0, following hasMore until false with a 1000-row qualification bound | ApplicationCode, LookupType, LookupCode, Meaning, count, offset, hasMore | Return candidate code/meaning groups only. A suggestive name or observed overlap does not prove the FSM field binding; independently reconcile setup UI/native fields before selecting a runtime resolver | Candidate lookup identities and code/meaning evidence; no automatic validity, default or ready result | Failed or incomplete reads stop discovery. Empty or ambiguous candidates remain unresolved; do not guess a type, alter lookup access security or perform writes |
| resolve_transaction_source_expenditure_class | Expenditure type class is supplied as a business name | Exact target and release, request language, requested class name | Local Seeded Expenditure Class Mapping below. For an unmatched name, use the same target's GET /fscmRestApi/resources/11.13.18.05/expenditureTypes through core.fusion-api.rest-api-client with the request language | SystemLinkageFunctionName and SystemLinkageFunction in the fallback response, with count, offset and hasMore | Apply the match order and evidence rules under Seeded Expenditure Class Mapping | Write the resolved code to PJF_TXN_DOC_ENTRY.csv SystemLinkageFunction and record the authority and evidence before capture | Hold the affected draft on missing, malformed, failed or conflicting evidence and report the unresolved class |
| resolve_transaction_source_commitment_type | Commitment type is supplied as a business meaning | Exact target, requested meaning, request language, lookup evaluation date and lookup type PJC_CMT_LINE_TYPE | GET /fscmRestApi/resources/11.13.18.05/genericLookupsLOV through core.fusion-api.rest-api-client; finder=LookupTypeFinder;LookupType=PJC_CMT_LINE_TYPE,ActiveDate=<YYYY-MM-DD>; fields=ApplicationCode,LookupType,LookupCode,Meaning,Description; onlyData=true; limit=100; offset=0, completing contiguous pages until hasMore=false | ApplicationCode, LookupType, LookupCode, Meaning, Description, count, offset, hasMore | Complete unique type/application/code evidence and exactly one normalized Meaning match; use scripts/resolve_commitment_type.py. PJC_COMMITMENT_TYPE is an unrelated source classification and must not be substituted. No implicit External or Any other commitment transaction alias | Returned LookupCode to PJF_TXN_DOC.csv CommitmentType, current Meaning and acquisition evidence | Failed, malformed, partial, missing or ambiguous reads stop mapping. Request a current business meaning rather than a technical code; never default to External, modify lookup security or infer that every code is eligible for every document |
| verify_transaction_source_package | Before package validation or import planning | PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS, exact target, selected project and Project Costing Base ownership | Through shared.setup-export.task-level-export: select the exact catalog task and target; template/spec uses setupTaskCSVTemplateExports, explicitly requested current setup data uses setupTaskCSVExports; follow its ProcessId polling/download contract and store under the selected project's exports/project-financial-management/project-costing-base/manage-project-transaction-sources/ | Six CSV member names, exact headers, ASM task ownership, nested row paths and node sequence | Require exact parent task ownership and source/document/entry/translation schema; a catalog Y flag establishes eligibility only | Native package identity, schema, checksum and target release | Missing or failed acquisition blocks package construction; conflicting ownership or schema is rejected |
| resolve_transaction_source_hierarchy | Before classifying the requested hierarchy against the target baseline, and on a separately requested post-import verification | Explicit source name, document name and entry name; exact target and project; requested intended field values | Through shared.setup-export.task-level-export: request an unfiltered current setup-data export for PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS using setupTaskCSVExports; follow that skill's ProcessId polling/download contract and persist the native ZIP under the selected project's exports/project-financial-management/project-costing-base/manage-project-transaction-sources/ | PJF_TXN_SOURCE.csv: UserTransactionSource, PredefinedFlag and requested source fields; PJF_TXN_DOC.csv: PJF_TXN_SOURCE.UserTransactionSource, DocumentName, PredefinedFlag and requested document fields; PJF_TXN_DOC_ENTRY.csv: PJF_TXN_SOURCE.UserTransactionSource, PJF_TXN_DOC.DocumentName, DocEntryName, PredefinedFlag and requested entry fields; ASM task/target identity | Apply Hierarchy Reconciliation below to the complete verified export; this is an export readback contract, not proof of importer matching or upsert behavior | Exact exported hierarchy, per-level match count and existing/predefined state, identities absent from this export, requested original/resulting values and export evidence reference | Failed or incomplete export is failed, never absence; no exact match is missing only after complete export validation; duplicate, conflicting or potentially normalized identity is ambiguous; stop the affected operation |
| discover_transaction_source_approval_feature | Read-only contract qualification before selecting an approval-feature code | Selected target and Project Financial Management expenditure-batch approval intent | GET /fscmRestApi/resources/11.13.18.05/features through core.fusion-api.rest-api-client with fields=FeatureCode,FeatureName,FeatureType,EnabledFlag,SelectedChoices,ObsoleteFlag; q=FeatureName LIKE '%Expenditure%' OR FeatureName LIKE '%Cost%Approv%' OR FeatureName LIKE '%Approv%Cost%'; onlyData=true; limit=100; offset=0, incrementing by returned page size until hasMore=false | FeatureCode, FeatureName, FeatureType, EnabledFlag, SelectedChoices, ObsoleteFlag | Collect candidates only. Require an unambiguous Project Financial Management expenditure-batch approval feature consistent with Oracle guidance before pinning its returned FeatureCode; no name substring, flag presence, empty result or frozen choice proves approval readiness | Candidate feature identity and observed target state; no automatic enablement or ready result | Failed or malformed pages stop discovery; zero or ambiguous candidates leave the approval authority unresolved. Do not guess a code or modify opt-in choices |
| verify_transaction_source_approval_feature | Only an explicitly selected read-only feature diagnosis or contract investigation, not routine input validation | Exact target and feature code ORA_PJC_APPROVE_UNPROCESSED_COSTS | GET /fscmRestApi/resources/11.13.18.05/features through core.fusion-api.rest-api-client; q=FeatureCode='ORA_PJC_APPROVE_UNPROCESSED_COSTS'; fields=FeatureCode,FeatureName,FeatureType,EnabledFlag,SelectedChoices,ObsoleteFlag; onlyData=true; limit=100; offset=0, following hasMore until false | FeatureCode, FeatureName, FeatureType, EnabledFlag, SelectedChoices, ObsoleteFlag | Identify exactly one matching feature and report actual state. The historical enabled-state validator checks FEATURE type, Y enabled, N obsolete and the explicit YES choice; it is not a general pre-import business-rule gate | Observed approval-feature identity and state for diagnosis only | Report missing, duplicate, malformed or disabled state accurately. Do not automatically enable it, alter the business setting, drop a native column or substitute this read for Fusion import validation |
| resolve_transaction_source_accounting_choice | Accounted in Source Application has a supplied or documented preparation-default business meaning | Exact target, requested meaning, lookup type PJF_ACCT_IN_SRC_SYS, request language and lookup evaluation date | GET /fscmRestApi/resources/11.13.18.05/genericLookupsLOV through core.fusion-api.rest-api-client; finder=LookupTypeFinder;LookupType=PJF_ACCT_IN_SRC_SYS,ActiveDate=<YYYY-MM-DD>; fields=ApplicationCode,LookupType,LookupCode,Meaning,Description; onlyData=true; limit=100; offset=0. Pin Accept-Language to that value's recorded meaning language; preparation defaults are English and may need a separate read from localized user values. Follow hasMore with contiguous offsets incremented by the returned count; no AllRows finder substitution | ApplicationCode, LookupType, LookupCode, Meaning, Description, count, offset, hasMore | Complete all pages before matching. Require exact LookupType, one unambiguous ApplicationCode and unique codes. Match Meaning after surrounding-whitespace removal and case folding only; multiple matching meanings block. Use scripts/resolve_accounting_choice.py for the completed pages. No static mapping, fuzzy match or code-as-meaning fallback | Response LookupCode to PJF_TXN_DOC.csv ImportCostAccFlag; retain returned Meaning, lookup type, application identity, request language, date, acquisition time and target evidence reference | Failed, unavailable, malformed, empty, partial or ambiguous reads stop mapping; do not fall back to screenshot constants, change security or enable a lookup. A successful lookup does not prove every code is FSM-import qualified |
| resolve_transaction_source_input_codes | Requested business class, accounting choice or commitment type needs a native representation | Business label, native field, target/release and request language | Delegate accounting choices to resolve_transaction_source_accounting_choice, classes to resolve_transaction_source_expenditure_class, commitment types to resolve_transaction_source_commitment_type and supplied or documented defaulted binary meanings to resolve_transaction_source_boolean_setting. Follow each named resolver's declared authority and workflow | Requested label, resolved code, authority and evidence | Preserve source/document/entry identity names directly. Resolve prepared coded meanings only, including documented defaults. Do not restrict returned values to historical N, USG or a fixed processing size. Complete each declared lookup before interpreting absence | Native field value and evidence; Fusion evaluates product eligibility | Stop the affected preparation on missing or ambiguous resolution. Do not guess a code, use a code as a meaning or invent a lookup type |

## Preparation and Meaning-Language Binding

Before Core captures the source, prepare draft inputs with the task-local
prepare_create_inputs helper and the documented defaults in ora_defaulting_rules.md.
Apply defaults to absent keys and to a blank Archive After Import choice under
its create rule. Preserve the distinction between other blank inputs, null and
supplied values. Users provide business names and choices for standard fields. Optional
DFF intake accepts exact native column keys and already serialized strings
under the input contract; these values are not sent through meaning resolvers.
Resolve the supplied or preparation-defaulted Archive After Import meaning through
FND YES_NO for PurgeableFlag. Missing-only handling for TiebackToSource and
AllowEmpOrgOverrideFlag follows the complete qualified Supplier invoice profile
in ora_defaulting_rules.md; outside it, omissions retain optional blank. Resolve
each proposed No dynamically, preserving every explicit value.

### UI-aligned native encoding and final policy check

The binary resolver still requires a complete current FND YES_NO response and
a unique meaning match. Its result now distinguishes lookup_code from
native_value: for PJF_TXN_DOC.csv CommitmentFlag and PJF_TXN_DOC_ENTRY.csv
ModifyInterfaceFlag only, resolved N emits an empty native_value with
serialization blank_for_unchecked. Retain the business meaning and lookup_code
N in the mapping evidence. A resolved Y still emits Y. Write native_value to
the CSV; never substitute lookup_code. Omitted optional fields need no lookup
and retain blank cells. No other field receives this encoding.

After all meanings are resolved, run scripts/validate_package_hierarchy.py on
the exact native ZIP at PTXS.ENFORCE_DESIGN, including localized supplied
choices. It enforces required commitment type and the bounded policy owned by
ora_design_enforcement.md on canonical native values. Preparation's early
English-meaning checks are not a substitute for this final check. An unresolved
localized dependency requires a corrected draft/proposal before capture, not
an override, a skipped guard or mutation of a captured source.

For each meaning, retain user/default origin and its language. For the declared
REST lookups, pin Accept-Language to that meaning's language, acquiring complete pages
separately when defaulted English No and localized user meanings differ. Reuse pages
only within the same target/type/view/language/date-bound preparation run. Do not
translate a default by guessing or use static N/Y as a fallback. Use the
seeded class and same-target lookup rules below for expenditure classes. A valid
mapping is not restricted to Usages or No; processing size is a
metadata-compatible integer, not a lookup or fixed 10000.

Fresh setup-form observations are authoring provenance for preparation defaults,
not a runtime browser route or permission to navigate Fusion for each request.
Preparation and mapping occur before immutable package capture. Once Core captures
the source, its Task Hook validates but cannot mutate the captured data to apply
defaults. Changed preparation requires cancelling that draft, rebuilding and fresh
Core validation/preview/approval. Fusion owns business combinations and UI event
eligibility; do not implement a second rule engine or reset explicit user choices.

## Verified Mapping Cases

| Native field | User-facing meaning | Verified representation | Boundary |
|---|---|---|---|
| UserTransactionSource, DocumentName, DocEntryName and their native parent-name columns | Source, document and entry names | Exact names | Native package and successful create/readback use names directly; no internal-ID resolver is needed |
| SystemLinkageFunction | Usages | USG | Seeded class mapping, corroborated by prior native create/readback and the setup UI |
| ImportCostAccFlag | Accounted in Source Application | Resolve using current PJF_ACCT_IN_SRC_SYS meanings and codes | The supplied System-level lookup screenshot shows N, R, RN, RB and RNB. It is discovery evidence, never the runtime mapping; no static fallback |
| CommitmentType | Current commitment type meaning | Resolve using current PJC_CMT_LINE_TYPE meanings and codes | Exact destination finder returned six mappings; setup UI Supplier invoice matched the same native document's I value. No implicit External default or guessed alias |
| Supported binary document/entry settings | Explicit business Yes/No meaning | Resolve using the FND YES_NO view and the supported member/field allowlist | Exact FND finder returned two rows; every supported pair resolved. Omission remains distinct from an explicit No |

These cases belong to resolve_transaction_source_input_codes. For accounting choices, acquire the destination lookup on each new preparation
run and reuse it only within the same target/language/date-bound run. The
screenshot is not a reusable runtime cache. A verified code is usable without
proving whether FSM also accepts its label. Preserve names
directly when the native field is name-valued. Do not require a lookup just to
check product combinations, numeric limits or eligibility that Fusion validates.

## Additional Native Field Meanings

Start with an actual destination template column, its ASM XmlNodePath and the
registered service, then trace the service VO's EntityAttrName to its inherited
entity label or the page's bound label resource. A label resource establishes
meaning; it does not by itself establish a complete code domain, a default,
business-name resolution or supported populated input. Preserve this distinction
for the seven fields below, which are already present in the native template.

The supplied 26.10 source registers TransactionSourceService for the same source,
document and entry XML paths as the retained build 11.13.27.01.0 template.
TransactionSourceVO and TransactionDocumentVO project every corresponding native
template leaf reviewed. The following source facts come from their inherited
TransactionSourceEO or TransactionDocumentEO, PjfAllSetupAttrBundle and
the Transaction Source page. Entry meaning/display evidence is from the bundle and
page; the entry service VO and validator implementation were not independently
completed. Reconcile release and destination applicability before expanding a
populated-input contract. These source facts authorize no external request.

| Native member and field | Source-backed business meaning | Source evidence | Remaining populated-input contract |
|---|---|---|---|
| PJF_TXN_SOURCE.csv PreProcessingExtension | Preprocessing Extension | TransactionSourceEO attribute and inherited label; bundle label ending PREPROCESSINGEXTENSION; source-page hidden table column, with no create/edit input found | Current preparation does not accept it. Identifier format, resolution/deployment authority and supported write behavior are TBD; do not treat supplied text as executable code or invent a default |
| PJF_TXN_SOURCE.csv PostProcessingExtension | Postprocessing Extension | TransactionSourceEO attribute and inherited label; bundle label ending POSTPROCESSINGEXTENSION; source-page hidden table column, with no create/edit input found | Current preparation does not accept it. Its own identifier and supported write contract are TBD; never derive it from the preprocessing field |
| PJF_TXN_DOC.csv AcctDuringImport | Submit Create Accounting in Final Mode | TransactionDocumentEO AcctDuringImport maps ACCT_DURING_IMPORT; bundle label ending ACCTDURINGIMPORT; page checkbox binds AcctDuringImport1 and is conditionally rendered through the attribute's Display hint | Business meaning is identified. Current preparation and binary resolver allowlists exclude it; supported input/serialization integration and independent end-to-end saved-state evidence remain incomplete. Do not infer a default from historical blank-to-N results |
| PJF_TXN_DOC.csv AcctSourceCode | Accounting Source | TransactionDocumentEO AcctSourceCode maps ACCT_SOURCE_CODE; bundle describes use internally by SLA and the entity declares validateAcctSourceCode | Validator implementation and authoritative code resolution were not inspected. Accepted business input, value authority and populated representation are TBD. Never map a business transaction-source name into this internal code |
| PJF_TXN_DOC.csv ProcessFundsCheck | TBD | TransactionDocumentEO maps PROCESS_FUNDS_CHECK as a one-character string; no label, default or complete domain was established in the reviewed source | Purpose, business input, code domain, authority and populated write contract are TBD. Do not infer Boolean semantics or add a guessed lookup |
| PJF_TXN_DOC.csv SkipTxnControls | TBD | TransactionDocumentEO maps SKIP_TXN_CONTROLS as a one-character string; no label, default or complete domain was established in the reviewed source | Purpose, business input, code domain, authority and populated write contract are TBD. Do not infer that it skips any specific validation or control |
| PJF_TXN_DOC_ENTRY.csv RelatedItemsFlag | Create related items | Bundle labels ending RELATEDITEMSFLAG and the page's read/display condition RelatedItemsFlag equals Y; no matching create/edit input found | Current preparation and binary resolver allowlists exclude it. Its complete input representation and supported write behavior are TBD; a Y display condition alone is not a full domain or eligibility rule |

These are field-specific authoring gaps for populated requests, not a reason to
reject an ordinary supported create whose omitted fields use the qualified
blank representation. Keep them outside resolve_transaction_source_boolean_setting
until its exact field binding and supported preparation contract are implemented;
do not insert Y/N directly, ask the user for internal codes or disguise an
unimplemented input as a supported choice. Source review and an unchanged
header do not establish import acceptance or saved-state parity. A later
implementation needs the exact mapping/authority, normal Core package gates and
independent result verification; it does not need a second Fusion business-rule
engine or exhaustive combination testing.

### Closed-Period Attribute Distinction

The closed-period checkbox binds ImportInClosedPeriodFlag, whose entity column
is IMPORT_IN_CLOSED_PERIOD_FLAG and label is Import accounted cost when project
periods are closed. It is separate from AcctDuringImport. The reviewed document
service VO and retained native template omit ImportInClosedPeriodFlag; therefore
it is not an alternative name for any of the seven exported columns. Do not add
that column to the package, rename AcctDuringImport or substitute an API property
for a native header. A future supported template must establish its own exact
representation. The checked/unchecked UI pair's unchanged AcctDuringImport N
is consistent with these being different settings, not proof that this exported
column failed to save the closed-period choice.

## Seeded Expenditure Class Mapping

The Fusion 26.10 seed definition supplies these English class meanings and
native system linkage codes. Provenance: `ExpTypeClassSeedDataSD.xml`, lines
34–159, in the Fusion Applications 26.10 source. The table supplies
representations for document entries and does not determine which class
combinations Fusion accepts.

| Seeded class meaning | SystemLinkageFunction |
|---|---|
| Burden Transaction | BTC |
| Expense Reports | ER |
| Inventory | INV |
| Overtime | OT |
| Miscellaneous Transaction | PJ |
| Straight Time | ST |
| Usages | USG |
| Supplier Invoices | VI |
| Work-In-Process | WIP |

1. Require a nonempty business class name without control characters. Compare
   full meanings after trimming surrounding whitespace and case-folding. Do not
   translate, fuzzy-match or accept a native code as a business meaning. When
   exactly one seed row matches, use its code. No expenditure-type read or
   additional class export is required for a seed match. Record the requested
   meaning, language, target and release, resolved code and seed-table provenance.
2. On a seed miss, use the declared read-only REST client workflow for the same
   target and request language. Set `Accept-Language` to the request language.
   Request `fields=SystemLinkageFunctionName,SystemLinkageFunction`,
   `onlyData=true`, `limit=100` and `offset=0`. Follow contiguous pages to
   `hasMore=false`. Acquire the pairs without an exact-name server filter so
   the same trim and case-fold matching applies. Oracle documents both fields
   on the [expenditure types collection](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypes-get.html).
3. Validate the complete pages and resolve the unique normalized name/code pair
   using the task-local `scripts/resolve_expenditure_class.py` mapper. It
   deduplicates repeated pairs across expenditure types. The service exposes
   classes represented on visible expenditure types. An absent pair leaves the
   class unresolved. A task export's class code, entry name or description
   cannot establish the class meaning. Missing, malformed, failed or conflicting
   evidence holds package preparation. Report the unresolved class.
4. For either successful match, write the native code to `SystemLinkageFunction`
   in `PJF_TXN_DOC_ENTRY.csv` before capture. Preserve the authority and evidence
   reference in the preparation record and continue the existing FSM validation
   and approval workflow.

## Binary and Commitment Service Qualification

Oracle's [26D profile-option guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/create-and-edit-profile-options.html)
identifies the YES_NO lookup as a meaning/code source. Its use here is limited
to the explicitly named binary flags whose native fields and N/Y representation
are established by this task's schema, exported settings and UI control mapping.
The finder pins ApplicationCode FND because an unqualified YES_NO request on
the qualification target returned both AU and FND view rows. This source binding
comes from the documented FND_LOOKUPS source; do not merge or pick between lookup
views by row order. It does not turn every native field containing Flag into a Boolean. Lookup
resolution establishes representation, not whether Fusion accepts a particular
combination of settings; that remains importer-owned validation.

The [26D commitments contract](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectcommitments-get.html)
identifies PJC_CMT_LINE_TYPE for commitment document meanings and distinguishes
PJC_COMMITMENT_TYPE for Internal/External source classification. Read-only
destination discovery returned six PJC_CMT_LINE_TYPE code/meaning pairs.
A previously inspected setup document displayed Supplier invoice and the same
tuple's independent native export contained CommitmentType I, matching that
lookup pair. Preserve this binding evidence; it does not establish a native
default or eligibility of every commitment type for every setup document.
Do not alias old documentation labels to current lookup meanings automatically.

The exact commitment LookupTypeFinder request also completed successfully with
six rows and the FND lookup view. All current meanings resolved through the
commitment mapper. The FND-pinned YES_NO finder returned exactly two rows,
which resolved through every supported member/field pair. These observations
qualify service acquisition and representation, not arbitrary business
combinations or omitted-field defaults.

## Historical v4 Blank Observations and Normal Readback

The v4 result on build 11.13.27.01.0 completed with three loaded, zero failed
and zero warnings. Independent export 300104806776054 preserved all existing
rows across six members, found one new base row at each hierarchy level and
only its generated translations. The original task-owned check is retained in
the project as minimum-input-v4-readback-check.json. In that experiment only,
document AcctDuringImport and AllowInactiveSuspAssgnFlag were submitted blank
and re-exported N, while all other blanks stayed blank. These observations are
not fixed expected outcomes for other business choices.

For normal creates, compare every prepared explicitly authored value exactly,
including values produced by documented preparation defaults and current lookup
resolution. Record actual native-only blank outcomes and server-derived values,
reconciling them with the current plan and reporting unexplained drift; do not
require the historical two N outcomes universally. Verify generated translation
parents/names/descriptions and actual language rows, and protect every pre-existing
row across all six members. A terminal success alone does not prove persistence.

## Verified Prepared-Defaults v5 Readback

The prepared-defaults package completed as RequestId 176671, native request
176672 and FSM migration 300104808766292 with three loaded, zero failed and
zero warnings. Independent export 300104808766305 preserved every pre-existing
row across six members, verified one new source/document/entry and only their
derived translations, and found no unexpected additions. The project retains
preparation-defaults-v5-readback-check.json as the original comparison evidence.

All sixteen authored preparation-default values and the explicit Archive after
import No setting matched their independently exported native values exactly.
Explicit ExpBatchApprovalFlag N was observed N, resolving native acceptance for
that prepared No setting. Of the remaining blank cells, only AcctDuringImport
became N; every other blank remained blank. Actual translation languages were
KO/US with two rows per level, not fixed runtime requirements.

Preserve these as package-specific observations. Runtime still resolves current
meanings in their recorded languages and compares every authored mapped value
exactly, including missing-only defaults prepared before capture. Record actual
unmapped/blank server outcomes rather than forcing v4 or v5 results on other
choices. No No/Usages/10000 intake restriction, exhaustive business-combination
qualification or reusable import approval follows from this result.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Task catalog or target metadata denies CSV eligibility | Stop the CSV route; do not substitute another loader or direct REST operation |
| Native CSV metadata names a source, document or entry parent | Preserve that nested parent relationship; translated names do not replace base parent identities |
| Reference authority, request or match rule is undocumented | Keep its canonical contract as TBD; do not invent an endpoint or treat supplied names as a confirmed target match |
| Independent readback follows a load | Compare affected source, document and entry identities and intended fields; a process status alone is insufficient |

## Accounting Lookup Read Contract

Oracle's [26D generic lookup GET contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookupslov-get.html)
defines LookupTypeFinder, its LookupType and ActiveDate variables, pagination,
and the requested code/meaning/application fields. The user-supplied lookup
screen establishes the PJF_ACCT_IN_SRC_SYS type and its accounting meaning.
The generic route avoids inferring standard/common lookup storage from a UI
module label.

The caller must select the existing Core read route under the active project
workflow and verify destination, permissions, acquisition success, language and
freshness. The task-local resolver only checks acquired response pages and
returns a field mapping; it has no HTTP, authentication or write capability.
Read-only qualification on CPTCXCSQY completed with HTTP 200 and one complete
page of five codes. Every returned meaning resolved through the task-local
mapper. The service reported ApplicationCode FND; this identifies a lookup
view, not an inferred PJF owner. Re-read the selected destination during a new
preparation run rather than treating these observed values as a static domain.
Lookup data does not establish mandatory fields, defaults or every FSM field's
accepted representations. Never change REST access security as a mapping fallback.

## Public Feature Read Contract

Oracle's [26D Features endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-features.html)
declare the collection and item GET routes. The [feature response contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-fscmrestapi-resources-11.13.18.05-features-featurecode-get.html)
defines FeatureCode, FeatureName, FeatureType, EnabledFlag and SelectedChoices.
These establish metadata discovery, not the task-specific identity or the meaning
of a particular feature choice. Discovery is diagnostic metadata, not a business-rule prerequisite.

Live contract qualification on the selected build returned the exact
ORA_PJC_APPROVE_UNPROCESSED_COSTS feature and its YES choice, with FEATURE type,
EnabledFlag Y and ObsoleteFlag N. This identifies the read contract; reusable
diagnosis must re-read each destination and must not hardcode the observed
enabled state. The separate ORA_PJC_REVIEW_APPROVE_PROJECT_COSTS_INTERNAL
feature describes REST API availability and is not the same feature.
The task-local validate_approval_feature function in
scripts/validate_qualification.py checks the completed exact-code response
without making a request. It does not establish target identity or freshness;
the caller must complete those checks through the active workflow. A malformed,
partial, duplicate, disabled, obsolete or conflicting response cannot pass that
specific enabled-state check. Routine preparation does not call this helper to
duplicate Fusion feature-eligibility validation.

## Hierarchy Reconciliation

This section belongs to resolve_transaction_source_hierarchy. It defines how to
read the native export, not how Fusion matches an inbound import. A baseline
row is evidence of existing setup; absence in a complete export is not proof
that an import will create rather than reject or normalize the supplied name.

| Situation | What Happens |
|---|---|
| Acquire baseline or requested readback | Use a newly completed, unfiltered export from the selected target and exact parent task. Verify downloaded ZIP integrity, ASM task and environment identity, expected native members and required headers before consuming rows. Preserve checksum, export ProcessId, acquisition time and source reference. Do not reuse another target's export or a template as setup data. |
| Read CSV records | Use CSV parsing with declared headers and UTF-8 BOM handling; do not split lines or commas manually. Preserve field values including blank cells. Read all rows of the three base members before classifying an identity; translation rows cannot substitute for a base row. |
| Source identity | Match the requested source exactly against PJF_TXN_SOURCE.csv UserTransactionSource. The export comparison key is the one-element source-name tuple. |
| Document identity | Match the pair PJF_TXN_SOURCE.UserTransactionSource and DocumentName in PJF_TXN_DOC.csv. The same document name under another source is a different exported hierarchy. |
| Entry identity | Match the triple PJF_TXN_SOURCE.UserTransactionSource, PJF_TXN_DOC.DocumentName and DocEntryName in PJF_TXN_DOC_ENTRY.csv. Do not use the unqualified DocumentName field as a replacement for the declared parent column. |
| Exact comparison and possible name collision | Do not trim, case-fold or translate an identity to declare it matched. If an exact lookup is absent but a case-folded or surrounding-whitespace-normalized name collides within the same requested parent hierarchy, return ambiguous and hold the operation. This conservative collision check does not establish Fusion's normalization behavior. |
| Duplicate, empty or orphaned keys | Reject duplicate exact base keys, empty key components or a child whose base parent is absent. Translation keys are their native base-parent tuple plus Language: reject duplicate or empty translation keys, missing SourceLang or a translation whose base parent is absent. Preserve legitimate translated text; it need not equal the base-language text on pre-existing rows. Treat invalid hierarchy evidence as failed validation; never select the first row. |
| Missing exact identity | Return missing for that level only after complete valid acquisition and all parent checks. Distinguish absent source, absent document and absent entry. Never use a failed read or filtered subset as proof of absence. |
| Existing or predefined row | Return the exact matching base row and PredefinedFlag for each level. Any existing or predefined row remains outside the initial create-only fixture scope. An unknown predefined state is unresolved, never assumed user-defined. |
| Requested field comparison | Return prepared fields exactly as exported with their presence and blank state; compare parent relationships and every explicitly authored value, including documented defaulted/mapped values, independently at all affected levels. Record provenance and actual server-derived outcomes. Unknown date/code normalization remains unresolved; do not coerce a mismatch into a successful verification. |
| Qualified-create verification | After separately verified terminal success, use the original before-export and an independent after-export. Compare every prepared explicitly authored base value exactly, including documented preparation defaults after current code resolution. Record actual native-only blank/derived outcomes against the current plan; only the historical v4 fixture has evidence for its particular two blank-to-N outcomes. Other valid business choices are not forced to reproduce that result. Verify generated translation parent/name/description fields and report actual language rows, and compare all pre-existing rows across the six members. Missing, unexpected changes, duplicate, orphaned or unexpected rows fail verification; do not explain away a mismatch using process success. |
| Qualified exact-repeat verification | After independently verified terminal success of the separately approved exact repeat, compare its fresh before-export with an independent after-export across all six CSV members. Allow row reordering only; additions, removals or changed values fail verification. An unchanged export after rejection does not establish an accepted repeat. |
| Import interpretation | One exact new hierarchy and its supplied base values were independently verified after the controlled create on build 11.13.27.01.0. A separately approved unchanged repeat succeeded and independently preserved all six members. The minimum-input experiment failed with zero loaded objects, and independent readback found all six members unchanged and no failed-fixture rows. The later successful v4 create independently qualifies the explicit create profile's required-value and blank handling: only document AcctDuringImport and AllowInactiveSuspAssgnFlag became N; all other submitted blanks stayed blank. Treat those as historical conditional observations rather than Usages/N/10000 runtime restrictions. Normal create preparation accepts supported mapped user/defaulted choices; report actual blank/derived outcomes and hold only an undefined representation, ambiguous lookup or other concrete preparation issue. General changed-value updates, null/clearing and omitted headers remain excluded capabilities, not additional create-readiness blockers; no normalization or safe retry guarantee follows from any result. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PTXS.VERIFY_PACKAGE | step | 2 | reference_lookup | verified->PTXS.APPLY_DEFAULTS;missing->PTXS.RETURN_ISSUES;failed->PTXS.RETURN_ISSUES | PTXS.VALIDATE_INPUT | stop | Package validation or import planning; use verify_transaction_source_package |
| PTXS.RESOLVE_HIERARCHY | step | 5 | reference_lookup | resolved->PTXS.VERIFY_DEPENDENCIES;missing->PTXS.RETURN_ISSUES;ambiguous->PTXS.RETURN_ISSUES;failed->PTXS.RETURN_ISSUES | PTXS.CHECK_DEPENDENCIES | stop | Resolve intended hierarchy and classify existing rows; use resolve_transaction_source_hierarchy |
| PTXS.VERIFY_DEPENDENCIES | step | 6 | reference_lookup | verified->PTXS.ENFORCE_DESIGN;missing->PTXS.RETURN_ISSUES;failed->PTXS.RETURN_ISSUES | PTXS.RESOLVE_HIERARCHY | stop | Resolve prepared supplied/defaulted native code representations through resolve_transaction_source_input_codes; no accounting, approval or per-area business-rule evaluation |
