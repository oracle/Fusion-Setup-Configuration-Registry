# Intercompany System Options Reference Lookups

Authoring sources: the supplied Manage_Intercompany_System_Options.md, especially Existence Validation Before Creation, Default Derivation Guidance, and First-Go Import Quality Gate. The developer-supplied XDF now establishes the physical column facts referenced by input validation. It does not supply live values, supported lookup endpoints or accepted CSV values.

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

## Lookup Operations

Standard package fields, native accepted-code validation and target-local reference resolution are delegated to the existing FSM exporter, Data Loader and registered Fusion intercompany migrator. They are not extra FSCR lookup contracts. When the user supplies one or a few changed values without a complete supported file, use a populated FSM export to prepare a separate edited copy as described in the task execution guide. No additional current-options lookup or independent runtime before/after/no-change check is required; comparison of the original and edited export during preparation is permitted. Data Loader owns approved-source integrity and native FSM owns update handling. The Live Lookups section defines calendar, conversion-rate, currency and default transaction-type discovery for the explicit task business rules. Use only declared workflows and the normal planner; native submission still requires the existing Data Loader approval gate.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_system_option_export_contract | Before any import artifact | Task FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS; business object FUN_INTERCO_SYSTEM_OPTION; verified target environment | Use shared.setup-export.task-level-export through shared/setup-export/task-level-export/scripts/export_setup_task_csv.py with --task-code FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS --offering-name Financials --functional-area-name Intercompany --project-id supplied by the active project workflow --token-cache auto --wait-seconds 300 --poll-interval 15. For a request to change one or a few values without a complete supported input file, select --data to export current values through setupTaskCSVExports, retain the original and prepare a separate edited copy before Data Loader validation. A complete supplied file follows normal source validation without a mandatory export. For template/spec-only requests, select --template-only through setupTaskCSVTemplateExports; a template cannot supply current values for partial-update preparation. The shared engine downloads FileContent. Complete that workflow identity, privilege, catalog, destination and approval checks before any call. This source-authoring run performs no Fusion export | Use the declared task identity and the existing shared exporter outputs and native artifact. Fusion registered metadata defines the package fields; no separate pillar-authored header or accepted-code inventory is needed. Source-backed intercompany migration resolves UserConversionType, UserPeriodSetName and TrxTypeCode to target attributes during import. Consume actual metadata/captured values for explicit business checks; do not reconstruct generic FSM mappings or infer outer ZIP members from internal XML names. | Require the exact task and business object; reject an unrelated or incomplete export | Pass the supported source to the existing Data Loader source-validation and Task Hook workflow; Task Hook evaluates the declared task rules. For partial updates supplied as values, use the separately edited copy of the populated export, preserve all unrequested values and supported package structure, retain the original unchanged and record actual task/target provenance. Once the source is captured by Data Loader, preserve its native archive content unchanged. Native field loading, accepted-code checks and reference resolution are delegated to the registered Fusion migrator and application validators, not an additional FSCR resolver. A failed export, malformed or wrong-task artifact, unavailable required task data, or unsupported requested edit blocks its applicable step. Return existing workflow outputs; do not invent normalized output properties or report import success before its actual result. | Block absent, incomplete, stale, wrong-task or wrong-environment evidence |

## Live Lookups

