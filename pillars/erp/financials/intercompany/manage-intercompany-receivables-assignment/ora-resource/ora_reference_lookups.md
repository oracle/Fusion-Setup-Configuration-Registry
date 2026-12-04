# Receivables Assignment Reference Contracts

Task: FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT. The developer-supplied
same-task CSV ZIP establishes the physical source contract below. It is local
evidence for package structure only, not current-target reference authority.
The documented AR reference reads below establish resource and finder contracts,
not complete native CSV semantics or deployed target eligibility. Assignment
identity and native service mappings were independently verified on 2026-11-17;
see ../references/assignment-source-evidence.md.
The developer decision on 2026-11-17 delegates remaining native eligibility to
Data Loader/Fusion import with pending-check notices before Core approval.
Retained lookup and package failures still block; delegation is not a pass.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_icra_assignment | Create, update or comparison | Validated current same-target, same-task populated FSM export obtained through shared.setup-export.task-level-export under the active project workflow; during Core evaluation use captured baseline evidence only | Match exact TrxTypeCode and BuName after their target identities resolve; native unique tuple is TRX_TYPE_ID plus BU_ID. Require complete task/BU scope, export provenance, target/release compatibility and no intervening change; compare requested business fields including independent AR sets, negative type, credit flag and supplied DFFs | Absent, one existing definition, identical or differing collision; complete retained values and field-level differences. New generated TrxTypeMapId is not customer input or a CSV column | Stop missing, stale, wrong-target, filtered/incomplete or conflicting baseline. Zero matches prove absence only within a complete scope. Never infer absence from REST failure or use the Organizations task export |
| resolve_icra_package_contract | Every proposed import | Developer-supplied same-task native ZIP and its original metadata; source-verified assignment schema and native service mappings; during a Core workflow use records inspected from the immutable artifact only | Require TASK and exact task code, FUN_TRX_TYPE_AR_MAPPING.csv and ASM_SETUP_CSV_METADATA.xml; match exact header order and XML name/type pairs; compare source/target applicability; apply Supported Preparation Contract below | Verified members, headers/types, source provenance, supported non-key changes, baseline-retained values and pending native-validation coverage | Stop missing, conflicting, incompatible or changed source, unsupported clear or key rename; inspect only the retained artifact before approval; do not reopen original sources during approved submission or treat source structure as native eligibility evidence |
| resolve_icra_receivables_references | Assignment input | Results of resolve_icra_business_unit, resolve_icra_reference_set, resolve_icra_bu_reference_set, resolve_icra_invoice_type, resolve_icra_memo_line and applicable resolve_icra_credit_memo_type | Require exact identities and complete pages for retained lookups; resolve negative name using its own assigned-set-first scope; require a negative type when StandardCreditMemoFlag is Y; classify remaining native predicates under the explicit 2026-11-17 delegation | Verified identities, name/code/set mappings and available BU membership evidence; record effective dates, AR creation sign, native reference applicability and operation eligibility as pending native validation when not established by supported preflight | Stop failed/ambiguous retained lookups; do not equate a finder hit with full eligibility or add an unsupported lookup solely for a delegated predicate |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_icra_reference_set | Before an AR name/set finder | Each distinct RaCustSetCode and ArMemoSetCode | GET /fscmRestApi/resources/11.13.18.05/setIdSets through core.fusion-api.rest-api-client | SetId,SetCode,SetName | finder=SetCodeFinder;SetCode=<exact CSV set code>; require complete results and one exact returned SetCode with nonblank SetName and SetId | Verified SetId/SetCode/SetName mapping; use returned SetName in AR finder and preserve CSV set code | Stop zero, ambiguous, conflicting, missing-field or incomplete results; no SetCode-to-SetName string substitution; membership alone does not prove BU applicability |
| resolve_icra_transaction_type | Assignment input | Exact TrxTypeCode and selected target | GET /fscmRestApi/resources/11.13.18.05/intercompanyTransactionTypesLOV through core.fusion-api.rest-api-client | TrxTypeId,TrxTypeCode,TrxTypeName,EnabledFlag,AllowInvoicingFlag | q=TrxTypeCode='<escaped exact code>'; complete pagination and exact returned code; require one identity and EnabledFlag=true. Reversal credit-memo processing additionally requires AllowInvoicingFlag=true; null is unknown, not false | Verified code/ID, enabled status and invoicing applicability; internal ID retained as evidence only | Stop zero/multiple/conflicting matches, disabled type, missing applicable flag or failed/incomplete retrieval; no update to the referenced type as a side effect |
| resolve_icra_business_unit | Assignment input | Exact BuName and selected target identity | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV through core.fusion-api.rest-api-client | BusinessUnitId,BusinessUnitName,LegalEntityId,ActiveFlag,PrimaryLedgerId | Apply Financial BU Identity below: documented KeywordFinder, complete results, exact full-name comparison, then numeric-ID verification; require one active identity in the selected environment/enterprise context | Verified BuName/BusinessUnitId; input to set-membership lookup. Retain returned LE/ledger as evidence, not as BU identity or new CSV columns | Stop zero exact matches, multiple identities, inactive BU, conflicting IDs or failed/incomplete retrieval. Assignment has no organization LEGAL_ENTITY_ID input; do not copy Organizations' LE-equality predicate or infer native Receivables eligibility |
| resolve_icra_bu_reference_set | Native negative-name scope needs disambiguation, or an explicitly selected supported BU-membership preflight | Verified BusinessUnitId and reference group AR_TRANSACTION_TYPE or AR_MEMO_LINES; verified candidate set ID/code | GET /fscmRestApi/resources/11.13.18.05/setIdAssignmentsBusinessUnit through core.fusion-api.rest-api-client | DeterminantType,DeterminantValue,ReferenceGroupName,SetId,SetCode,OrganizationId | finder=AssignmentFinder;DeterminantValue=<verified BU ID>,ReferenceGroupName=<exact group>; require returned DeterminantType=BU, exact determinant/group and one consistent assigned SetId/SetCode across complete pages; reconcile code using resolve_icra_reference_set | Verified assigned set when available; negative type scope follows the assigned set then verified Common set ID 0. Remaining native applicability follows the explicit delegation, not an invented receipt | Failed/ambiguous selected lookup blocks. An unavailable native-only predicate is disclosed as pending, not an invented preflight requirement. A known contradictory assignment is not waived; never borrow RaCustSetCode as negative scope |
| resolve_icra_invoice_type | RaCustName supplied | RaCustName and verified reference-set name corresponding to RaCustSetCode | GET /fscmRestApi/resources/11.13.18.05/transactionTypesLOV through core.fusion-api.rest-api-client | TransactionTypeId,Name,Description,SetName | finder=invoiceTransactionType;Name=<name>,SetName=<verified set name>; require exact returned Name/SetName across complete results | Verified invoice-type ID/name/set; no CSV ID column added | Stop zero, multiple, mismatched or incomplete results; no fallback to another transaction class |
| resolve_icra_credit_memo_type | NegRecTxnType supplied | Exact NegRecTxnType name; AR_TRANSACTION_TYPE assigned set from resolve_icra_bu_reference_set and verified Common set name | GET /fscmRestApi/resources/11.13.18.05/transactionTypesLOV through core.fusion-api.rest-api-client | TransactionTypeId,Name,Description,SetName | Use creditMemoTransactionType with exact Name and assigned SetName first; Common-set fallback only after a complete zero result in the assigned set. Stop ambiguity, failed/incomplete result or missing mapping rather than falling back | Verified negative credit-memo name/ID and selected set. CSV stores the name; the native service resolves ArCmTrxTypeId. Effective-date and creation-sign eligibility still require the separate coverage check | No invoice/debit-memo finder substitution; never treat lookup failure as no match or borrow RaCustSetCode automatically |
| resolve_icra_memo_line | MemoLineName supplied | MemoLineName and verified reference-set name corresponding to ArMemoSetCode | GET /fscmRestApi/resources/11.13.18.05/memoLinesLOV through core.fusion-api.rest-api-client | MemoLineId,Name,Description,SetName | finder=memoLineSearch;Name=<name>,SetName=<verified set name>; require exact returned Name/SetName across complete results | Verified memo-line ID/name/set; preserve original CSV names/codes | Stop zero, multiple, mismatched or incomplete results; never create or select a replacement memo line implicitly |

