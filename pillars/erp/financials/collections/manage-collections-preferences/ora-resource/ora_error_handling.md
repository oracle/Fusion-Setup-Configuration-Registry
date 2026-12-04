# Preferences outcome and recovery boundaries

Source-bounded task rules for Manage Collections Preferences (IEX_MANAGE_COLLECTIONS_PREFERENCES). Unresolved contracts remain TBD and block the affected executable node. No live qualification is claimed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing aging/template or invalid set | Stop the affected design; distinguish a no-match from unavailable preflight. Never invent or auto-create a dependency. |
| IEX:::INVALID_REFERENCE_SET or IEX:::INVALID_PREFERENCE | Retain permitted process diagnostics; resolve the exact set/value/type context. No automatic live retry. |
| IEX:::POSITIVE_NUM_REQUIRED or IEX:::IEX_INCEPTION_DATE | Return the source-backed numeric/date condition for the exact question. Do not extend it to unrelated fields. |
| Import timeout, lost response, partial or unknown outcome | Use the selected status/read/export route to establish persisted state before any new mutation. Never replay a candidate. |
| Restoration | Use a fresh separately approved supported update to restore the captured baseline; retain corresponding promise/correspondence job ownership if any were created. Unverified cleanup is not success. |
| Create or mixed create/update request | Outside this delivery. Reject the entire request before candidate generation and ask for an updates-only request; do not silently drop rows. Product create mechanisms are documented separately. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Business design | Complete normalized design, exact scope and reference evidence, preservation rules, unresolved limitations and cleanup plan; obtain design confirmation. |
| Execution | Active core exact environment/task, operation/counts/validation and immutable identity/binding; obtain that core contract approval for one candidate only. |
| Result | Terminal process outcome, requested/processed/failed counts, warnings, fresh read-back and runtime proof; label NOT RUN, CONDITIONAL or unresolved honestly. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Task-owned runtime | No direct REST/browser writes, task-local core replacement or forbidden session-state persistence. Run Book and Data Loader own writes. |
| Mutation authority | Static generation or semantic approval does not authorize a live candidate. |
| Evidence gap | No false PASS, fabricated dialogue, assumed maximum volume, false cleanup or contribution with required live coverage unexecuted. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PREF.GOVERNANCE | step | 60 | execution_gate | pass->RETURN_SUCCESS;fail->RETURN_ISSUES | PREF.DESIGN | stop | Always |
| RETURN_SUCCESS | terminal | 70 | terminal | none | PREF.GOVERNANCE | stop | Validation results only |
| RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Any reached failure |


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

## Guarded failures

Unsafe paths or changed directory identity stop preparation without overwriting
existing evidence. Missing/mismatched/ambiguous actor evidence or a changed
profile stops before the business request, including replacement-token requests.
Preserve native partial outcomes and external IDs; never retry Fusion work to
repair a local report or token-usage-log failure. Do not persist tokens, raw
self-details responses or cache contents. Use a fresh native reviewed candidate
after any binding change; see ../references/guarded-execution.md.
