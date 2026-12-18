# Journal Line Rule Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| inspect_jlr_contract | First required resource use or changed target contract | Selected environment and only operation-applicable resource names | GET /fscmRestApi/resources/11.13.18.05/<resource>/describe for accountingJournalLineRules and applicable named resolvers below | Exposed fields, queryability, write restrictions, finders, child resource metadata and item navigation | Require the actual requested capability; inspect underlying source restrictions too. Describe success does not establish Data Loader registration | Target field/operation/finder receipt | Missing required capability blocks; never invent an endpoint or downgrade a requested operation |
| resolve_jlr_application | Owning or source application is supplied; mutation needs owning context | Exact application name, short name or ID | /fscmRestApi/resources/11.13.18.05/subledgerApplicationsLOV | ApplicationId, ApplicationName, ApplicationShortName | Supported exact filter or complete collection with exact local comparison; every supplied identifier must agree | Canonical owning/source application identities kept separate | Zero/multiple/conflicting matches block selection |
| resolve_jlr_event_class | Event-scoped read or mutation | Resolved owning ApplicationId and optional explicit class code/name | /fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV | ApplicationId, EventClassCode, EventClassName, ProcessCategoryCode | finder=findByApplication;bindApplicationId=<application>. EventClassName is non-queryable: compare returned names locally. If omitted, exhaust the whole application scope; choose only its sole distinct class, never narrow by source to manufacture uniqueness. Explicit invalid context is never replaced | Exact class, application membership, explicit/sole-class provenance and pagination receipt | Zero/failed/incomplete scope blocks; multiple classes need a choice. A bounded browse need not select one class |
| find_journal_line_rules | Browse, duplicate/name check, exact parent or verification | Requested scope; complete supplied application/class/type/code or exact returned item link | /fscmRestApi/resources/11.13.18.05/accountingJournalLineRules | Published parent fields needed for requested operation, Conditions, item and AccountingAttributesAssignments links | finder=findByAppId;bindvarAppId=<application> is live-confirmed. Alternatively use q with and-conjoined exact predicates, not semicolon-conjoined predicates under framework 9. Match ApplicationId, EventClassCode, AccountingLineTypeCode and AccountingLineCode exactly; retain returned EntityCode/navigation and context. Name-only needs unique scoped selection. For new/renamed Name check same application/class/type scope too | Requested bounded result or exact parent, current header/Conditions, duplicate evidence and complete-scope receipt | Browse may be empty; POST needs absent code/name; PATCH/DELETE need exactly one. No first-row selection or implicit upsert |
| find_jlr_children | Complete retrieval, source PATCH, header side effects or verification | One exact resolved parent | Follow its returned AccountingAttributesAssignments child link | ApplicationId, EventClassCode, AccountingLineTypeCode, AccountingLineCode, AccountingAttributeCode, SourceApplicationId, SourceTypeCode, SourceCode, SourceOriginCode, EventClassDefaultFlag and item links | Verify full parent linkage and exact AccountingAttributeCode. Exhaust all relevant children, not the first expanded page. A child cannot be selected by SourceCode alone | Existing child set, exact source tuple, inheritance marker and full item navigation | Zero child rows may be legitimate on read; zero requested child for PATCH blocks rather than creating it; duplicates/partial scans block |
| resolve_jlr_attribute | Source assignment or generated-child review | Exact accounting attribute code/name | /fscmRestApi/resources/11.13.18.05/accountingAttributesLOV | AccountingAttributeCode, AccountingAttributeName, AssignmentLevelCode, AssignmentRequiredCode, AssignmentGroupCode, DatatypeCode, JournalEntryLevelCode | Exact match; use only supported filters. Hidden InheritedFlag/AssignmentExtensibleFlag are not returned evidence. New JLR child override targets an existing child, not any arbitrary catalog row | Attribute identity, level, required/group/type metadata | Zero/many blocks; a catalog match does not prove that a JLR child exists |
| find_jlr_event_assignments | Inherited source review, EVT_CLASS_JLT replacement or encumbrance/BC dependency | Owning ApplicationId/EventClassCode and selected attribute when applicable | /fscmRestApi/resources/11.13.18.05/accountingAttributeAssignments | ApplicationId, EventClassCode, AccountingAttributeCode, SourceApplicationId, SourceTypeCode, SourceCode, SourceOriginCode, DefaultFlag | finder=findByEventClass;bindApplicationId=<application>,bindEventClassCode=<class> and q with and-conjoined exact application/class predicates are live-confirmed under framework 9. Preserve criteria if falling back to a fully paged supported scope. Match full tuple including formula origin when relevant, not only name or default true | Persisted eligible event-class tuples and defaults; complete relevant scope | No assignment blocks EVT_CLASS_JLT replacement. Nondefault assignments can be eligible alternatives. A failed finder is not zero assignments; do not repeat an older target's finder failure as a current fact |
| resolve_jlr_lookup_code | Creating/changing a lookup-coded field or resolving its label | Exact field, source-verified lookup type below, code/meaning and language | GET-only core lookup routing: commonLookups/<LookupType>/child/lookupCodes, then standardLookups after confirmed absent type; genericLookups with described LookupTypeFinder;LookupType=<type>,ViewApplicationId=<resolvedLookupApplication>, followed by returned lookupCodes links when that finder is exposed | LookupType, ViewApplicationId, ApplicationShortName, SetId or scoped set evidence; LookupCode, Meaning, EnabledFlag and exposed active dates | Match complete live evidence in the field's XLA namespace, application 602 and set 0; supplied code/meaning must agree. Use described finder parameters, not invented ApplicationCode. Pass normalized evidence to scripts/resolve_lookup_code.py using the contract below. A confirmed empty/unpublished catalog delegates to resolve_jlr_seed_label; a populated catalog remains authoritative and must not be supplemented with seeds to defeat a no-match or conflict | Canonical code/meaning and live_lookup, seed_mapped or caller_supplied_code provenance; separately record backend-enforced target validity/enablement and mode eligibility when unproved | Known disabled/expired/conflicting values, ambiguity, incomplete evidence and auth/transport failures block. Only confirmed catalog unavailability permits the packaged fallback or explicit supplied-code policy; never infer a code from spelling or unrelated JLR rows |
| find_jlr_source_membership | Ordinary/system source identity or event membership is needed | Exact source application and code/name; owning application/event class when applicable | GET /fscmRestApi/resources/11.13.18.05/accountingSetupSources with exact q and expand=EventSources; alternatively finder=findBySource;bindApplicationId=<sourceApplication>,bindSourceCode=<sourceCode> plus expand=EventSources | ApplicationId, SourceCode, SourceName, DatatypeCode, VisibleFlag, FlexfieldApplicationName, SegmentLabelCode; EventSources ApplicationId, EventClassCode, LevelCode and pagination | Match one source across all exact-candidate pages; supplied name/code/application must agree. Match membership to the owning application/class, not just the source application. Ordinary sources require membership; classify system sources separately under the Conditions contract. Keep the same predicates on fallback. Check nested hasMore independently; follow same-target next links or use a verified child paging route. If child navigation fails and expanded membership is incomplete, stop rather than infer absence | Exact identity, datatype and visibility; complete membership receipt when required. SourceTypeCode/SourceOriginCode are not exposed proof; use a matching current assignment tuple or explicit source-kind input, not opaque-key parsing | Zero/many/conflicting identities, VisibleFlag false or incomplete required membership blocks. A source canonical-link 404 is not absence; the exact collection expansion can still supply complete read evidence |
| resolve_jlr_mode_capabilities | Explicit capability-dependent mode or specialized selector; not merely omitted BalanceType/EnabledFlag | Exact owning application/event class and explicit option; MultiperiodClassCode resolved by resolve_jlr_lookup_code, other uncataloged selectors explicitly supplied | GET /fscmRestApi/resources/11.13.18.05/accountingHubApplications with exact ApplicationId; follow returned ProcessCategories then EventClasses links. accountingEventClassesLOV for owning identity | ApplicationId, EventClassCode, CalculateAccountedAmountsFlag, CalculateGainLossAmountsFlag; any additional capability/selector actually exposed by current describe | Resolve exact class and inspect available capability fields; false or conflicting current evidence remains a blocker. Do not request nonexistent fields or infer AllowActualsFlag, AllowBudgetsFlag, AllowEncumbranceFlag or EnabledFlag from identity. Retain the separately resolved or supplied selector and mark unavailable eligibility backend-enforced. Label translation is not class/mode eligibility. Do not invent uncataloged selector codes/IDs | Available capability evidence plus named backend-enforced checks; keep selector provenance from its resolver, not a blanket lookup-verified claim. Omitted BalanceType stays server-derived | Ambiguous identity, missing technical selector, known disallowed option or failed required read blocks. Confirmed unavailable capability alone does not block; a transport/auth failure is not permission to skip a supported check |
| resolve_jlr_assignment_source | New/changed named child source or source-kind resolution, after exact parent/child and PRIOR_ENTRY protection checks; not unchanged tuples, browse or DELETE | Owning ApplicationId/EventClassCode, exact existing AccountingAttributeCode, source name/code and any supplied source application/type/origin | GET /fscmRestApi/resources/11.13.18.05/accountingSourcesLOV/describe, then GET accountingSourcesLOV with finder=findJournalLineRuleAccountingAttributeSources;pApplicationId=<owning application>,pEventClassCode=<owning class>,pAccountingAttributeCode=<attribute>; REST-Framework-Version 9 | ApplicationId, SourceApplicationId, SourceTypeCode, SourceCode, SourceOriginCode, Name, DatatypeCode, EventClassCode, AccountingAttributeCode; complete pagination | Verify the dedicated finder and all three binds in current describe. Compare exact Name or SourceCode and every supplied identifier over complete relevant pages; use only described q fields combined with and, or exact local comparison. Select in the explicit source application, otherwise the owning application; retain existing cross-application choice gate. Require one complete typed S/Y/F tuple; retain returned origin exactly, including explicitly returned null, never infer C/S or classify a failed ordinary-source search as a formula. Verify owning application and every non-null class/attribute echo, and existing datatype rules. The dedicated finder supplies JLR attribute-context eligibility, not hidden enabled/level or downstream guarantees. For F, no ordinary EventSources gate; optional definition inspection is not required for a complete finder tuple. For S/Y apply remaining kind-specific rules; EVT_CLASS_JLT still requires the matching upstream attribute tuple | Canonical source Name and full source tuple, datatype, exact owning context, supplied-identifier reconciliation, finder eligibility/cardinality and terminal pagination receipt. A unique verified name needs no technical-code question | Zero or ambiguous eligible names, conflicting tuple/metadata, missing required fields or origin evidence, failed/partial reads or missing required finder block name resolution. Do not use the generic Accounting Attributes or Account Rules finder, code-from-name spelling, a first candidate or formula-definition presence as substitute eligibility. Complete explicit/current technical tuples retain their existing declared path; unchanged tuples require no new lookup |
| inspect_jlr_formula_definition | Requested formula metadata or diagnosis/reconciliation of a missing or conflicting formula identity; optional when the JLR finder independently supplies a complete eligible tuple | Resolved source application, exact formula name/code and supplied origin/event class | GET /fscmRestApi/resources/11.13.18.05/accountingFormulas/describe, then GET accountingFormulas with finder=findByApplication;bindApplicationId=<source application>; exact described q predicates combined with and | ApplicationId, FormulaOriginCode, FormulaCode, Name, DatatypeCode, EventClassCode, Status; no FormulaString or attachment content | Exhaust exact-candidate pagination and reconcile ApplicationId with SourceApplicationId, FormulaCode with SourceCode, FormulaOriginCode with SourceOriginCode, Name and datatype with the JLR finder receipt. Preserve origin; FormulaId is not SourceCode. Status is non-queryable: inspect only returned raw status under confirmed semantics; Active alone does not prove assignment eligibility. Known verified disagreement blocks selection | Supplemental definition-to-source identity receipt, datatype/event context and raw status; separately retain any limitation | Optional skipped/unavailable/empty/ambiguous/partial/failed diagnostics do not invalidate an independently complete eligible JLR finder tuple; report diagnostic limitations honestly, never treat a failed read as absence. Required identity or finder evidence still blocks; a definition alone cannot qualify a source for this attribute. Never create or change a formula or download its expression |
| resolve_jlr_direct_source | New/changed JLT_ONLY source tuple, including name normalization | Exact parent class, existing attribute child, proposed source name/code and any supplied kind/application/origin | resolve_jlr_assignment_source for named/typed JLR candidates; accountingSetupSources and EventSources through find_jlr_source_membership for required ordinary-source checks; accountingAttributesLOV and exact current JLR/event-class tuple reads as applicable | Full source tuple, attribute/source datatype and required membership/level evidence; JLR finder name/context receipt or complete explicit/current technical identity | Resolve supplied names through the dedicated JLR source finder before asking for technical codes. Keep the returned F origin and JLR attribute eligibility; formulas do not require ordinary EventSources membership. Ordinary sources retain their required complete event membership and datatype checks. Preserve exact unchanged/current tuples, and the existing complete explicit-tuple policy for unavailable specialized checks; never infer a formula code from a display name. Do not require an upstream attribute mapping for JLT_ONLY. Remaining unexposed specialized checks and intersecting PATCH validators remain backend-enforced, not blanket waivers of available finder evidence | Proposed coherent tuple, name/identity and JLR finder evidence where applicable, remaining verified and specifically deferred checks | Missing/conflicting identity/type/origin after declared resolution, failed required membership or datatype conflicts block. No generic finder substitution, upstream mapping creation, guessed tuple or hidden-field decoding |
| resolve_jlr_condition_operands | New/changed nonblank Conditions only; unchanged and explicit clear skip this lookup | Exact JLR application/event class, classified operands, operator intent and explicit advanced qualifiers/segment when used | GET accountingSetupSources with exact filters and expand=EventSources through find_jlr_source_membership; subledgerApplicationsLOV only to validate supplied application context within the owning JLR application or 602; exact existing Conditions only for preservation | Source identity, DatatypeCode, FlexfieldApplicationName, LookupType, SegmentLabelCode, EventSources ApplicationId/EventClassCode/LevelCode; explicit operand category and qualified advanced token | Resolve source operands only in the owning JLR application or 602 and require ordinary-source owning-event membership; validate operators against known datatype. Never generate or accept the Account Rules application qualifier (APPNAME,"S","S") for a new or changed JLR condition source token, including when the same source exists in another application. The parser is shared with Account Rules, but JLR uses rule type L and event context. Explicitly classified formula/system/segment operands need complete unambiguous caller intent and applicable application/type/origin or segment qualifiers; missing formula HideRulesCode, system eligibility and physical segment eligibility are backend-enforced, not invented lookups. Formula code is not substituted for the Conditions display-name token. Do not copy AR-wide formula C defaults or classify from a failed source lookup | Exact expression; per-operand lookup evidence or complete caller-declared token; separate backend-enforced eligibility/parser acceptance list | Missing meaning/category/qualifier, known incompatible datatype or ambiguous/failed supported lookup blocks. Unavailable advanced eligibility alone does not block under approved policy. Never try an expression via unapproved PATCH or retry a rejection as empty |

