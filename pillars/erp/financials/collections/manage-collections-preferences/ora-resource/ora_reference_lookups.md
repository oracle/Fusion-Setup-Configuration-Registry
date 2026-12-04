# Preferences reference resolution

Source-bounded task rules for Manage Collections Preferences (IEX_MANAGE_COLLECTIONS_PREFERENCES). Unqualified question/reference contracts stop only affected requested changes. This node is fully authored as an evidence review with explicit failure boundaries; no live qualification is claimed.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_collections_set | Every set-scoped design | Exact SetCode; supplied BU context | FSM import only: PreferenceServiceAMImpl.importData -> SetIdSetCodeKey; no callable public preflight qualified | SetId from SetCode; separate actual BU/reference-group assignment receipt when needed | Exact code; never infer a code from a name or equal numeric IDs | Fusion maps SetCode to SetId when a row is returned; local evidence classification fills no surrogate | Null lookup leaves the element unchanged; EO SetId validation uses IEX:::INVALID_REFERENCE_SET. Duplicate helper behavior is not proved; clarify ambiguity before submission |
| verify_preferences_question | Every changed preference | QuestionnaireCode; requested scope; reviewed question contract | Local evaluation of reviewed task UI/import/seed evidence and current exact-task baseline; not a network operation | Owning task, typed value slot and global or set scope | Only explicitly source-qualified Preferences questions; four Methods codes are always excluded | Accept only the explicit question/type/scope matrix in the task adapter and reviewed source register; reject any other question before candidate generation. Do not infer a contract from a baseline row | Unknown question/type/scope stops that row; absence from a baseline alone does not prove create is unsupported |
| resolve_preferences_choice | Question-specific code choice | QuestionnaireCode; supplied exact code or qualified label mapping | FSM EO list validation: question-specific CollLookupVA -> CollLookupVO; no callable public preflight qualified | LookupCode for the exact lookup type; label-to-code mapping evidence if a label is supplied | Business level uses IEX_BUSINESS_LVL; enabled and active-date filters apply. Never extend that binding to other questions | Preserve the exact reviewed portable code. For COLLECTIONS_BUSINESS_LEVEL require one current target-bound RESOLVER-PREF-CHOICE receipt for the exact question, set and requested value; seed data alone is insufficient. Other choices require their own binding and target evidence; missing evidence stops only that changed row | EO list failure is IEX:::INVALID_PREFERENCE; unknown binding or ambiguous label stops the affected row; absent optional preflight does not disprove the import validator |
| resolve_preferences_aging | DEFAULT_AGING_METHOD changes | BucketSetCode and BucketName | FSM import only: SetIdSetCodeKey -> UniqueBucketNameAltKey(SetId,BucketName) -> AgingBucketId | BucketSetId and AgingBucketId; active non-INTTIER record; EO validation scope | Composite unique key; EO AgingBucketsVA additionally binds PSetId=0. Do not infer arbitrary set support | Fusion fills BucketSetId and QuestionnaireNumberValue only on successful lookup; retain portable BucketSetCode/BucketName | Null helper result leaves mapped values unchanged; active EO list validation emits IEX:::INVALID_PREFERENCE. Missing, ambiguous or incompatible scope blocks that row |
| resolve_preferences_template | Correspondence notice/template changes | Notice kind; exact template identifier; set; target evidence | UI-only ReportService.getReportDefinition/getTemplateIds for Dispute, Promise or Payment ConfirmationDelivery.xdo; no callable public preflight qualified | Actual template identifier and applicable notice/report relationship | Exact membership for the corresponding report; a caught service error is not an empty configured list | No automatic template receipt or invented endpoint. A changed template requires independently reviewed current target/report membership evidence under RESOLVER-PREF-CORRESPONDENCE; absent qualification stops that row. Preserve unchanged templates without requiring a fresh lookup. Do not claim source-proven import membership validation | Import-side template membership validation remains unqualified. Do not label this resolver Confirmed or submit an invalid template merely to obtain an error |
| resolve_preferences_currency_rate | Currency or conversion changes | QuestionnaireCode; exact currency or ConversionType; target evidence | Rate: active EO DailyConversionTypeVA -> GL_DAILY_CONVERSION_TYPES; currency: UI CurrencyVA only, EO currency list validator commented out | Configured currency or ConversionType, with question-specific type/scope | EXCHANGE_RATE_TYPE stores ConversionType and excludes EMU FIXED/User; IEX_ESS_GLOBAL_CURRENCY_CODE is global | Preserve exact portable codes. Changed currency/rate requires its own current target evidence under RESOLVER-PREF-CURRENCY-RATE; missing qualification stops that row. Preserve unchanged currency/rate without lookup. Do not treat a commented currency validator as executable validation | Rate EO failure is IEX:::INVALID_PREFERENCE. Do not claim currency import membership validation from commented code; unknown or ambiguous evidence stops the affected row |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| FSM set import resolution | PreferenceServiceAMImpl.importData resolves SetCode via SetIdSetCodeKey to SetId; exceptions surface through MigratorStatus. This source mechanism is not a public GET operation. |
| FSM aging import resolution | For DEFAULT_AGING_METHOD only, resolve BucketSetCode then composite BucketSetId and BucketName through UniqueBucketNameAltKey to AgingBucketId. Do not serialize a copied surrogate as a portable key. |
| Business-level binding | QuestionnaireDummyVO uses IEX_BUSINESS_LVL LookupCode for package value and Meaning for display. IexLookupTypeSD seeds Customer 1_PARTY, Account 2_ACCOUNT, Site 3_SITE; verify current target values when required. |
| Rate binding | DailyConversionTypeVO reads GL_DAILY_CONVERSION_TYPES, stores ConversionType and displays UserConversionType; excludes EMU FIXED and User. |
| Correspondence templates | The three programmatic template VOs use /Financials/Collections/Correspondence/DisputeConfirmationDelivery.xdo, PromiseConfirmationDelivery.xdo and PaymentConfirmationDelivery.xdo respectively, through getReportDefinition/getTemplateIds. Empty choices after a service error do not prove that no templates exist. Import membership validation remains unqualified. |
| Unqualified public preflight | Do not invent an endpoint or bypass the active workflow. Source-proven FSM import validation and optional preflight availability are separate contracts; retain the exact evidence gap and normal candidate approvals. |