Calendar validation source: Oracle 26D Accounting Calendars LOV, collection GET and item GET. These read-only documentation contracts supply calendar identity and period-type evidence; they do not prove the FSM serialization mapping or calendar-change period status.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_intercompany_calendar | A calendar is selected, retained for validation or changed | Verified target environment; selector CalendarId, PeriodSetName or UserPeriodSetName, or an explicitly untyped calendar name; optional asserted period type | GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV/{CalendarId} for a validated CalendarId; otherwise GET /fscmRestApi/resources/11.13.18.05/accountingCalendarsLOV with fields=CalendarId,CalendarTypeCode,PeriodSetId,PeriodSetName,PeriodTypeId,PeriodType,UserPeriodSetName and onlyData=true; page with documented offset and limit | CalendarId, CalendarTypeCode, PeriodSetId, PeriodSetName, PeriodTypeId, PeriodType, UserPeriodSetName; collection count, hasMore, limit and offset | Match the explicitly selected identity field exactly. An untyped name is compared to both name fields and must identify one distinct record. Verify returned CalendarTypeCode classifies as Accounting, case-insensitively for the documented Accounting/ACCOUNTING presentation; reject Commitment and unknown/null types. Evaluate all pages before declaring absence or uniqueness. Require one distinct CalendarId/PeriodSetId/PeriodTypeId identity and a nonempty returned PeriodType | resolved_calendar.CalendarId, CalendarTypeCode, PeriodSetId, PeriodSetName, PeriodTypeId, PeriodType and UserPeriodSetName from the same matched record; resolved_calendar.derived_period_type=PeriodType; retain exact returned strings. Do not directly fill FSM columns until resolve_system_option_export_contract proves the mapping | Zero: invalid/unavailable calendar, stop. Multiple: return ambiguity and ask for a typed selector or CalendarId; never take first result. Missing required response fields, incomplete pagination, unknown type, 403 or transport failure: unresolved lookup, not calendar absence; stop through existing error handling |
| resolve_conversion_rate_type | Conversion Rate Type is selected, retained for validation or changed | Verified target environment; typed ConversionTypeId or UserConversionType selector | GET /fscmRestApi/resources/11.13.18.05/currencyConversionTypesLOV/{ConversionTypeId} for an exact typed ID; otherwise GET /fscmRestApi/resources/11.13.18.05/currencyConversionTypesLOV with fields=ConversionTypeId,UserConversionType,Description and onlyData=true; page using offset and limit | ConversionTypeId, UserConversionType, Description; collection count, hasMore, limit and offset | Exact selected-field match across all pages; one distinct nonempty string ConversionTypeId and nonempty UserConversionType; all supplied selectors must agree; apply the UI exclusion of stored code User | resolved_conversion_rate_type.ConversionTypeId, UserConversionType and Description; stored_conversion_type=ConversionTypeId and application_attribute=ExchgRateType; preserve exact code. The native migrator resolves the portable UserConversionType reference; preserve actual exported metadata rather than serializing the raw ExchgRateType ID | Zero: invalid/unavailable reference. Multiple: ambiguous, request typed ID. User: ineligible. Missing fields, partial pages, 403 or transport failure: unresolved lookup. Stop through existing error handling; never choose first or silently default |
| resolve_intercompany_currency | Intercompany or minimum currency is selected, retained or changed | Verified target environment; typed CurrencyCode or exact CurrencyName | GET /fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV with fields=CurrencyCode,CurrencyName,CurrencyFlag,EnabledFlag,Precision and onlyData=true through the active workflow selected core.fusion-api.rest-api-client; page using offset and limit. Precision is documented by the existing 26D contract and mapped to CurrencyPEO.Precision in the source resource; do not substitute ExtendedPrecision or MinimumAccountableUnit | CurrencyCode, CurrencyName, CurrencyFlag, EnabledFlag, Precision; collection count, hasMore, limit and offset. Precision is the read-only integer count of decimal places for regular currency transactions; require a usable nonnegative integer when minimum-amount precision validation applies | Exact selected-field match over all pages to one distinct CurrencyCode; all selectors agree; require CurrencyFlag=true and EnabledFlag=true as booleans, reproducing the UI monetary/enabled criteria | resolved_currency.CurrencyCode, CurrencyName and enabled/monetary evidence for each requested currency; resolved_currency.Precision from that same uniquely matched currency row when amount precision applies. Preserve exact currency code, keep regular Precision distinct from ExtendedPrecision and retain source evidence. Preserve the actual native currency representation; no separate FSCR serialization resolver is required | Zero: invalid/unavailable currency. Multiple names: ambiguous, request code. Disabled/nonmonetary flags, missing identity fields, incomplete pages or access/transport failure: stop. Missing/null/negative/non-integer Precision blocks applicable amount validation rather than defaulting to two decimals or treating the currency as absent |
| resolve_default_transaction_type | A default transaction type is selected, retained or changed | Verified target environment; typed TrxTypeId, TrxTypeCode or exact TrxTypeName | GET /fscmRestApi/resources/11.13.18.05/intercompanyTransactionTypesLOV with fields=TrxTypeId,TrxTypeCode,TrxTypeName,EnabledFlag,MasterIntercompanyTrxFlag and onlyData=true; page using offset and limit | TrxTypeId, TrxTypeCode, TrxTypeName, EnabledFlag, MasterIntercompanyTrxFlag; collection count, hasMore, limit and offset | Exact typed selector match across all pages to one distinct TrxTypeId; all supplied selectors agree; EnabledFlag must be boolean true; MasterIntercompanyTrxFlag must be boolean false or explicitly null, matching UI findByNameActiveVC. A missing property is incomplete evidence, not null | resolved_default_transaction_type identity, name/code and eligibility evidence; application DefaultTrxTypeId derives from TrxTypeId. Keep distinct from AR transaction/memo identities; the native migrator resolves TrxTypeCode to target DefaultTrxTypeId | Zero: invalid/unavailable. Multiple: ambiguous, request ID/code. Disabled or master=true: ineligible. Missing fields, unknown types, partial pages or access/transport failure: stop; no arbitrary first match |