## Financial BU Identity

Use the Financials BU identity resource also used by Organizations. Assignment
source independently establishes a BU name/enterprise lookup; this does not
make the Organizations legal-entity association rule an assignment prerequisite.
The selected project/environment and enterprise context must remain unchanged.

1. Request finBusinessUnitsLOV with finder=KeywordFinder;SearchTerm=<name or
   explicitly selected prefix>, fields=BusinessUnitId,BusinessUnitName,
   LegalEntityId,ActiveFlag,PrimaryLedgerId, onlyData=true, limit=100 and offset=0.
   Pass each query value separately through Core. Require supported encoding
   for finder delimiters; otherwise stop the affected value. A prefix search
   retrieves candidates only and never permits an approximate name match.
2. Finish pagination under Complete collection below. Compare each returned
   BusinessUnitName with the entire exact CSV BuName, deduplicate only identical
   returned identities, and require one consistent BusinessUnitId. Do not filter
   activity before counting exact matches or select the first candidate.
3. Verify that numeric ID on the same collection using
   q=BusinessUnitId=<verified integer> and the same fields. Require one matching
   ID/full name and ActiveFlag=true; failed or inconsistent reads block. A
   supplied ID, when present as evidence, must agree with this identity.
4. Preserve the CSV BuName. LegalEntityId and PrimaryLedgerId are context
   evidence only: there is no assignment organization LE input to match, and
   neither field substitutes for BusinessUnitId. Do not add IDs to the CSV.

