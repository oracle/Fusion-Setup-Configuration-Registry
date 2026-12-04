# Manage Interest Tiers Reference Lookups

All six resolvers are Partial. Documentation establishes public request shapes, not current environment access, configured values or complete FSM behavior. No authoritative local source is established. No requests are executed by this document. Unresolved contract fields remain TBD and block planning.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_reference_data_set | SetCode needs verification | Exact supplied SetCode; task eligibility TBD | GET /fscmRestApi/resources/11.13.18.05/setIdSets?finder=SetCodeFinder;SetCode=<code>&fields=SetCode,SetId,SetName,Description&onlyData=true | SetCode, SetId, SetName, Description, count, hasMore, limit, offset | Documented finder accepts SetCode and documentation describes SetCode as unique. Complete pagination required; count is page-local and totalResults estimated. SME-IT-C2 confirms portable header match BucketName+SetCode; environment eligibility, normalization and duplicate policy TBD | Public SetId is context only; reviewed import maps SetCode to SetId internally. Do not add hidden IDs to CSV | No row is unresolved within access/filter context; many exact matches require review. Exact FSM helper behavior TBD |
| resolve_translation_language | Translation Language supplied | LanguageCode from supplied Language; installation/task domain TBD | GET /fscmRestApi/resources/11.13.18.05/languagesLOV?finder=PrimaryKey;LanguageCode=<code>&fields=LanguageCode,LanguageTag,Description,InstalledFlag,ActivationStatus&onlyData=true | LanguageCode, LanguageTag, Description, InstalledFlag, ActivationStatus, hasMore, offset | Public exact-code existence only; fully installed/task-eligible qualification TBD. InstalledLanguageFinder uses installed OR supplied-code matching, so a hit alone does not prove installation | Candidate LanguageCode; acceptance by FSM TBD | Stop unresolved on zero or ambiguous results; installation-flag meanings and FSM error behavior TBD |
| resolve_translation_source_language | SourceLang supplied | LanguageCode from supplied SourceLang; implementor-owned under SME-IT-C3, accepted domain TBD | GET /fscmRestApi/resources/11.13.18.05/languagesLOV?finder=PrimaryKey;LanguageCode=<code>&fields=LanguageCode,InstalledFlag,ActivationStatus&onlyData=true | LanguageCode, InstalledFlag, ActivationStatus, hasMore, offset | Public existence query only; SME-IT-C3 confirms SourceLang field ownership; defaults and accepted-domain relationship to Language TBD | SourceLang mutation contract is unresolved under SME-IT-C7 despite C3 ownership; no translation mutation or default is enabled | Stop unresolved; no-match/many-match FSM policy TBD |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_aging_status | Status supplied | Status; EO accessor AgingStatusLookup with LookupType IEX_AGING_TYPE | TBD - captured CollLookupVO accessor is internal metadata, not a qualified callable preflight | TBD - current allowed codes, enabled/date/language context | TBD - exact accessor query/filter policy unreviewed | TBD - validated Status only after qualification | EO message IEX:::IEX_AGING_STATUS; precise zero/many behavior TBD |
| resolve_aging_type | AgingType supplied | AgingType; SME-IT-C6 confirms INTTIER means Interest Tier; EO accessor AGING_BUCKETS_TYPE | TBD - no qualified public task lookup | TBD - complete allowed rows beyond known mapping | INTTIER mapping confirmed; EO validator exempt for newValue == INTTIER. Full enum/task domain TBD | Preserve explicit supplied INTTIER; do not default omitted field | Exact zero/many policy TBD |
| resolve_aging_line_type | Child Type supplied | Type; SME-IT-C6 confirms PAST means Past Due; accessor AGING_BUCKET_LINE_TYPE | TBD - internal accessor not callable preflight | TBD - complete current domain beyond known mapping | PAST mapping confirmed; no Type ListValidationBean observed. Full accepted enum TBD | Preserve explicit supplied PAST; no omission default | TBD - no qualified zero/many policy |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Partial resolver | Translation mutation remains blocked under C7 even if language existence resolves. Stop before resolver-dependent readiness; never manufacture a code, endpoint, enum, uniqueness behavior or local authority |
| Reference-data-set import mapping | AgingServiceAMImpl uses MigratorHelper.findByAltKey(getSetIdSet(), SetIdSetCodeKey, [SetCode]); a returned row supplies SetId. With no matched row, this branch does not replace SetId in XML; execution continues toward primary-key remapping and readXML. Subsequent import behavior, errors and helper duplicate policy remain unqualified |
| Public request cardinality | Follow collection paging; never treat a first-page absence or estimated total as definitive business absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IT.LOOKUPS | step | 20 | reference_lookup | resolved->IT.DEPENDENCIES;unresolved->RETURN_ISSUES | IT.VALIDATE | stop | Named resolver required; all six contracts currently Partial |

Sources: SME-IT-C1–C7: product SME confirmed the bounded C1–C7 review with “confirm all”; unresolved clauses remain unresolved.  PUB-REST-SET-ID-SETS: [Set ID sets](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html); PUB-REST-LANGUAGES-LOV: [languages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-languageslov-get.html). SRC-CODE-AGING-HEADER-EO: AgingBucketsEO.xml accessor definitions lines18–62 and field validators157–231; SRC-CODE-AGING-CHILD-EO: AgingBucketLinesEO.xml Type accessor18–32; CS-AGING-AM-IMPL: AgingServiceAMImpl.java import SetCode mapping300–314. Exact capture revisions and internal source locations are retained in the external SourceRegister.