## Conversion Rate Type Evidence

Sources: Oracle 26D Conversion Rate Types LOV, collection GET, and item GET.

CodeSearch confirms the active SysOptionUpdate.jsff binds UserConversionType. SystemOptionVO.xml LOV_UserConversionType derives ExchgRateType from DailyConversionTypePVO.ConversionType. SystemOptionEO.xml DailyConversionTypeVA applies findByConversionTypeNotEqualTo with BindConversionType=User, and its exists validator targets ConversionType. CurrencyConversionTypeLovVO.xml maps REST ConversionTypeId to DailyConversionTypePEO.ConversionType. Therefore the REST identifier is the stored conversion code, despite numeric-looking documentation examples. This proves application attribute semantics for the inspected development series; accepted FSM CSV serialization still requires resolve_system_option_export_contract.

## Conversion Rate Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Selector contract | ConversionTypeId and UserConversionType are strings of maximum length 30; Description is descriptive text up to 240 and is not an identity |
| Identifier supplied | Use the documented item GET with the existing client's encoded path segment, or exact collection matching. Preserve the identifier exactly, including leading zeroes; never parse it as a number |
| Display name supplied | Compare UserConversionType exactly across all pages; substring discovery is not validation. Resolve one distinct nonempty ConversionTypeId; duplicate labels with different codes are ambiguous |
| Multiple selectors supplied | Require the ID and display name to agree with the same returned record |
| UI eligibility | Exclude the stored ConversionType code User, as the entity view accessor does. Do not exclude an unrelated record merely because its display label contains User |
| Nullable REST identity | A null or empty ConversionTypeId is unusable evidence even though the REST response schema permits null; stop as an incomplete lookup |
| Collection pagination | Advance using returned offset and actual limit until hasMore=false; stop on nonprogress or the owning client's bounded read limit. Estimated totalResults is not completeness proof |
| Discovery optimization | KeywordFinder uses documented SearchTerm; q supports ConversionTypeId, UserConversionType and Description. Use existing client escaping and encoding; never concatenate user text into raw expressions. A complete collection read avoids guessed escaping |
| Unsupported status assumptions | This resource documents no EnabledFlag or effective-date fields. Do not invent active filters, a Corporate/Spot allowlist, or a numeric-ID requirement |
| Failure | Zero exact matches, ambiguity, ineligible User, incomplete pages/fields, access failure or transport failure stops resolution. Report the actual cause; access/transport failure is not a nonexistent rate type |
| Runtime client | Use core.fusion-api.rest-api-client only when selected by the active workflow after identity, privileges and read-only preflight; no live Fusion operation is performed by this authoring change |

## Calendar Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Caller supplies CalendarId | Use the documented item path; CalendarId is not PeriodSetId or PeriodTypeId. If a name is also supplied, require it to agree with the returned record |
| Caller supplies a typed name | Compare only the corresponding PeriodSetName or UserPeriodSetName field; no substring, description or case-folded name match |
| Caller supplies an untyped name | Collect exact matches across both name fields, deduplicate the same returned identity, and reject distinct matches; do not silently prefer an internal name over another record's display name |
| Name lookup uses collection pages | Advance offset using the returned offset and actual limit until hasMore=false. Do not use estimated totalResults as proof of completeness. Stop if hasMore=true but paging cannot progress or the owning client's bounded read limit is reached |
| KeywordFinder is used for discovery | The documented SearchTerm finder can narrow a large LOV; candidates still require exact selected-field matching and complete result evaluation. Discovery alone does not validate a calendar |
| q filtering is used as an optimization | Use only documented queryable fields and existing client encoding/escaping; never concatenate untrusted input into a raw q expression. The full paginated collection route avoids inventing undocumented literal escaping |
| CalendarTypeCode is evaluated | Documentation prose uses Accounting/Commitment while examples show ACCOUNTING. Classify known accounting case-insensitively for validation, preserve the returned value, and do not invent a filter-code enum |
| PeriodType is derived | Return the selected record's exact PeriodType string, not PeriodTypeId and not a guessed Weekly/Monthly/Quarterly enum; those are examples, not an exhaustive list |
| Successful calendar LOV resolution | Proves identity and returned period type only. It does not prove enabled status, current period states or accepted FSM import fields; this resource documents no EnabledFlag |
| Runtime is invoked later | Use core.fusion-api.rest-api-client and the active workflow's existing auth, identity, privilege and read-only preflight. This authoring request performs no live Fusion lookup |