General Financials BU identity does not establish Receivables business-function
eligibility or AR set applicability. Retain the separate reference checks and
the authorized pending-native-validation notices. Do not require the narrower
receivablesBusinessUnitsLOV as a second identity gate or switch endpoints after
a failed selected read. Its empty results alone establish neither missing BUs
nor a permissions failure. This is the declared identity route, not a lookup
waiver or a change to import approval.

## AR Reference REST Contract

See [Oracle REST evidence and remaining gaps](../references/ar-reference-rest-contract.md)
for sources, synthetic query shapes, evidence limits and acceptance scenarios.
These contracts describe reads only. They do not enable live execution in this
authoring task or bypass an incomplete task-rule plan.

| Case | Required Handling |
|---|---|
| Workflow and transport | The active routed workflow must select the read and pass project, environment identity, authentication and resource privilege checks first. Use core.fusion-api.rest-api-client and its documented Fusion client; no pillar-local HTTP, browser or alternate endpoint. Missing verified resource privileges block the read; do not infer AR access from Intercompany access |
| Safe parameters | Pass finder, fields, limit and offset as separate query values through Core encoding; double embedded single quotes in ADF q string literals and preserve exact integer IDs. Never interpolate user text into a shell command. Require supported encoding for finder separators or stop affected values; do not guess escaping for commas/semicolons in names |
| Search semantics | Name and SetName are finder variables, not documented q-filter attributes. q supports TransactionTypeId or MemoLineId respectively. Finder results still require exact name/set comparison; never treat a search hit as proven equivalence |
| Complete collection | Start offset=0 with a bounded page size, validate items/count/offset/hasMore, and advance by returned offset plus count until hasMore=false. Stop nonprogressing/inconsistent pages, missing identity fields or conflicting repeated IDs; identical repeated identities may be deduplicated. totalResults is only an estimate |
| Reference-set boundary | AR APIs return SetName, not CSV set codes. Resolve codes with setIdSets, then use returned SetName in AR finders. Verify BU membership through setIdAssignmentsBusinessUnit for AR_TRANSACTION_TYPE and AR_MEMO_LINES independently. Common set is identified by verified SetId=0, not a guessed translated name |
| Evidence coverage | Record target, observation time, finder/class, requested and returned name/set, exact ID, pages completed and unresolved eligibility checks. IDs stay in evidence; do not insert them into the observed CSV contract |
| Limits and dates | REST response maxLength values describe these resources, not FSM import limits. These response fields do not establish active dates, assignment update keys, native blank semantics or full setup equality |
| Failure | Auth/authz, transport, malformed or incomplete responses are failed/unknown evidence, never absence. Follow Core's bounded auth recovery; do not retry writes or substitute a different lookup class |