## Lookup Operations

The create naming resolver below reuses the GET-only core REST route and
find_journal_line_rules. It creates no Fusion object and requires no mutation
to test a candidate. Its generation procedure is owned by
[defaults](ora_defaulting_rules.md#create-naming-procedure).

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_jlr_create_naming | Parent POST omits Name, AccountingLineCode or both; final candidate recheck before preview/upload | Resolved ApplicationId for lookup scope only; EventClassCode/name, accounting-class code/label, explicit/defaulted side, Name/code provenance and batch reservations | GET /fscmRestApi/resources/11.13.18.05/accountingJournalLineRules and describe through core REST; reuse find_journal_line_rules | ApplicationId, EventClassCode, AccountingLineTypeCode, AccountingLineCode, Name and exposed context; queryability, limits and pagination evidence | Apply the fixed event-class/accounting-class/side/JLR Create Naming Procedure, reserving complete side/JLR/suffix before shortening. No application text or inherited naming pattern. Uniqueness includes all class/side/balance and enabled states in the application/event-class/customer-type scope, retaining supported context. Use exact describe-backed predicates or exhaust enclosing scope and compare typed fields locally. Absence requires complete pagination. Advance generated suffixes, sharing the number when both fields are generated; reserve pairs in batch order | Final Name/code with explicit/generated provenance, original components and label/code fallbacks, effective limits, shortening/suffixes, final format/length checks, exact absence receipts and batch reservations; Description remains supplied/omitted | Empty or mixed naming examples do not change the fixed convention. Generated collisions advance without a naming question, even for identical details. Explicit collisions retain the normal conflict gate. Failed/incomplete reads or limits too short for mandatory naming components block; never guess availability, alter an approved artifact or retry a live write under a different identity |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_jlr_seed_label | resolve_jlr_lookup_code has confirmed an empty or unpublished live catalog | User-approved packaged assets/jlr-lookup-catalog.json, field, code/label, language and complete unavailability receipt | Use scripts/resolve_lookup_code.py; exact code or unique whitespace-normalized case-insensitive English meaning in the field's lookup type, application 602, set 0, with the explicit Merge Matching Lines phrase contract below. Retain enabled/date metadata. No general fuzzy, substring or code-from-spelling derivation. Never access internal source code or use direct SQL at runtime | Code, seed meaning, catalog version and seed_mapped provenance; target validity/enablement and eligibility remain backend-enforced | Unknown/custom label needs an explicit code or resolvable live catalog. Multiple matches or a known code/label disagreement blocks. An explicit unknown technical code may proceed as caller_supplied_code under the existing policy, never as seed-verified |

## Lookup Type Mapping

| Field | Lookup Type |
|---|---|
| NaturalSideCode | XLA_ACCT_NATURAL_SIDE |
| BalanceType | XLA_BALANCE_TYPE |
| MergeDuplicateCode | XLA_MERGE_MATCHING_TYPE |
| AccountingClassCode and RoundingClassCode | XLA_ACCOUNTING_CLASS |
| BusinessMethodCode | XLA_BUSINESS_FLOW_METHOD |
| BusinessClassCode | XLA_BUSINESS_FLOW_CLASS |
| MultiperiodClassCode | ORA_XLA_MULTIPERIOD_CLASS |

Use the field-to-lookup-type mapping above. MultiperiodClassCode uses
ORA_XLA_MULTIPERIOD_CLASS; translate the display meaning to its exact lookup code.
MpaOptionCode and EncumbranceTypeId remain separate: do not infer their mapping
from a similarly named seed lookup. Nondefault selections still need a proved
target selector or a complete explicit technical value with eligibility deferred.

## Packaged Resolver Contract

Run [resolve_lookup_code.py](../scripts/resolve_lookup_code.py) with one JSON
request on stdin. It reads only the [packaged catalog](../assets/jlr-lookup-catalog.json)
and supplied evidence, returns JSON, and exits 2 on a blocker. It does not call
Fusion, create payloads, apply defaults, or certify overall mutation readiness.
Use it for each new/changed mapped field after core read-only lookup discovery.
Other task gates, including insert-only fields and final-state compatibility,
remain mandatory. Design enforcement owns the Offset/balance restrictions;
the helper also rejects those choices early.

Example of a normalized, fully completed empty-catalog receipt:

```json
{"operation":"POST","field":"MultiperiodClassCode","label":"Item expense","language":"en","live":{"status":"unavailable","reason":"empty_catalog","complete":true,"lookup_type":"ORA_XLA_MULTIPERIOD_CLASS","view_application_id":602,"set_id":0,"rows":[]}}
```

The result is ORA_AP_ITEM_EXPENSE with seed_mapped provenance, not proof the
target accepts MPA. Supply actual read evidence; never fabricate this receipt.
For available catalogs use status available, complete true, language, the same
namespace and normalized rows containing code, meaning, enabled (Boolean),
start_date/end_date (YYYY-MM-DD or null). A null date is permitted only when the
target actually returned no date restriction; missing date/enablement evidence
must not be fabricated as a verified row. Scope includes all candidates needed
to establish code/label agreement and uniqueness, not just an arbitrary page.
An unqueried, failed, partial, 401/403 or transport result cannot be unavailable.
The only unavailable reasons are empty_catalog and unpublished_catalog after
exhausting supported routing. Include no auth, host, opaque URL or raw payload.

Technical codes match exactly. Label matching normally only folds case and
whitespace; no general fuzzy matching, abbreviation expansion or translation
guesses. MergeDuplicateCode has the explicit English phrase exception below.
The seed fallback supports en/en-US/US; other languages require live meanings
or an explicit technical code with label comparison disclosed as unverified.
Live evidence takes precedence over stale seed meanings/enablement. Contradictory
or ambiguous live evidence must not be bypassed with the packaged map.

## Merge Matching Lines Phrase Contract

This developer-supplied input interpretation applies only to Merge Matching Lines
(MergeDuplicateCode) in en/en-US/US. It does not change the lookup authority:
resolve the interpreted choice against the complete live catalog, or the existing
approved packaged fallback only after confirmed live-catalog unavailability.

| User wording | Canonical choice | Packaged code |
|---|---|---|
| No; No Matching Line; Merge No Matching Lines; Do not merge matching lines; Don't merge lines | No | N |
| All; All Matching Lines; Merge All Matching Lines | All | A |
| Debit or Credit; Debit or Credit Lines; Merge Debit or Credit Matching Lines | Debit or credit | W |

Accept case/whitespace variants, singular/plural Line/Lines, optional Matching,
and the prefixes Merge or Merging around one complete choice. Also accept field
assignments such as Merge Matching Lines: All, Merge Matching Lines = No, and
Set Merge Matching Lines to Debit or Credit. Match the complete expression;
do not extract a choice from arbitrary prose, contradictory options, exceptions,
unknown words, typos or other fields. Ask only when the intended choice remains
unresolved or conflicting, rather than insisting on the literal UI label.

Use the same interpretation for supplied and catalog meanings during comparison.
Select the actual catalog row/code, not a hardcoded code that overrides live
evidence. Preserve supplied-code agreement, disabled/expired checks, namespace,
language and completeness gates. Multiple catalog rows reducing to the same
choice remain ambiguous even if one is disabled. A populated live catalog with
no matching choice cannot be supplemented from seeds. Other fields and languages
retain their existing exact-label rules.

For an interpreted phrase, retain supplied_label, canonical_option and
merge_matching_lines_phrase in the resolver result's label_interpretation.
Keep live_lookup/seed_mapped provenance and the named backend-enforced checks;
label_comparison verified means agreement under this field-specific contract,
not that the user typed the catalog meaning verbatim. This is input interpretation,
not a new Fusion default or execution approval.

## Lookup Omission and Preservation

Omission returns not_applicable and does not synthesize a value. DELETE never
requires this resolver. For an unchanged PATCH field, omit it; when preservation
must be recorded, pass changed false with an exact current_code from current
GET and no label. Never set changed false for an unresolved proposed label.
An existing Budget/Offset value is not a new selection. Preserve it on unrelated
updates without silently converting it; ordinary final-state restrictions remain.

The packaged snapshot contains 497 entries across seven types, including disabled
rows for diagnosis, not as allowed choices. When refreshing it, preserve the
namespace and exact row identities, reject duplicate identities/normalized
meanings, rerun resolver tests, and bump catalog_version. No runtime refresh
or internal source-code dependency is permitted.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Transport | Core authentication and REST client only; GET and REST-Framework-Version: 9. Use configured host, safe query encoding and same-target returned links. Do not persist opaque keys or authentication in rule records |
| Framework-9 navigation | Inspect both @context.links on item payloads and links on collections; preserve full returned keys and accessor case. Do not derive hidden fields by splitting opaque or composite navigation keys |
| Item key and URL encoding | Retain the exact returned @context.key as the item's identity. For GET navigation, prefer a working same-target returned item link; if a returned link is incorrectly encoded, use the complete returned key with the confirmed resource path through the core client, preserving existing valid percent escapes and encoding only characters that require URL escaping. Do not split, reorder or reconstruct the key from visible business fields, append guessed context, or repeatedly decode/encode it. In a key containing CREDIT%20MEMOS, preserve %20; do not encode its percent sign again to produce CREDIT%2520MEMOS. Confirm the resulting item GET returns the exact selected identity before relying on that navigation. PATCH and DELETE address that same item identity, but all mutations remain exclusively through core Data Loader and its current registered key mapping and approval gates; do not inject an unsupported URL/key column or substitute a direct REST write. A corrected GET alone does not prove the loader's outgoing URL or repair a failed load |
| Predicate encoding | Use and between q predicates; reserve semicolon/comma syntax for described finder/bind syntax. Pass query values through the core client's query encoder, escape literal values and never concatenate untrusted query fragments |
| Source item 404 | Retry discovery only as the documented exact filtered collection with expand=EventSources, preserving source application/code/name and owning-event comparison. Complete expansion may prove membership; hasMore=true with no working continuation remains a blocker. This read alternative does not authorize mutation of a source item |
| Completeness | Follow terminal pagination for uniqueness, absence, default, usage and duplicate checks; bounded reads disclose continuation. Capped, failed or known visibility-limited reads cannot prove completeness |
| Child source assignment application choice | Implicit source application may be the owning application only when one exact eligible candidate exists there; ask before choosing a different namespace, even if globally unique |
| Conditions source application scope | For new or changed Conditions only, resolve source operands within the owning JLR application or 602. Restrict all condition-source discovery and fallback queries to those namespaces; reject any other supplied application and never offer it as a choice even if globally unique. Do not append or use the Account Rules (APPNAME,"S","S") qualifier. This restriction does not change child accounting-attribute source-assignment resolution. |
| Target mismatch | Verify queryability/finder binds. Do not query non-queryable names, drop a rejected predicate, or report HTTP 400 as an empty result |
| Unchanged PATCH state | Exact existing source tuple/Conditions may be preserved without reclassifying or resolving a new source/formula. Still enforce changed fields, parent protection and final-state dependencies |
| New formula assignment | For a new/changed named child source, resolve_jlr_assignment_source proves exact Name and full F tuple through the dedicated JLR attribute finder; no technical-code question for one complete exact candidate. Existing tuples may be retained without new name resolution. Otherwise require complete caller-declared application/code/kind/origin under the existing explicit-tuple contract. Unavailable specialized checks remain backend-enforced, while available finder evidence and EVT_CLASS_JLT upstream-tuple requirements still apply. Do not classify a failed source lookup as a formula or infer a formula code/origin from spelling |
| Local evidence | The approved packaged catalog supplies label-to-code translation only. It never proves current target identity, enablement or mode eligibility. Historical design material is explanatory, not runtime lookup authority; no direct SQL, guessed IDs or previous-environment rows |
| JERS availability | Per developer direction, no prerequisite JERS REST lookup while accountingJournalEntryRuleSets is unavailable. JLR REST owns usage/lock enforcement; record backend-enforced, not verified unused/unlocked. Do not invent a replacement endpoint or silently add a new prerequisite when a service appears |
| Backend validation policy | User explicitly delegated unavailable mode capabilities and advanced source/Conditions eligibility to JLR REST. Continue only with complete technical inputs, resolved available identities and all known guards. Record backend-enforced, not passed or lookup-verified; preserve backend rejection with no automatic retry. This does not waive missing actions, keys, supported lookups, known false evidence, loader registration, preview or approval |
| Supplied-code policy | User separately permitted exact supplied lookup codes when code catalogs are unavailable. Only their validity/enablement is deferred; labels never become guessed codes. Explicit code plus label with an unresolvable comparison is disclosed as code-authoritative input, not verified label equivalence; known disagreement still blocks |
| Packaged fallback policy | User approved the packaged mapping for standard labels, including MPA class, when live catalogs are confirmed unavailable. Preview exact code, meaning and provenance; current target validity/enablement remains backend-enforced |
| Business flow hiding | By explicit user direction, do not hide PRIOR_ENTRY or add an APPLIED_TO_APPLICATION_ID presence precheck merely to select Business flow. This omission does not waive the business-class requirement, six protected child PATCH attributes, incompatible modes, source-reset disclosure or backend rejection |

## Live Contract Evidence

The read-only 2026-09-26 review inspected 100 JLRs and 1,441 child assignments,
the complete 116-attribute catalog, and populated Conditions in JLR and Account
Rules. This is a bounded parent sample, not all environment records. No write
acceptance was tested. Keep target names, raw responses, keys and customer values
out of this reusable package.

| Contract | Observed behavior and consequence |
|---|---|
| Direct JLT_ONLY | Existing TRX_ROUNDING_REF assignments had ordinary sources and complete event membership with no upstream attribute assignment. This supports direct-assignment intent; backend still owns new PATCH acceptance |
| Conditions | Nullable parent expression string; quoted source names/connectors match the shared parser. Populated GET is representation evidence, not validation of a proposed replacement |
| Event capability | Hub ProcessCategories/EventClasses navigation exposes gain/loss and accounted-amount calculation flags, not all balance/enablement flags. Do not omit the ProcessCategories level |
| Source navigation | Some source collection matches have 404 canonical item/child links; exact collection expansion succeeds. Collection visibility does not guarantee item navigation; collection read evidence does not authorize source writes |
| Generic lookup discovery | Common/Standard paths returned 404 for the six XLA types. genericLookups advertised LookupTypeFinder with LookupType/ViewApplicationId and returned one XLA type per query; no ApplicationCode finder parameter was advertised. Use only the current described contract |
| Generic lookup codes | Returned lookupCodes links and scoped expansion returned 200 with zero codes, even for a code already used by a JLR. Do not equate an empty list with proof that a code is invalid or that the underlying lookup has no values |

## JLR Source Finder Evidence

The read-only 2026-11-05 source-lookup verification confirmed that current
accountingSourcesLOV metadata advertises findJournalLineRuleAccountingAttributeSources
with required pApplicationId, pEventClassCode and pAccountingAttributeCode. It has
no pSourceTypeCode bind: use a described q predicate or exact local typed-candidate
comparison. A complete exact formula-name match supplied the F tuple and numeric
datatype in the owning JLR attribute context; optional accountingFormulas metadata
agreed on name/code/application/origin/datatype/event class. The requests omitted
FormulaString and made no writes. This confirms read-time identity and context,
not Data Loader acceptance or permission to borrow other tasks' generic finders.

## Conditions Source Contract

The Conditions contract uses JLR rule type L plus EventClassCode;
Account Rules uses A plus rule code/type. JLR stores a parent Conditions
scalar using its application/entity/class/line-code/type identity, not an AR
detail ID. Shared validation limits expressions to 200 parsed predicates; do
not introduce a 4,000-character limit or claim a GET validates a new expression.

Use double-quoted source display names, supported comparison operators and
parentheses, and quoted logical connectors (canonical 'AND' and 'OR'). The
tokenizer also accepts its documented quoted case variants; do not label a
case variant invalid solely because the AR skill chooses a narrower format.
Use ordinary literal values as unquoted tokens: for example,
"Line Type" = Fee 'OR' "Line Type" = Charge. Do not single-quote Fee or
Charge. Single quotes delimit logical connectors, not ordinary literal values.
Flexfield operands retain their quoted segment suffix. JLR Conditions source references
resolve only within the owning application or application 602; sources in any
other application are ineligible even when present. Do not append or use the
Account Rules (APPNAME,"S","S") qualifier for JLR condition sources. Preserve
the existing classified advanced-operand requirements for applicable type,
origin and segment information within the allowed application scope; do not
fabricate those identity components.
Resolve ordinary JLR operands by event membership; distinguish untranslated
system-source operands, and enforce formula event-class and HideRulesCode eligibility. A failed ordinary-source lookup is not formula classification.
These task contracts do not establish current target acceptance; target metadata,
populated GET and write acceptance are separate evidence levels.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JLR.RESOLVE_REFERENCES | step | 20 | reference_lookup | resolved->JLR.CHECK_DEPENDENCIES;blocked->JLR.HANDLE_ERROR;failure->JLR.HANDLE_ERROR | JLR.VALIDATE_INPUT | stop | Resolve only operation-applicable identities, current state, lookup codes and required protection evidence; incomplete definitions remain blockers |