## Other UI LOV Evidence and Execution Rules

Oracle 26D Preferred Currencies GET documents CurrencyCode, CurrencyName, CurrencyFlag, EnabledFlag and Precision. Both flags are booleans; Precision is a read-only integer for regular currency decimal places. CodeSearch CurrencyPVO.findMonetaryCurrByName binds CurrencyFlag=Y and EnabledFlag=Y; the REST GlPreferredCurrencyLovVO maps those same currency properties through BooleanYNPropertySet. Its StartDateActive and EndDateActive attributes come from the preference lookup, not the currency entity; do not misinterpret preference dates as currency eligibility dates. The complete collection route validates the enabled monetary currency without assuming preferred-list ordering proves membership.

Oracle 26D Intercompany Transaction Types GET documents TrxTypeId as int64 with precision hint 18, TrxTypeCode as a string up to 15 and TrxTypeName up to 25. Use integer-safe handling; do not round an 18-digit identity in JavaScript. IntercoTransactionTypeLovVO maps MasterIntercompanyTrxFlag to entity MasterIntercoTrxFlag with BooleanYNPropertySet. The active UI binds TrxTypeName and derives DefaultTrxTypeId; TransactionTypePVO.findByNameActiveVC requires enabled and master flag null or N. Do not accept all REST rows merely because the resource returns them.

All collection resolvers evaluate complete pages using returned offset, limit and hasMore, reject nonprogress/bounded-read truncation, and distinguish lookup failures from no match. Discovery finders may narrow candidates but never replace exact final matching. Avoid raw user-text q concatenation. Preserve supplied native optional values; do not fill omitted values from an independent current-state read. Resolve references through the declared client only when the active workflow selects the operation.

CodeSearch IntercompanyLookupVVO.NumberingTypeVC identifies FUN_NUMBERING_TYPES, using enabled FND_LOOKUP_VALUES_VL rows with VIEW_APPLICATION_ID=0. IntercompanyLookupVO.YesNoVC identifies FUN_YES_NO over FUN_LOOKUPS; both AllowRejectFlag and AparBatchFlag use this accessor. The documented generic fndStaticLookups GET uses the crmRestApi root and supports LookupTypeFinder with BindLookupType, LookupCode and Meaning. It is a discovery candidate for these two lookup types. This is historical discovery context, not a required task resolver. Native application lookup validation already owns accepted-code checks for standard FSM import. Do not add a separate FSCR codebook read or substitute generic YES_NO for FUN_YES_NO.

SysOptionUpdate.jsff comments out SubledgerIntercoCurrency and the old ExchgRateType and IntecoCalendar controls; it exposes their display-name replacements for rate/calendar. GL_BATCH_FLAG has a legacy LOV binding but is not an active control in the inspected page. IntecoPeriodType is read-only derived text. Do not invent extra live UI LOVs from unused model bindings or expose obsolete transfer controls.

## CodeSearch Source References

The inspected series is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. The ADF page uses view-accessor LOVs; the REST resources above are equivalent read-only reference APIs, not evidence that the ADF browser calls those REST URLs. Development-series evidence must be reconciled with target release metadata before execution.