## Supported Preparation Contract

| Case | Required Handling |
|---|---|
| Supported intent | Explicit create or non-key update using the observed same-task FSM CSV ZIP only. Native XML/service metadata is evidence, never a direct execution route |
| Create | Require proven absence in complete current target/key scope, resolved type/BU and AR references. Do not supply generated IDs or apply another task's defaults. Known NOT NULL business references must resolve; native entity/import eligibility remains pending |
| Update | Require exactly one complete current definition; preserve key and every omitted business value from baseline. Show field-level differences and include only authorized definitions. A create collision is not update permission |
| Blank/null | Preserve observed blanks without converting them to No, omission or a fabricated literal null. An empty input cell needs intent clarification; explicit clearing has no declared CSV contract and is unsupported. Reject a clear request before source preparation rather than guessing |
| Credit flag | Supported explicit choices map to assignment-native Y or N using the source-verified assignment boolean mapping and string field. Do not default an omitted update flag. Standard choice Y requires a resolved negative type; retain legacy baseline blank distinctly. Native acceptance is still pending until actual import |
| Audit/version | Native service view marks audit/version nonupdateable and export excludes internal IDs/version. Preserve original metadata and template-defined audit serialization, do not invent audit values, add an ID/version column or reset existing provenance |
| Native matching | Verified service resolves TrxTypeCode, enterprise-context BuName and AR name/set references, then remaps the BU/type alternate key before native readXML. Retain FSCR intent/baseline checks even though native import performs its own matching |
| Pending checks | Disclose remaining native create/update eligibility, concurrency, reference effective dates and AR creation-sign rules, deployed DFF validation and CSV-adapter native acceptance before Core preview. The 2026-11-17 developer delegation does not permit ignoring failed retained checks or unsupported payloads |
| Recovery | Any source correction requires a new Core preflight and Task Hook validation. Native rejection is a failed import even when transport succeeded; preserve sanitized status/logs, reconcile partial results and obtain approval before any non-idempotent retry |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Contract gap | No lookup can run until path, fields, match behavior and authority are documented; do not guess a REST endpoint |
| Future supported read | Route only through the shared Core REST client after active workflow identity and privilege gates; no direct transport |
| Captured load | Evaluate records inspected from the immutable artifact under the Intercompany handoff contract; corrections require a new source/preflight |
| Evidence coverage | Record target scope, observed time, matched identity, verified fields and pagination completeness; source templates and user-supplied IDs alone do not establish target truth |
| Display-name collision | Require exact scoped identity and applicable BU/reference-set evidence; case folding, fuzzy matching and first-match selection do not establish equivalence |
| Sibling reference | Reuse Organizations and Transaction Types decision patterns only; their LOVs and entity rules are not assignment endpoint or eligibility contracts |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_REFERENCES | step | 20 | reference_lookup | success->ICRA_DEPENDENCIES;failure->ICRA_ISSUES | ICRA_INPUT | stop | Resolve assignment and reference contracts; incomplete lookup rows block execution |

## Sources

The task manifest records the catalog and Oracle functional sources. Same-task
CSV ZIP supplied by the developer and reviewed 2026-11-11. Oracle 26D AR REST
contracts were reviewed 2026-11-16; public documentation establishes the three
AR finder and set-code mapping contracts. Assignment identity and native mappings
were independently verified 2026-11-17; see ../references/assignment-source-evidence.md.
Unsupported explicit clearing remains refused. Remaining native operation and
eligibility predicates are pending import validation under the 2026-11-17
developer decision; retained package and lookup failures remain blocking.
No customer rows or environment values are retained.