## Evidence Evaluation

| Situation | What Happens |
|---|---|
| Local action boundary | Classify only normalized input and evidence from preceding workflow steps against these contracts. This node issues no REST request, invokes no internal component and performs no import. |
| Confirmed import fallback | An unavailable optional public preflight is recorded as unavailable; retain exact import keys, mapping and failure surface for separately approved core execution. A current zero-match or ambiguity remains a data issue. |
| Partial resolver | Keep its evidence status Partial and affected-field blocker in the adapter. A compiled ready authoring graph is not resolver closure, candidate readiness or live qualification. Do not remove the blocker merely because this stop behavior is fully authored. |
| Missing runtime evidence | Return issues for the affected row; do not invent lookup values or silently accept an application-validation override. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PREF.LOOKUPS | step | 20 | evaluate_result | pass->PREF.DEPENDENCIES;fail->RETURN_ISSUES | PREF.INPUT | stop | Always |


## Reviewed evidence and limits

| Source ID | Public reference or source component | Use boundary |
|---|---|---|
| SRC-CODE-PREFERENCESERVICEAMIMPL-JAVA | PreferenceServiceAMImpl.java | exportData/importData: IEX_APP_PREFERENCE; internal IEX_PREFERENCE.xml; SetCode alternate-key resolution; aging-specific composite resolution; AltKey remap; readXML(-1,true,true); root commit; MigratorStatus processing error. |
| SRC-CODE-IEXQUESTIONNAIREITEMVO-XML | IexQuestionnaireItemVO.xml | EntityUsage IexQuestionnaireItemEO and read-only set join; SetCode reference; ordered package-backed attributes; WHO fields read-only; aging display references; AltKey. |
| SRC-CODE-IEXQUESTIONNAIREITEMEO-XML | IexQuestionnaireItemEO.xml | AltKey QuestionnaireCode + SetId; unique-key validation; mandatory question/set; WHO history; typed values; conditional list validation, past-date validation; currency validator is commented out. |
| SRC-CODE-IEXQUESTIONNAIREITEMEOIMPL-JAVA | IexQuestionnaireItemEOImpl.java | validateQuestionnaireNumberValue: named numeric controls nonnegative, SEARCH_MINIMUM positive; validateSendDunningTrxThreshold nonnegative; exactly one typed value, special SetId0 internal sentinel exception. No invented upper bound or synthesized sentinel. |
| SRC-CODE-QUESTIONNAIREITEMVO-XML | QuestionnaireItemVO.xml | Where clause enumerates four Methods-owned question codes; shared IexQuestionnaireItemEO. Preserve all four and all unrelated rows. |
| SRC-CODE-QUESTIONNAIREVO-XML | QuestionnaireVO.xml | Where clause owns COLLECTIONS_BUSINESS_LEVEL, DEFAULT_AGING_SUMMARIZATION, EXCHANGE_RATE_TYPE, DEFAULT_CORRESP_METHOD, MISSING_AP_NAME, scoped by SetId. Shared EO; no import authorization inferred from UI. |
| SRC-CODE-PROMISEGRACEPERIODVO-XML | PromiseGracePeriodVO.xml | IEX_PTP_GRACE_PERIOD explicitly constrained to SET_ID=0 and QuestionnaireNumberValue. Fresh export supplies portable COMMON code for this baseline. |
| SRC-CODE-QUESTIONNAIREDUMMYVO-XML | QuestionnaireDummyVO.xml | CollectionsBusinessLevel LOV binds LookupCode, displays Meaning from IEX_BUSINESS_LVL; similar summarization/correspondence choices; exchange conversion display maps ConversionType, not UserConversionType; set name differs from portable SetCode. |
| SRC-CODE-CORRESPONDENCEVO-XML | CorrespondenceVO.xml | Six codes: IEX_DISPUTE_CONFIRMATION/TEMPLATE, IEX_PROMISE_CONFIRMATION/TEMPLATE, IEX_PAYMENT_CONFIRMATION/TEMPLATE. Shared EO and per-set records. No adjustment persistence inferred from Help example. |
| SRC-CODE-DAILYCONVERSIONTYPEVO-XML | DailyConversionTypeVO.xml | GL_DAILY_CONVERSION_TYPES; ConversionType key, UserConversionType display; excludes EMU FIXED and User. UI STARTSWITH criteria is not an exact runtime match contract. |
| SRC-CODE-DISPUTETEMPLATEVOIMPL-JAVA | DisputeTemplateVOImpl.java | executeQueryForCollection calls BIPUtil ReportService.getReportDefinition on /Financials/Collections/Correspondence/DisputeConfirmationDelivery.xdo then getTemplateIds; fills TemplateName/TemplateNameDisplay. Logged service failures may produce empty choices; this is not a public preflight API. |
| SRC-HELP-PREFERENCES | https://docs.oracle.com/en/cloud/saas/financials/26c/fairp/define-collections-preferences.html | Business grouping, Account choice, global promise-grace purpose, currency/metric and correspondence defaults. Examples are not defaults or a proven import contract; do not generalize the illustrated 1-9999 range to all controls. |
| SRC-CODE-SETUPQUESTIONNAIREAMIMPL-JAVA | SetupQuestionnaireAMImpl.java | saveQuestionnaireSummary handles five set preferences; insertGlobalPreference uses individual global VOs; saveCorrespondenceSummary persists six dispute/promise/payment controls. Adjustment persistence blocks are commented out. UI MissingApName default and UI row deletion do not establish import defaults or CSV deletion. Inline bankruptcy SQL is source evidence only; no database execution is authorized. |
| SRC-CODE-SETUPQUESTIONNAIREAM-XML | SetupQuestionnaireAM.xml | ViewUsage wires set/global questionnaire, promise grace, currency, rates, correspondence and process controls. Provides exact task-owned follow-up component identities; a ViewUsage is not an import contract. |
| SRC-CODE-COLLLOOKUPVO-XML | CollLookupVO.xml | IEX_LOOKUPS_V query filters NVL(ENABLED_FLAG,Y)=Y and current date between active dates. findByLookupType binds pLookupType and requires EnabledFlag Y. LookupCode is stored, Meaning displayed. No public REST operation or current pod lookup contents is proved. |
| SRC-CODE-AGINGBUCKETSPVO-XML | AgingBucketsPVO.xml | AgingBucketsPEO read-only EntityUsage; filters STATUS=A and AGING_TYPE not INTTIER; UniqueBucketNameAltKey delegates to the entity key. EO AgingBucketsVA applies SetIdStrippingVOCriteria with PSetId=0, a distinct validation boundary from import composite-key resolution. No target configured aging row is inferred. |
| SRC-CODE-AGINGBUCKETSPEO-XML | AgingBucketsPEO.xml | Read-only AR_AGING_BUCKETS entity; UniqueBucketNameAltKey is explicitly unique and ordered SetId, BucketName. This closes the composite-key source edge used by PreferenceServiceAMImpl; it does not prove target data or target-release execution. |
| SRC-CODE-QUESTIONNAIREITEMSEEDSD-XML | QuestionnaireItemSeedSD.xml | Thirty-seven seed rows contain question codes, typed values and SetId zero, including Preferences and four Methods-owned controls. A seed value is not an authorized customer default, and SetId zero in seed data alone does not establish global-only scope. |
| SRC-CODE-CURRENCYCODEVO-XML | CurrencyCodeVO.xml | Where clause explicitly fixes IEX_ESS_GLOBAL_CURRENCY_CODE at SET_ID=0; QuestionnaireVarcharValue has CurrencyVA choice binding. The EO currency list validator is commented out, so UI selection does not prove import-side currency existence validation. |
| SRC-CODE-PROMISETEMPLATEVOIMPL-JAVA | PromiseTemplateVOImpl.java | BIPUtil.getReportService(null), getReportDefinition(/Financials/Collections/Correspondence/PromiseConfirmationDelivery.xdo), getTemplateIds; programmatic template rows. Not a public read-only REST path or proof that import validates template membership. |
| SRC-CODE-PAYMENTTEMPLATEVOIMPL-JAVA | PaymentTemplateVOImpl.java | BIPUtil.getReportService(null), getReportDefinition(/Financials/Collections/Correspondence/PaymentConfirmationDelivery.xdo), getTemplateIds; programmatic template rows. Not a public read-only REST path or proof that import validates template membership. |