- SysOptionUpdate.jsff
- SystemOptionVO.xml
- SystemOptionEO.xml
- CurrencyConversionTypeLovVO.xml
- CurrencyPVO.xml
- GlPreferredCurrencyLovVO.xml
- TransactionTypePVO.xml
- IntercoTransactionTypeLovVO.xml
- IntercompanyLookupVVO.xml
- IntercompanyLookupVO.xml

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A resolver contract contains TBD | Stop before execution; complete authority, exact source, mapping and error behavior from authorized evidence |
| Runtime lookup is later selected | Use only the declared workflow client and existing auth; verify environment, privileges and artifact safety first; never persist credentials |
| Same-task export is available | Use its metadata before read-only lookup metadata, then functional documentation, then EDM; resolve conflicting evidence rather than choosing silently |
| Supplied XDF source is used | Use the cited revision for physical schema facts only. It is not an authoritative local runtime data source, Fusion API endpoint or CSV template; leave the runtime contract unresolved until supported evidence exists |
| Schema documentation supplies a column or key | Use it to interpret constraints; do not query the database or treat a column name as an exported CSV header. The XDF declares no FK or enum check to serve as a reference or code resolver |

## Source-Verified FSM Migration Contract

Source discovery used the developer-requested codesearch skill over SSH. The explicit search series is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. Matching source was read from the existing materialized ashkumar_fphdev2 tree; no active ADE view or live target release is assumed. Registration header revision is /st_fusionapps_pt-v2mibfphdev/298 dated 2026-10-07. These facts establish the task migrator, not a complete target CSV ZIP contract.

| Contract Item | Verified Source Fact | Source |
|---|---|---|
| Task to business object | FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS -> FUN_INTERCO_SYSTEM_OPTION; EnabledFlag Y; ImportSequence 0 | SetupTaskBusinessObjectSD.xml:3519-3527 |
| Service registration | oracle.apps.financials.commonModules.intercompanySetup.systemOptionService.SystemOptionService; ORA_FSCM_SERVICESAPP | SetupBusinessObjectSD.xml:19109-19133 |
| XML data member and row path | FUN_SYSTEM_OPTIONS.xml; /SystemOptionVO/SystemOptionVORow | SetupBusinessObjectSD.xml:19132-19133 and SystemOptionServiceAMImpl.java:218-222,263-274 |
| Export criteria object | FUN_SYSTEM_OPTIONS; test uses SystemOptionId=0 | SystemOptionServiceAMImpl.java:175-182 and TestSystemOptionService.java:251-254 |
| Serializer | MigratorHelper.getViewObjectIncludedAttrMap followed by getViewObjectXML; migration control sets forwardOnly true | SystemOptionServiceAMImpl.java:164-166,199-212 |
| Candidate attribute count | Service VO has 53 attributes; explicit exclusion list has 16, leaving 37 candidates before any generic helper serialization rules | SystemOptionVO.xml and SystemOptionServiceAMImpl.java:190-197 |
| Import flow | Read data XML elements, select FUN_SYSTEM_OPTIONS.xml, resolve references, call MigratorHelper.readXML with -1,true,true; commit only when this AM is root; exceptions become processing errors | SystemOptionServiceAMImpl.java:255-274,281-476,480-494 |
| Missing XML member | Import body is conditional on boRootElement not null; do not infer successful application from a status object when the expected payload is absent | SystemOptionServiceAMImpl.java:263-265,486-496 |
| Source test evidence | exportImportUpdate exports, restores a fixture, imports and checks Attribute2; source exists, test was not run here | TestSystemOptionService.java:192-206 and TestSystemOptionService.xml:555-570 |

### Portable reference mappings

| Exported XML Value | Import Resolution | Excluded Target Value | Source |
|---|---|---|---|
| UserConversionType | DailyConversionTypeVVOCriteria using bUserConversionType; returned ConversionType supplies ExchgRateType | ExchgRateType | SystemOptionServiceAMImpl.java:308-335 |
| UserPeriodSetName | CalendarP1.findByUserPeriodSetName; returned PeriodSetName and PeriodType | IntecoCalendar and IntecoPeriodType | SystemOptionServiceAMImpl.java:337-369 |
| TrxTypeCode | TransactionTypeAltKey; returned TrxTypeId supplies DefaultTrxTypeId; no match sets -1 internally, which is not an authoring default | DefaultTrxTypeId and TrxTypeId | SystemOptionServiceAMImpl.java:283-305 |
| ArMemoSetCode and ArMemoName | Resolve set and memo line on the target through SetIdSetCodeKey and RecMemoLineVOCriteria | DefaultMemoLineId and memo identifiers | SystemOptionServiceAMImpl.java:373-423 |
| RaCustSetCode and RaCustName | Resolve set and Receivables transaction type through SetIdSetCodeKey and RecTransactionTypeVOCriteria | DefaultArTrxTypeId and AR identifiers | SystemOptionServiceAMImpl.java:427-468 |