## Verified Package Contract

The reviewed native ZIP contains exactly these two files:

- FUN_TRX_TYPE_AR_MAPPING.csv
- ASM_SETUP_CSV_METADATA.xml

CSV header order (29 columns):

```text
BuName,TrxTypeCode,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,AttributeCategory,RaCustName,MemoLineName,RaCustSetCode,ArMemoSetCode,CreationDate,CreatedBy,LastUpdateDate,LastUpdateLogin,LastUpdatedBy,NegRecTxnType,StandardCreditMemoFlag
```

The XML XmlAttributeList has a different order: Attribute1 through Attribute15,
AttributeCategory, TrxTypeCode, BuName, RaCustName, MemoLineName, RaCustSetCode,
ArMemoSetCode, CreationDate, CreatedBy, LastUpdateDate, LastUpdateLogin,
LastUpdatedBy, NegRecTxnType, StandardCreditMemoFlag. Match each XML type by its
XML attribute name; never zip XML types positionally to the CSV header order.
CreationDate and LastUpdateDate are dateTime; every other attribute is string.
Preserve the original metadata rather than rewriting its attribute order.

| Metadata | Observed value | Interpretation |
|---|---|---|
| ObjectShortName / ObjectType | FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT / TASK | Exact task, not a sibling template |
| BusinessObjectShortName | FUN_TRX_TYPE_AR_MAPPING | Observed FSM member identity, not a Data Loader REST businessObject declaration |
| ProcessRelease | 11.13.26.07.0 | Source export release only; target compatibility needs selected environment evidence |
| XmlNodePath | /TransactionTypeMapVO/TransactionTypeMapVORow | Single CSV row node; no child/translation CSV in this sample |
| ServiceName | oracle.apps.financials.commonModules.intercompanySetup.transactionTypeMapService.TransactionTypeMapService | Metadata service identity only; not an authorized direct SOAP or REST endpoint |

| Business concept | Observed CSV field | Evidence boundary |
|---|---|---|
| Receivables business unit | BuName | Name representation observed; target eligibility requires reference checks |
| Intercompany transaction type | TrxTypeCode | Code representation observed; no surrogate key column in this package |
| Receivables transaction type | RaCustName with RaCustSetCode | Resolve name and set together; physical names do not prove target applicability |
| Receivables memo line | MemoLineName with ArMemoSetCode | Resolve name and set together; never select first name match |
| Negative Receivables transaction type | NegRecTxnType | Native service resolves this credit-memo type name using the BU's AR_TRANSACTION_TYPE set, then Common; ArCmTrxTypeId remains internal |
| Standard credit memo option | StandardCreditMemoFlag | CSV sample has Y/blank; assignment boolean maps true/false to Y/N and null to false. Explicit Y/N uses the source-verified string field with native acceptance pending; blank is retained distinctly and explicit clearing remains unsupported |
| Assignment DFF | AttributeCategory and Attribute1 through Attribute15 | All blank in sample; nonblank values need deployed assignment DFF metadata |
| Audit fields | CreationDate, CreatedBy, LastUpdateDate, LastUpdateLogin, LastUpdatedBy | Populated export values are not create defaults or proven writable import values |

All 18 source rows have 29 fields. The BuName/TrxTypeCode pairs are unique in
this sample. Independent source verification establishes the native unique
TRX_TYPE_ID/BU_ID pair; the sample alone did not establish that key.
All DFF fields are blank. StandardCreditMemoFlag is blank in 17 rows and Y in
one; NegRecTxnType is populated in one row. Keep observed blank distinct from
an accepted explicit No value. Observed string lengths are sample values, not
database bounds or requiredness evidence.

Use the shared artifact validator for ZIP safety, XML/CSV parsing and general
shape validation. Task rules verify the captured shape against this contract.
Preserve UTF-8 text, CSV quoting, all headers and original metadata. Do not add
IDs, actions, versions, relationship or deletion columns not in this source.
For later exports with different members or headers, stop for compatibility
review rather than stripping unknown fields or treating this sample as universal.