Exact internal source locations and captured revisions remain in the developer project Source Register. Target import qualification remains NOT RUN. Public current-release index is 26D; the Preferences Help topic used is 26C after the exact 26D page was inaccessible. No release equivalence is assumed.

## Question-scoped runtime validation

The offline task adapter evaluates carrier-field blockers against the actual
QuestionnaireCode. IEX_PTP_GRACE_PERIOD uses QuestionnaireNumberValue and does
not require an aging reference. Its global scope, integer, nonnegative, typed
slot, baseline and preservation checks remain mandatory.

COLLECTIONS_BUSINESS_LEVEL requires its own RESOLVER-PREF-CHOICE evidence,
rather than currency/rate evidence. A prerequisite must have status satisfied,
entity IEX_APP_PREFERENCE, field QuestionnaireVarcharValue, the exact targetKey
(QuestionnaireCode and SetCode), the requested value, integer matchCount1 and
a nonblank evidence reference. Zero matches, multiple matches, another set,
another value, generic currency evidence and an override status do not qualify
this choice. This resource performs no lookup and supplies no receipt itself.

Aging, currency/rate, correspondence-template and unknown-question blockers
remain applicable to their affected flows. The four former whole-plan gaps are implemented as explicit conditional stop
contracts. Their underlying evidence limitations remain for affected changes;
compilation is not target qualification or permission to submit.

Sources: SRC-CODE-IEXQUESTIONNAIREITEMEO-XML,
SRC-CODE-PROMISEGRACEPERIODVO-XML, SRC-CODE-QUESTIONNAIREDUMMYVO-XML.