### Explicit export exclusions

The exact service exclusion list is:

DefaultArTrxTypeId, DefaultMemoLineId, DefaultTrxTypeId, CustTrxTypeSeqId, MemoLineSeqId, ObjectVersionNumber1, ObjectVersionNumber2, CustTrxTypeId, MemoLineId, TrxTypeId, SetId, SetId1, ObjectVersionNumber, ExchgRateType, IntecoCalendar, IntecoPeriodType.

### BO attribute metadata

These are registered BO metadata attributes, not a CSV header specification. A null XmlAttributeName is recorded as unspecified; no fallback header mapping is invented. DataType, MandatoryFlag and DefaultSource are null in all 15 inspected entries.

| BO Attribute | Explicit XmlAttributeName | Display Sequence |
|---|---|---|
| APAR_TRANSFER_MODE | Unspecified in this registration | 7 |
| ArMemoName | ArMemoName | 14 |
| ArMemoSetCode | ArMemoSetCode | 11 |
| BATCH_NUMBERING | Unspecified in this registration | 4 |
| CONVERSION_RATE_TYPE | UserConversionType | 1 |
| DEFAULT_CURRENCY | Unspecified in this registration | 9 |
| GL_TRANSFER_MODE | Unspecified in this registration | 2 |
| INTERCOMPANY_CALENDAR | Unspecified in this registration | 6 |
| MINIMUM_TRX_AMOUNT | Unspecified in this registration | 5 |
| MINIMUM_TRX_CURRENCY | Unspecified in this registration | 10 |
| REJECT_TRANSACTIONS | Unspecified in this registration | 3 |
| RaCustName | RaCustName | 13 |
| RaCustSetCode | RaCustSetCode | 12 |
| SUBLEDGER_CURRENCY | Unspecified in this registration | 8 |
| TrxTypeCode | TrxTypeCode | 15 |

### Source references and remaining artifact gate

- registration.
- task_map.
- migrator.
- view.
- test.

The declared shared exporter performs standard FSM task export using registered Fusion metadata; a user-authored field/member inventory is not required. Shared artifact checks and Data Loader source validation remain distinct from task-specific Ora Resource evaluation owned by Task Hook. Preserve the task-specific import-completeness requirement: generic FSM recognition is insufficient, and internal migration XML names do not establish outer CSV ZIP members. Standard export may be selected through its existing declared workflow. The current task graph is structurally ready; task-graph execution still requires a successful normal planner result and applicable runtime evidence. Unresolved transformation and completeness contracts remain preparation/import blockers. This authoring change neither creates an export-only graph nor bypasses normal planner, client or approval gates.

## Additional CodeSearch Contract Evidence

The developer authorized read-only SSH CodeSearch for the remaining gaps. The selected series is FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; source files were inspected in the existing materialized ashkumar_fphdev2 tree. Code establishes definitions and model mappings, not current customer values or permission to execute a new integration route.

### Currency precision

| Fact | Source Evidence | Contract Consequence |
|---|---|---|
| Native amount validator | SystemOptionEOImpl.java:72-111 reads CurrencyVA, matches CurrencyCode and uses Precision | Use the selected Minimum Entered Currency regular precision; never assume two decimals |
| Currency accessor | SystemOptionEO.xml:82-85 binds CurrencyVA to oracle.apps.fnd.applcore.nls.model.publicView.CurrencyPVO | Application precision is CurrencyPVO.Precision, not a field inferred from a label |
| Existing REST resource | CurrencyAM_GlPreferredCurrencyLovVOResources.xml binds preferredCurrenciesLOV to GlPreferredCurrencyLovVO, with create/update/delete disabled | Existing read-only REST lookup can supply the documented precision value through the already-selected core client |
| Precision versus ExtendedPrecision | GlPreferredCurrencyLovVO.xml:296-303 maps Precision to CurrencyPEO.Precision; ExtendedPrecision is a separate attribute at 330-342 | Request the actual Precision property; do not substitute the other field or MinimumAccountableUnit |
| Documentation correction | Existing Oracle Financials 26D preferredCurrenciesLOV GET response documents Precision as read-only int32 for regular currency decimal places | Earlier guidance missed this existing response property; the precision-source authoring gap is closed |
| Native boundary behavior | Validator converts BigDecimal to float, examines the resulting string and compares prec > len - idx - 2 | Do not claim this is an exact decimal-scale check. Preserve boundary QA for nonzero integer amounts at precision 0, very large values and scientific notation |

### Seeded option meanings and source validation

| Application Attribute | Lookup / Source Mapping | Proven Values | Runtime Boundary |
|---|---|---|---|
| NumberingType | SystemOptionEO.LookupNumberingTypeVA validates LookupCode; IntercompanyLookupVVO.NumberingTypeVC selects FUN_NUMBERING_TYPES; StandardLookupTypeSD.xml:511-562 | SYS = System generated; MAN = Manual; view application 0, set 0, enabled Y in inspected seed | XML/entity code semantics are verified; actual target CSV header/representation still requires the task template |
| AllowRejectFlag | SystemOptionEO.YesNoVA validates LookupCode via IntercompanyLookupVO.YesNoVC selecting FUN_YES_NO; StandardLookupTypeSD.xml:1038-1089 | Y = Yes; N = No; view application 0, set 0, enabled Y in inspected seed | Do not substitute generic YES_NO lookup or infer current target values from source seed |
| AparBatchFlag | Same YesNoVA validation; UI/business meaning remains Receivables distribution summarization | Y = Yes; N = No | Legacy metadata transfer labels do not redefine the active business meaning |
| GlBatchFlag and conversion type | SystemOptionEOImpl constants and entity defaults | Reset GlBatchFlag B; reset ExchgRateType Corporate | Hidden/reset behavior is not an ordinary-update default or a CSV column specification |

### Source-verified period status meanings

The FinFunIntercoSetup StandardLookupTypeSD.xml FUN_PERIOD_STATUS row defines C = Closed, N = Never opened, O = Open and S = Sweep in progress (source lines 120-195). These are inspected source meanings for interpreting diagnostics only. Calendar-replacement eligibility is delegated to core.data-loader and native FSM import enforcement; FSCR does not perform a separate C/N eligibility scan or require a period-status adapter for this task.

### Baseline and period source services

| Contract | Source-Verified Definition | Remaining Execution Gap |
|---|---|---|
| Current options candidate | SystemOptionService.java:122-134 defines findSystemOption(FindCriteria, FindControl), returning SystemOptionResult | Historical service evidence only. No FSCR baseline read or SOAP adapter is required; rely on Data Loader/native update handling without claiming a current-state comparison |
| Period read candidate | PeriodStatusService.java:123-134 defines findPeriodStatus(FindCriteria, FindControl), returning PeriodStatusResult; PeriodStatus.xsd/PeriodStatusVO.xml define native SDO field names | Historical native service evidence only; no FSCR adapter or period-status read is required for calendar-replacement eligibility. Delegate enforcement to Data Loader/native FSM import; no REST URL is inferred |
| Actual ADF edit lock | PeriodStatusVVO.OpenPeriodVC matches Status O and current calendar/period type. Entity hasOpenPeriod checks that both values exist and uses a capped existence check across matching rows | Historical UI behavior only; do not duplicate it as an FSCR pre-validation. Rely on the Data Loader/native FSM result for calendar-replacement acceptance |
| FSCR task identity | Existing core/shared clients derive the target pod from their selected properties file, defaulting to core/auth/fusionEnv.properties; the enclosing task manifest supplies task code/name and repository task context can carry task selection | No separate task-specific identity resolver or user-supplied pod is required. Existing client target checks and workflow approval gates remain authoritative |

Source links: entity implementation, seeded lookups, currency REST VO, period read interface.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.RESOLVE_REFERENCES | step | 10 | reference_lookup | resolved->ICSO.DERIVE_DEFAULTS;blocked->ICSO.ERROR | ICSO.VALIDATE_INPUT | stop | Resolve all applicable contracts above before default derivation or package generation; unresolved authority blocks execution |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.

## Contract Completion Requirements

Use the normal compiled task plan with the existing Data Loader preview/approval workflow. Native field/reference resolution, code acceptance, calendar eligibility and update/existence/conflict handling are delegated to Data Loader/Fusion. This task performs no independent baseline read, before/after comparison or no-change shortcut, and makes no guarantee that Data Loader compares current settings or preserves omitted values through a separate read. Keep supplied native data intact and report actual native results. Structural readiness is separate from behavioral evidence and merge authorization.
