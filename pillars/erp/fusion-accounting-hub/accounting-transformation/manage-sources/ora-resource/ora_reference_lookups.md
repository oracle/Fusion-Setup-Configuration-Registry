# Manage Sources Reference Lookups

Use only these read-only REST lookups during validation and default derivation. Their results do not authorize a REST Data Loader create, update, or delete.

Use `core.auth.fusion-oauth-authentication` for the selected environment and
`core.fusion-api.rest-api-client` for transport. Send `REST-Framework-Version: 9`
on every request. Confirm requested fields, supported filters, and child paths
against the current describe/response contract before using them. A missing or
ambiguous contract blocks that lookup; do not guess fields or substitute an
endpoint. Keep lookup evidence bound to the same environment and application
as the prepared loader source.

## Lookup Type Selection

| Step | Required Behavior |
|---|---|
| Resolve type metadata | Use genericLookups to retrieve LookupType, Meaning, ViewApplicationId and Description. Verify the current describe contract. Search the request against type-level LookupType or Meaning, page until hasMore=false, and preserve returned labels. Meanings on the lookupCodes child describe individual values and must not be used to decide whether a type name matches. |
| Filter eligibility | Resolve the type ViewApplicationId to exactly one APPLICATION_ID row in Eligible Lookup Applications, preserving its APPLICATION_SHORT_NAME and APPLICATION_NAME. Apply an explicit lookup application if supplied; otherwise evaluate all supported applications. The source-owning FAH application does not restrict lookup-application eligibility. Missing or conflicting mappings block. |
| Prefer exact matches | Compare the requested type code or meaning to the eligible type-level LookupType and Meaning. One exact record is selected automatically even when other partial matches exist; do not ask the user to select it again. More than one distinct exact application/type record remains ambiguous and requires selection. Exact equality takes precedence over contains matching. |
| Offer containing matches | Only when no eligible exact record exists, find every eligible type whose LookupType or Meaning contains the requested text, including case-insensitive equivalents where the supported query permits, or by complete in-memory comparison. Use safe literal escaping for filters and complete pagination; do not broaden only to matching individual lookup values. Present a table with Lookup type code, Lookup type meaning, Lookup application code/name and Description when available. Ask which type to use, even when only one non-exact candidate remains. |
| Validate selected values | Use the selected genericLookups parent record and its lookupCodes child through the returned same-environment child link or a current describe-declared route. Retain links on the selected parent request when needed; never invent or reconstruct an opaque parent key. Request LookupCode, Meaning, EnabledFlag, StartDateActive and EndDateActive through the current contract. Follow all pages until hasMore=false and require at least one available matching value under that exact parent using Lookup Value Availability below. Multiple values under one selected type are not multiple type matches and require no value selection. Lookup-source validation uses genericLookups and this child, with no LOV substitute. |
| Populate source fields | Use the selected genericLookups type Meaning for accountingSetupSources.LookupType. Match its ViewApplicationId to exactly one APPLICATION_ID row in Eligible Lookup Applications; use that row APPLICATION_NAME for ViewApplicationName and retain APPLICATION_SHORT_NAME as the lookup application code. Retain child value meanings only as validation evidence, never as the type Meaning. Missing, ambiguous or conflicting application mappings block preparation. |
| Continue normal creation | A uniquely resolved exact type or explicitly selected containing candidate permits remaining source validation and normal Data Loader confirmation, not immediate mutation. Retain the selected type code, type meaning and lookup application in the internal validated preflight/preview artifacts. After validation, display only core.data-loader's returned Business Object Validation Markdown and its single approval question; do not add an Attribute / Value table or another confirmation. |

## Lookup Value Availability

For ordinary lookup-source validation, the Lookup Details search is the selected genericLookups parent's returned lookupCodes child (or its current describe-declared child route), not a guessed endpoint. Validate a matching returned child record under that exact lookup type/application. When the request selects only a lookup type, require at least one qualifying child; do not ask the user to select an individual value. When a particular value was requested, match that value before evaluating availability.

Record the search date and timezone once: use the requested search date, or the current validation date when none was supplied. A matching value is available only when all three conditions hold:

- EnabledFlag is Y (or Boolean true when that is the current field contract); disabled or null flags do not qualify.
- StartDateActive is explicitly null or on/before the search date.
- EndDateActive is explicitly null or on/after the search date.

Both date boundaries are inclusive. A null start date means no lower limit; a null end date means no upper limit. With both dates null, an enabled matching value is available. Missing fields are not explicit nulls; missing/unparseable status or dates leave that candidate unresolved. With complete parent identity and pagination, one proven available matching child is sufficient. If none qualifies and any required candidate evidence is unresolved, report incomplete validation rather than no available value. Only a complete, fully evaluated search with no qualifying match proves no available value for that search date. Unavailable contracts, ambiguous identity, failed reads and incomplete pagination block validation. Do not infer availability from record presence, HTTP 200 or a search/finder name alone. Retain the matching identity, flag, dates, search date/timezone and pagination evidence. Never enable or edit lookup values to make source validation pass.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_source_split_assignments | SplitTransactionFlag or a supported alias is supplied | Resolved source-owning ApplicationId; complete application event-class set from resolve_accounting_event_class; current EventSources from find_existing_accounting_source or validated proposed assignments; requested flag and selected classes | Count distinct event classes associated with the resolved application across the complete collection before any selected-class filter; never substitute the number of source assignments. With one application class route to Sources and resolve its relevant source assignment. With multiple application classes route only to the specific selected EventSources assignments, even when the source has only one assignment. Explicitly resolve every selected class to one current or validated proposed source assignment; reject duplicates, conflicts or absent assignments. For enablement require LevelCode L on each affected assignment using current levels for existing rows and validated proposed levels for new rows. Do not replace an existing level with a proposed value. | Complete application class set/count, exact affected source assignment identities, Sources/EventSources placement and current/proposed Line eligibility evidence | Zero/incomplete application classes, unresolved class or assignment identity/scope, or unsupported mapping blocks routing. Header H or missing/ambiguous/unreadable assignment levels block enablement. Explicit disablement skips enable-only checks but retains application-count placement and exact-assignment requirements. |
| resolve_segment_label | Both Accounting Flexfield segment labels and additional XLA qualifiers have been retrieved completely | Complete resolve_coa_segment_labels SegmentLabelCode/Name pairs; complete resolve_xla_segment_qualifiers LookupCode/Meaning pairs; explicit OTHER / Other fallback; requested code or display name; same configured environment and authenticated context | Build one valid list with origins: Accounting Flexfield segment label uses SegmentLabelCode / Name, XLA qualifier uses LookupCode / Meaning. Combine both lists and remove identical code/name duplicates, retaining provenance. Add the explicit skill fallback OTHER / Other if that exact pair is absent from the complete results. Accept a requested code or display name only when it identifies exactly one distinct code/name pair. Different codes with the same matching name or conflicting names for one matching code remain ambiguous. | Populate accountingSetupSources.SegmentLabelCode with the resolved display name: segment label Name, XLA qualifier Meaning, or explicit fallback Other. Retain the technical code and origin as evidence, not the outbound value. | Reject missing or ambiguous matches. Both API retrievals must succeed completely in the same context, even for OTHER. The fallback is a skill rule, not evidence that the UI LOV hardcodes OTHER; it replaces neither API retrieval. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_event_class_split_enabled | Split / Enable Group / Enable Group By (SplitTransactionFlag) enablement is requested during source configuration or event-source assignment creation or update | Resolved ApplicationId and every affected EventClassCode identified by resolve_source_split_assignments | /fscmRestApi/resources/11.13.18.05/accountingHubApplications; retrieve the matched application's event-class records through the current describe-declared or returned same-environment child link | ApplicationId and event-class identity, including EventClassCode and GroupSourceDataOnImportFlag | Resolve exactly the selected application and associated event class, using supported query metadata and complete child pagination. Read GroupSourceDataOnImportFlag from that event-class record, not from accountingEventClassesLOV or a source flag. For multiple selected classes, resolve each independently. Normalize Boolean true/false and Y/N by meaning. | Per-application/event-class GroupSourceDataOnImportFlag and enabled/disabled evidence bound to the target environment; enabled means Split is available | Missing or ambiguous application/class, missing flag, unsupported child contract, failed reads or incomplete pagination blocks enablement. Disabled is a resolved ineligible result, not permission to enable the event-class flag. Do not infer enablement from existing SplitTransactionFlag values. |
| resolve_subledger_application | Application or ApplicationId is supplied | Application, ApplicationId | /fscmRestApi/resources/11.13.18.05/subledgerApplicationsLOV | ApplicationId, ApplicationName, ApplicationShortName, and availability fields exposed by the current response | Return exactly one currently available application matching the supplied ID, name, or approved short name. If both ID and name are supplied they must identify the same application. After resolution, classify the source-owning application as FAH only when its returned ApplicationId is an integer greater than 30000. Compare numerically without floating-point precision loss; do not classify from the application name or short name. Source create, update, delete and event-source assignment preparation require this FAH eligibility. | ApplicationId, ApplicationName, application availability and FAH mutation-eligibility evidence | Stop; do not derive or guess ApplicationId, and do not prepare a source action for an unavailable or conflicting application. For a mutation, block when the resolved ID is missing, noninteger, or less than or equal to 30000; report that only FAH applications with ApplicationId greater than 30000 support source changes through this skill. |
| resolve_accounting_event_class | An EventSources assignment is prepared, automatic defaults are expanded, or SplitTransactionFlag placement is resolved | ApplicationId and optional EventClassCode or EventClass; automatic-default scope from ora_defaulting_rules.md | /fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV | ApplicationId, EventClassCode, EventClassName; ProcessCategoryCode and EventClassDescription when exposed | Scope by resolved ApplicationId using supported query metadata and exhaust all pages. For Split placement count distinct application-associated EventClassCode values before filtering for selected classes; never count only source assignments or selected results. For automatic defaults retain the complete application set. Otherwise match supplied code exactly to EventClassCode or supplied name to EventClassName; both must identify the same row. If selection is omitted, derive only the sole available class outside automatic-default policy. Do not request EventClass or Entity fields unless current metadata exposes them. | EventClassCode, EventClassName, ApplicationId, optional returned context; complete application class set/count for Split placement and automatic defaults | Stop for zero available classes, conflicting identities, ambiguous exact matches, or incomplete results. Do not replace an invalid explicit class; request a selection for an omitted class with multiple choices only outside the automatic-default policy. |
| derive_application_source_identity | A create request omits SourceName, SourceCode, or both | Available ApplicationId; supplied SourceName or SourceCode; source purpose when available | /fscmRestApi/resources/11.13.18.05/accountingSetupSources | Complete paginated application-scoped SourceName and SourceCode set, plus source identity fields needed to distinguish records | Read the complete resolved-application source set. Derive only missing identity fields from purpose or the supplied counterpart and a consistent observed convention; preserve supplied values. Require SourceCode [A-Z][A-Z0-9_]{0,29}, length 1-30; uppercase/normalize derived tokens and prefix S_ or a proven letter-leading convention when a derived candidate starts with digit/underscore. SourceName is required, nonblank and at most 80 characters with no first-character or uppercase-code restriction; preserve lowercase, spaces, digits and other metadata-supported characters. Keep derived candidates within limits and recheck both application-local uniqueness pairs after every change. Never repair or truncate supplied identity fields silently. | Derived SourceName, SourceCode, naming-convention evidence, collision-check evidence | Stop if the application is unavailable, the source set cannot be read completely, both identity and usable purpose are absent, the convention is ambiguous, or no unique compliant pair can be derived. |
| find_existing_accounting_source | Before create, update, or delete preparation | ApplicationId and either SourceCode or SourceName | /fscmRestApi/resources/11.13.18.05/accountingSetupSources | Source identity, source configuration and complete EventSources | Within the resolved application, return candidates matching either the exact SourceCode or exact SourceName; evaluate both uniqueness pairs before create. For an existing source's assignment, match the requested EventClassCode exactly against that source's complete EventSources collection. For add/ensure requests, compare a matching assignment's LevelCode under the no-op/conflict rules; a complete no-match permits new-assignment validation. For assignment DELETE, require exactly one existing class match and prepare only its deletion. For parent Source DELETE, require exactly one existing parent and use the current registered DELETE keys. Deletion has no in-use/usage precheck; Fusion enforces usage and dependency restrictions during approved processing. Never match an assignment belonging to a different source or application. | Existing source identity, current definition, complete EventSources and exact target keys | For create, a complete no-match permits new-source preparation. Update and delete require exactly one existing target; report an absent or ambiguous target without mutation. Multiple candidates block |
| resolve_lookup_type | A lookup-type association is requested by type code or type meaning, with optional lookup application | Requested type code or meaning; optional application; Eligible Lookup Applications table | /fscmRestApi/resources/11.13.18.05/genericLookups and the selected parent returned lookupCodes child link or current describe-declared child route | Parent: LookupType, Meaning, ViewApplicationId, Description; lookupCodes child: LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Apply Lookup Type Selection above. Complete pagination and match type-level LookupType or Meaning. Filter eligibility by ViewApplicationId mapped to supported APPLICATION_ID, applying any explicit lookup application. Select one exact type automatically; multiple exact matches require selection. Only with no exact match, present containing type-code/type-meaning candidates and wait for selection. Validate matching values through the selected genericLookups parent lookupCodes child using Lookup Value Availability, never through a substitute LOV endpoint. | Source LookupType is the selected parent type Meaning. ViewApplicationName is APPLICATION_NAME from the unique supported row whose APPLICATION_ID equals ViewApplicationId. Retain type identity/meaning, supported application row, selection and complete child-value evidence. | No exact match alone is not not-found: offer eligible containing types with meanings. No candidates or available values, inaccessible/missing child contract, incomplete metadata/pagination or unresolved application mapping blocks. Multiple exact types and non-exact candidates require selection. Never pick a similar record automatically or invent an opaque key. |
| resolve_coa_segment_labels | Segment or flexfield source configuration requires a segment label | Accounting Flexfield ApplicationId 101, KeyFlexfieldCode GL#; configured environment and authenticated session | /fscmRestApi/resources/11.13.18.05/keyFlexfields/101,GL%23/child/segmentLabels | SegmentLabelCode, Name | GET through the shared REST client using the configured environment and authenticated context. Confirm the current response contract; retrieve every page until hasMore=false. Retain each SegmentLabelCode/Name pair, excluding SegmentLabelCode GL_GLOBAL, and preserve returned names unchanged. No FSM export, CSV or separate language check is required. | Complete filtered technical-code/display-name pairs and REST target/pagination provenance for resolve_segment_label | Denied access, failed requests, unavailable resource, missing fields, empty code/name, target mismatch or partial pagination blocks validation. A complete zero-row result is an empty contribution, not a requested-label match. |
| resolve_xla_segment_qualifiers | Segment or flexfield source configuration requires a segment label | ApplicationCode XLA; LookupType XLA_FLEXFIELD_SEGMENTS_QUAL; configured environment and authenticated context | /fscmRestApi/resources/11.13.18.05/genericLookups and the matched parent lookupCodes child link, whose documented shape is /fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes | Parent lookup-type/application identity and returned item/child links or key; child LookupCode, Meaning | Locate the exact lookup type for ApplicationCode XLA and LookupType XLA_FLEXFIELD_SEGMENTS_QUAL using only finder/filter parameters and identity fields declared by current environment REST metadata. Where ApplicationCode is not a queryable attribute, use a metadata-supported finder/application identity mapping, not a guessed filter. Resolve one unambiguous parent; complete parent search pagination. Obtain genericLookups_Id from the API response or follow its same-environment lookupCodes child link; never construct an opaque key. GET every child page until hasMore=false and retain LookupCode/Meaning unchanged. No genericLookupsLOV substitute or separate session-language check. | Complete additional qualifier pairs with returned parent identity, child-link, target and pagination evidence for resolve_segment_label; that resolver adds the explicit OTHER / Other fallback | Denied access, unavailable/no matching lookup type, ambiguous parent, inaccessible/missing child route, failed requests, missing fields, empty code/meaning, target mismatch or partial pagination blocks validation, rather than supplying an empty qualifier list. Only a successful complete zero-row child response is an empty contribution; OTHER does not excuse a failure. |
| resolve_source_value_set | A value-set association is requested through FlexValueSet or ValueSetCode | Supplied value-set code; resolved source datatype and configured environment | /fscmRestApi/resources/11.13.18.05/valueSets through core.fusion-api.apps-common.value-sets and its shared REST client | ValueSetCode; response identity such as @context.key, item link or ValueSetId when exposed; availability, datatype and validation attributes only when exposed by the current contract | Read the owning core value-set guidance and verify current metadata before querying. Use the advertised ValueSetCodeFinder/ValueSetCode bind or a supported exact code filter; otherwise read all pages and compare codes locally. Preserve filter/bind values through pagination until hasMore=false. Require one exact canonical code match, not a description/substring or first-row match. If both input aliases are supplied, resolve them to the same record or block. Require the returned canonical code and complete unique-match evidence. Retain any response-provided @context.key, item link or ValueSetId when exposed; do not require or fabricate an additional numeric ID. Use only returned same-environment links for any required detail read; never construct an opaque key. First enforce the Date-source exclusion in ora_input_validation.md: DatatypeCode D cannot receive a value-set association through either ValueSetCode or FlexValueSet. For C and N, apply additional availability/datatype/validation restrictions only where declared by current source/loader metadata; do not invent further restrictions or require populated child values merely to associate the value set. | Returned canonical ValueSetCode in accountingSetupSources.ValueSetCode; retain exact identity, target and complete-match evidence. FlexValueSet is an input alias, not an additional outbound field. | Zero exact matches, multiple distinct matches, conflicting aliases, failed or partial reads, target mismatch, unsupported mapping or an exposed incompatibility blocks preparation. Do not create/alter a value set or its values, substitute a lookup/segment association or use a live source write to discover validity. |
| resolve_dimension_feature | DimensionFlag enablement is explicitly requested, after the source-owning application is resolved | Resolved ApplicationId; LookupType ORA_ERP_CONTROLLED_CONFIG; LookupCode XLA_37929646; selected target and current validation date | /fscmRestApi/resources/11.13.18.05/genericLookups and the exact parent's returned same-environment lookupCodes child link; alternative /fscmRestApi/resources/11.13.18.05/accountingSetupSources, after current describe confirms the selected branch contracts | Feature branch: parent LookupType and returned identity/lookupCodes link; child LookupCode, EnabledFlag, StartDateActive, EndDateActive. Application-source branch: ApplicationId, SourceId, SourceCode, SourceName, DimensionFlag | Apply OR semantics: either independently validated branch passes the application prerequisite. Verify the feature branch through genericLookups using the core shared REST client and selected environment. Inspect the current parent/child describe contracts; locate exactly one parent with LookupType ORA_ERP_CONTROLLED_CONFIG using supported filters/finders or complete pagination. Follow its returned same-environment lookupCodes child link; never fabricate an opaque parent key. Retrieve every relevant child page and resolve exactly one LookupCode XLA_37929646 under that parent. Request and inspect EnabledFlag, StartDateActive and EndDateActive on that exact code record. Capture the current validation date and timezone once. The code qualifies only when EnabledFlag is exactly Y AND (StartDateActive is explicitly null or on/before the current date) AND (EndDateActive is explicitly null or on/after the current date). Date boundaries are inclusive. A null start date imposes no start restriction; a null end date imposes no expiration. Missing attributes are not null; missing/unparseable dates, unavailable contracts, ambiguous matches or incomplete reads leave this branch unproven. N or null EnabledFlag, a future start date or an expired end date do not qualify. Do not infer enabled/active status from code existence, Meaning, HTTP 200, a finder name or an active-date bind, and do not substitute standardLookupsLOV. Retain non-sensitive parent/code identity, all three returned values, current validation date/timezone, evaluated result, target and complete-pagination evidence. Application-source branch uses the supported ApplicationId filter on accountingSetupSources, reads all pages until hasMore=false, verifies returned ApplicationId equals the resolved application, and requires at least one persisted DimensionFlag true or Y under the Boolean mapping contract. A source already enabled may be the target itself. Null, false or N, another application, and proposed same-request flag changes are not qualifying evidence. Evaluate either branch first and skip the other once one is proven; if a branch is negative, failed, ambiguous or incomplete, evaluate the alternative before deciding. | Eligibility plus the qualifying branch, target/application and supporting lookup identity or existing source ID/code/name and enabled flag; retain branch diagnostics and pagination evidence | Block only when neither branch provides independently complete positive evidence. A missing/disabled/inactive lookup, inaccessible endpoint or incomplete branch is not an unconditional blocker when the alternative passes. If neither passes, distinguish confirmed ineligibility from incomplete validation and report both branch findings. This prerequisite never waives datatype, accounting-attribute, mapping or approval gates. |
| find_dimension_blocking_assignments | DimensionFlag enablement is explicitly requested, after exact source identity is resolved | Canonical source ApplicationId/SourceCode and supported source kind; blocked AccountingAttributeCode values LEDGER_AMOUNT and ENTERED_CURRENCY_AMOUNT | /fscmRestApi/resources/11.13.18.05/accountingAttributeAssignments after its current describe confirms query fields and finders | ApplicationId, EventClassCode, AccountingAttributeCode, SourceApplicationId, SourceTypeCode, SourceCode; JournalEntryLevelCode and other identity fields when exposed | Exhaust source-usage scope with supported SourceApplicationId/SourceCode predicates, or page a supported enclosing collection and compare these fields in memory. Match source application to returned SourceApplicationId, not merely assignment owning ApplicationId; verify source kind and do not confuse formula/derived records sharing a code. Review all owning applications and event classes that reference this source, not just the requested class or default rows. Block on any exact-source assignment to either prohibited attribute. Inspect any proposed same-request assignments too. A confirmed new source still needs complete successful usage evidence for its proposed identity. | Complete matching source-assignment tuples, blocking attribute matches or confirmed absence, scope/pagination and source-kind evidence | Any prohibited assignment blocks true enablement. Incomplete/failed reads, ambiguous source kind or missing identity fields block validation; no returned row from a partial or incorrectly scoped read is not proof of absence. Other accounting attributes alone do not block. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Source-create intent activates automatic defaults | At ASRC.LOOKUP, first resolve the application and check each exact default source identity from ora_defaulting_rules.md within that application, even when omitted from the user's list. Then retrieve the complete application event-class set. For an existing source, read all its EventSources before ASRC.DEFAULT computes missing assignments; for a confirmed absent source, prepare all application classes as new children. Retain evidence separately per application; never infer absence from a filtered page, failed response, or another application's source. |
| A source identity lookup runs | Scope by resolved ApplicationId and match either exact SourceCode or exact SourceName across complete pagination. If both are supplied, require both to identify the same source. A single match on only one supplied field is a conflict, not a successful match. Do not infer an equivalent source from a similar display name. |
| Source datatype is omitted | Resolve application availability and source existence first. Retrieve DatatypeCode with the matched source configuration; one exact match supplies it without a datatype question. Confirm absence only from a successful complete lookup. Multiple matches, authentication errors, or incomplete responses block resolution rather than triggering a new-source datatype question. |
| Source identity derivation runs | Use only the complete application-scoped source collection as naming-convention and uniqueness evidence. Derivation is not permission to reuse an existing SourceName or SourceCode, and a reserved SourceCode is never a candidate. |
| Event-class lookup runs | Resolve technical identity from current response fields; scope by ApplicationId and compare display names in memory when name filtering is unsupported. Retain filters, pagination evidence, match count, and exact code. Do not copy an event-class code or entity from another application or an example. |
| A source-to-event-class assignment is requested | Use find_existing_accounting_source with expand=EventSources; read the complete assignment collection, following its returned child self link and pagination when needed. Match the resolved source and exact event-class identity within the application; retain EventClassCode, LevelCode, and assignment identity. Do not filter by requested level. Missing LevelCode, ambiguous matches, or incomplete lookup blocks preparation; only a successful complete lookup establishes absence. |
| A technical code is unresolved | Leave it unresolved and block request generation; UI labels are not accepted as internal codes without endpoint or exported-metadata evidence |
| A segment/flex source needs label validation | Execute resolve_coa_segment_labels at ASRC.SEGMENT_REFERENCES through keyFlexfields/101,GL%23/child/segmentLabels. At ASRC.LOOKUP, retrieve resolve_xla_segment_qualifiers through genericLookups and its returned lookupCodes child, then resolve_segment_label before defaulting/design. Both API retrievals must be complete in the same configured environment and authenticated context as source creation. Preserve Name/Meaning unchanged without an additional language gate. General Ledger application 101 is reference scope, not the source-owning FAH application. Qualifier retrieval does not configure source LookupType or ViewApplicationName. No FSM export prerequisite. |
| A lookup contract is TBD | Do not call a substitute endpoint or perform a live create to discover the value |
| Dimension enablement is requested | After application/source identity and datatype resolution, enforce the C/N datatype check, evaluate resolve_dimension_feature, and require complete nonblocking find_dimension_blocking_assignments evidence before ASRC.DESIGN. Application-prerequisite evidence uses OR semantics; a proven positive branch is not defeated by failure of the alternative. The amount-attribute check is an independent mandatory gate. With no enablement intent, including explicit false/N, skip these enable-only lookups. Keep current Sources-level flag placement. Never modify the feature, other sources, source datatype or accounting assignments to manufacture eligibility. |

The value-set read route and code finder are documented in [Oracle Common Features 26D, Get all value sets](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html). Revalidate against the selected environment; the owning core service retains transport/authentication behavior.

## Eligible Lookup Applications

User-supplied eligibility list. For lookup-source validation through genericLookups, match returned ViewApplicationId to exactly one APPLICATION_ID row. Retain that row APPLICATION_SHORT_NAME as the lookup application code and use its APPLICATION_NAME for source ViewApplicationName. These IDs do not replace subledgerApplicationsLOV resolution for the source-owning application. This table defines eligibility, not live lookup availability.

| APPLICATION_ID | APPLICATION_SHORT_NAME | APPLICATION_NAME |
|---|---|---|
| 0 | FND | Oracle Middleware Extensions for Applications |
| 1 | SYSADMIN | System Administration |
| 2 | SETID | Reference Data Sharing |
| 3 | AU | Applications Utilities |
| 101 | GL | General Ledger |
| 140 | FA | Assets |
| 177 | POS | Supplier Portal |
| 185 | XTR | Treasury |
| 200 | AP | Payables |
| 201 | PO | Purchasing |
| 204 | XLE | Legal Entity Configurator |
| 222 | AR | Receivables |
| 235 | ZX | Tax |
| 240 | PNL | Real Estate Leases |
| 250 | QA | Quality Inspection Management |
| 260 | CE | Cash Management |
| 283 | CN | Incentive Compensation |
| 385 | WMS | Warehouse Management |
| 396 | PON | Sourcing |
| 401 | INV | Inventory Management |
| 405 | MWA | Mobile Supply Chain Applications |
| 410 | WSM | Shop Floor Management |
| 426 | EAM | Enterprise Asset Management |
| 435 | FUN | Financials Common Module |
| 438 | GRA | GRC Application Access Controls Governor |
| 440 | PJP | Project Portfolio Analysis |
| 510 | OKC | Enterprise Contracts |
| 512 | CSD | Depot Repair |
| 542 | CSI | Installed Base |
| 552 | GMD | Process Manufacturing Product Development |
| 553 | GME | Process Manufacturing Process Execution |
| 560 | GMO | MES for Process Manufacturing |
| 602 | XLA | Subledger Accounting |
| 662 | RLM | Release Management |
| 665 | WSH | Shipping |
| 667 | QP | Pricing |
| 673 | IBY | Payments |
| 695 | IEX | Advanced Collections |
| 701 | CLN | Supply Chain Trading Connector for RosettaNet |
| 707 | CST | Cost Management |
| 708 | CZ | Configurator |
| 709 | EDR | E-Signatures and E-Records |
| 712 | PJM | Project Manufacturing |
| 714 | FLM | Flow Manufacturing |
| 718 | RRS | Site Management |
| 719 | RRC | Retail Core |
| 723 | MSO | Constraint Based Optimization |
| 724 | MSC | Planning Common |
| 778 | JMF | Supply Chain Localizations |
| 800 | PER | Global Human Resources |
| 801 | PAY | Global Payroll |
| 802 | FF | Fast Formula |
| 805 | BEN | Benefits |
| 808 | HXT | Time and Labor |
| 810 | OTA | Learning Management |
| 821 | IRC | Recruiting |
| 873 | CSE | Asset Tracking |
| 874 | JTM | Mobile Application Foundation |
| 7000 | JA | Financials for Asia/Pacific |
| 7002 | JE | Financials for EMEA |
| 7003 | JG | Financials for Regional Localizations |
| 7004 | JL | Financials for the Americas |
| 8301 | GHR | US Federal Human Resources |
| 8400 | IGI | Public Sector Financials (International) |
| 8402 | GMS | Grants Management |
| 8403 | PSP | Labor Distribution |
| 8404 | IGW | Grants Proposal |
| 8901 | FV | U.S. Federal Financials |
| 10000 | ASK | Applications Functional Core |
| 10001 | ASM | Functional Setup Manager |
| 10002 | ATK | Application Toolkit |
| 10003 | CMP | Compensation |
| 10004 | CSH | Helpdesk |
| 10005 | CSO | Knowledge Management |
| 10006 | CSY | Service Request Management |
| 10007 | CTO | Configure To Order |
| 10008 | DOO | Distributed Order Orchestration |
| 10009 | EGI | Product Hub |
| 10010 | EGO | Product and Catalog Management |
| 10011 | EGP | Product Model |
| 10012 | EMC | E-Commerce |
| 10013 | EMK | Self Service Common CRM Components |
| 10014 | EMV | E-Service |
| 10015 | EWM | E-Mail and Web Marketing |
| 10016 | EXM | Expenses |
| 10017 | GBL | Supply Chain Globalization |
| 10018 | GMQ | Process Manufacturing Quality Management |
| 10020 | HRA | Performance Management |
| 10021 | HRC | HCM Common Architecture |
| 10022 | HRT | Profile Management |
| 10023 | HRW | HCM Configuration Workbench |
| 10024 | HZ | Trading Community Model |
| 10025 | JAI | Financials for India |
| 10026 | M4R | Messages for RosettaNet |
| 10027 | M4U | Messages for UCCNet Registry |
| 10028 | MCT | Multichannel Technologies |
| 10029 | MKL | Lead Management |
| 10030 | MKS | Segmentation |
| 10031 | MKT | Marketing |
| 10032 | MOO | Opportunity Management |
| 10033 | MOT | Territory Management |
| 10034 | MOW | Work Management |
| 10035 | PJB | Project Billing |
| 10036 | PJC | Project Costing |
| 10037 | PJF | Project Foundation |
| 10038 | PJL | Project Collaboration |
| 10039 | PJO | Project Control |
| 10040 | PJR | Project Resource Management |
| 10041 | PJS | Project Performance Reporting |
| 10042 | PJT | Project Management |
| 10044 | POZ | Supplier Model |
| 10045 | PYT | Payroll Test Harness |
| 10046 | QOC | Quote and Order Capture |
| 10047 | QPR | Price Planning |
| 10048 | QSC | Sales Catalog |
| 10049 | RCV | Receiving |
| 10050 | MCR | Campaign Run Optimization |
| 10051 | WLM | Workforce Lifecycle Manager |
| 10052 | XCC | Budgetary Control |
| 10053 | ZBS | Sales |
| 10054 | ZCA | Common CRM |
| 10055 | ZCC | Contact Center Application |
| 10056 | ZCH | Trading Community Hub |
| 10057 | ZCP | Trading Community Policies |
| 10058 | ZCQ | Trading Community Data Quality |
| 10059 | ZFS | Field Service Management |
| 10061 | ZMC | Marketing Common Components |
| 10062 | ZMM | Applications Common Components |
| 10063 | ZOC | Order Capture Common Components |
| 10064 | ZOE | CRM for Microsoft Outlook |
| 10065 | ZON | Contact Center Common Components |
| 10066 | ZSF | Sales Forecasting |
| 10067 | ZVC | CRM Infrastructure Components |
| 10068 | YPD | Demand Management |
| 10069 | HTS | Workforce Scheduling |
| 10070 | MOP | Promotions and Deal Management |
| 10071 | POR | Self Service Procurement |
| 10076 | HRX | HCM Country and Vertical Extensions |
| 10077 | MSP | Global Order Promising |
| 10078 | DDA | Advanced Forecasting and Demand Modeling |
| 10080 | DDE | Deductions and Settlement Management |
| 10081 | DDT | Predictive Trade Planning |
| 10082 | MSS | Production Scheduling |
| 10083 | YPA | Sales and Operations Planning |
| 10084 | MSN | Strategic Network Optimization |
| 10085 | DDO | Trade Promotion Optimization |
| 10086 | HRS | Social Connection |
| 10088 | XLH | Accounting Hub |
| 10089 | ZMF | Disconnected Mobile Client |
| 10090 | ZMS | Mobile Sales |
| 10091 | ZSP | Sales Prediction Engine |
| 10092 | ZST | State Management |
| 10093 | MTM | Transportation Management |
| 10094 | ZCM | Customer Center |
| 10095 | ZCX | CRM Application Composer |
| 10096 | CMR | Receipt Accounting |
| 10097 | HRG | Goal Management |
| 10098 | HRR | Talent Review |
| 10099 | CMS | Total Compensation Statement |
| 10100 | HLR | Workforce Relations |
| 10101 | HMO | Workforce Modeling |
| 10102 | HWA | Workforce Administration |
| 10103 | HWP | Workforce Predictions |
| 10104 | HBM | Budget Management |
| 10105 | ACR | Application Common Resources |
| 10106 | FBI | Transactional Business Intelligence |
| 10107 | HRL | Workforce Directory Management |
| 10108 | RCS | Supply Chain Management Common Components |
| 10109 | ACT | Advanced Constraint Technology |
| 10110 | ANC | Absence Management |
| 10111 | ZPM | Partner Management |
| 10112 | ATM | Topology Manager |
| 10113 | VFC | Consumer Goods |
| 10114 | DOS | Supply Chain Orchestration |
| 10115 | FOS | Supply Chain Financial Orchestration Foundation |
| 10116 | FOD | SaaS Enablement |
| 10117 | ACX | Roll Up Engine |
| 10118 | ACG | Agile Product Compliance |
| 10119 | ACE | Product Lifecycle Portfolio Management |
| 10120 | ACN | Product Requirements and Ideation Management |
| 10121 | ACD | Product Concept Design |
| 10122 | ACS | Direct Material Sourcing |
| 10123 | ACB | Sandbox |
| 10124 | ACA | Product Development |
| 10125 | PJG | Project Integration Gateway |
| 10126 | AFH | Help Portal Content |
| 10127 | ZSO | Activity Stream for CRM |
| 10128 | ZMG | Migration for Siebel CRM |
| 10129 | POQ | Supplier Qualification |
| 10130 | GTG | Risks and Controls |
| 10131 | CCC | GRC Configuration Controls Governor |
| 10132 | GRP | GRC Audit Controls Composer |
| 10134 | ACH | Common Search |
| 10135 | ACL | Common Analytics |
| 10136 | ACJ | Common Java Authorization |
| 10144 | MGH | Migration for PeopleSoft HCM |
| 10145 | MGF | Migration for PeopleSoft FSCM |
| 10446 | HWM | Workforce Management |
| 10447 | MCO | Migration for E-Business Common Components |
| 10448 | MFI | Migration for E-Business Financials |
| 10449 | HRQ | Questionnaire |
| 10450 | CML | Landed Cost Management |
| 10451 | OSM | Social Media Manager |
| 10452 | MPJ | Migration for E-Business Projects |
| 10453 | MSM | Migration for E-Business SCM |
| 10454 | MTC | Migration for E-Business TCA |
| 10455 | VRM | Revenue Management |
| 10456 | HRM | Succession Management |
| 10457 | MHC | Migration for E-Business HCM |
| 10458 | MIC | Migration for E-Business IC |
| 10459 | MPR | Migration for E-Business Procurement |
| 10460 | ACM | CRM Analytics |
| 10462 | PJE | Project Management Control |
| 10463 | ISM | Social Media and Intelligence |
| 10464 | YPC | Planning Collaboration |
| 10465 | YPM | Planning Performance Management |
| 10466 | YPS | Supply Planning |
| 10467 | VVC | Value Chain Visualizer |
| 10468 | YPB | Planning Central |
| 10469 | FTA | Tap for Oracle Applications |
| 10470 | HNS | Workforce Health and Safety Incidents |
| 10471 | MKW | Web Marketing |
| 10472 | GRC | Enterprise Governance, Risk, and Compliance Manager |
| 10473 | PNP | Real Estate Portfolio Management |
| 10474 | PNR | Real Estate Accounting |
| 10475 | ARB | Bill Management |
| 10476 | ZMH | Upgrade Assistant for Oracle CRM On Demand |
| 10477 | CMF | Fiscal Document Capture |
| 10478 | CMK | Collaboration Messaging Framework |
| 10479 | GTI | Applications Integration for Oracle Global Trade Management |
| 10480 | MTI | Applications Integration for Oracle Transportation Management |
| 10481 | HWR | Workforce Reputation Management |
| 10482 | CMM | Human Capital Management Communications Center |
| 10483 | HRD | Career Development |
| 10484 | EVI | Enterprise Visualization |
| 10485 | EVN | Visual Information Navigator |
| 10486 | ASE | Applications Security |
| 10487 | EGS | Product Hub Portal |
| 10488 | VFA | Voice for Oracle Cloud Applications |
| 10491 | MSA | Mobilytics |
| 10492 | WIP | Discrete Manufacturing |
| 10493 | WIE | Common Work Execution |
| 10494 | WIS | Common Work Setup |
| 10500 | FOM | Order Management |
| 10501 | EHW | Employee Wellness |
| 10502 | HRH | HCM Connect |
| 10503 | WLF | Work Life |
| 10504 | EVB | Visual Information Builder |
| 10505 | HEA | Advisement |
| 10506 | HEF | Financial Aid |
| 10507 | HEY | Campus Community |
| 10508 | HER | Student Records |
| 10509 | HES | Student Financials |
| 10511 | HRY | Global Payroll Interface |
| 10512 | AFS | Sales for Retail Banking |
| 10513 | ATC | Sales for Communications |
| 10514 | ACO | Sales for Consumer Goods Retail Execution |
| 10515 | AHT | Sales for High Tech Manufacturing |
| 10516 | SVC | Service |
| 10525 | VCS | Supply Chain Collaboration |
| 10526 | ZQW | Sales for Wealth Management |
| 10527 | ZQU | Sales for Utilities |
| 10528 | ZQP | Sales for Pharmaceuticals |
| 10529 | ZQA | Sales for Automotive |
| 10530 | ENQ | Quality Issue and Action Management |
| 10531 | MNT | Maintenance Management |
| 10532 | LOY | Loyalty |
| 10533 | HHR | Corporate Social Responsibility |
| 10534 | CXI | Customer Experience Integration Solution |
| 10535 | GTR | Risk Manager |
| 10536 | GTO | Business Intelligence for Risk Management |
| 10537 | ZPS_IBM | Sales Cloud for IBM Notes |
| 10538 | ZPS_365 | Sales Cloud for Office 365 |
| 10539 | ZPS_GM | Sales Cloud for Gmail |
| 10540 | CSS | Digital Customer Service |
| 10541 | AHE | Sales Cloud for Higher Education |
| 10542 | HQZ | Human Resources Advisor |
| 10543 | ZEM | CX Cloud Mobile |
| 10544 | HCM_CC | HCM Central Components |
| 10545 | HEX | HCM Extracts |
| 10546 | HCM_AND | Tap for Android |
| 10547 | HCM_IOS | Tap for iOS |
| 10548 | YPR | Replenishment Planning |
| 10549 | HEQ | Student Admissions |
| 10550 | CHK | Checklist |
| 10551 | POR_MB | Self Service Procurement Mobile |
| 10552 | PSC_PZ | Planning and Zoning |
| 10553 | PSC_PER | Permits |
| 10554 | PSC_CE | Code Enforcement |
| 10555 | PSC_BL | Business Licenses |
| 10556 | PSC_POL | Professional Licenses |
| 10557 | RCL | Service Logistics |
| 10558 | ZUP | Policy Automation Data Connector |
| 10559 | PSC_TS | Public Sector Tech Stack |
| 10560 | PSC_CC | Public Sector Common Components |
| 10561 | PSC_LCM | Public Sector Lifecycle Management |
| 10562 | PSC_OPS | Public Sector DevOps Internal |
| 10563 | OSS | Subscription Management |
| 10564 | MOB | HCM Cloud Mobile |
| 10565 | MSX | Backlog Management |
| 10566 | CJM | Channel Revenue Management |
| 10567 | ISP | Inspector |
| 10568 | JV | Joint Venture Management |
| 10569 | PSC | Public Sector Subledger |
| 10570 | CDA | Sales Assistant |
| 10571 | PSX | Oracle PSCR Subledger |
| 10572 | FLA | Lease Accounting |
| 10573 | CXM | CX Sales Mobile |
| 10574 | MCM | Oracle Municipal Code Officer |
| 10575 | ECC | Enterprise Catalog for Communications |
| 10576 | SCH | Supply Chain for Healthcare |
| 10577 | DXS | DX4C - Sales Experience |
| 10578 | DXL | DX4C - Launch Experience |
| 10579 | DXC | DX4C - Care Experience |
| 10580 | POI | Spend Classification |
| 10581 | UER | Customer Experience for Utilities |
| 10582 | CXO | Sales for Outlook |
| 10583 | HRE | Touchpoints |
| 10585 | CXZ | Sales for Zoom |
| 10586 | HCO | HCM Communicate |
| 10587 | FRB | Recruiting Booster |
| 10588 | OIA | Intelligent Advisor |
| 10589 | FMK | Cloud Marketing |
| 10590 | CXF | CX Fragments |
| 10591 | DXB | DX4C - Buying Experience |
| 10592 | DXF | DX4C - Commerce Experience |
| 10593 | XIO | CX Industry DevOps |
| 10594 | XIF | Industry Solutions Fabric |
| 10595 | CEL | HCM Celebrate |
| 10596 | ESG | Cloud ESG |
| 10597 | SAM | Solution Adoption Map |
| 10598 | FAI | AI |
| 10599 | SUS | Cloud Sustainability |
| 10600 | CDP | Cloud Customer Data Platform |
| 10601 | SMO | Supply Chain Smart Operations |
| 10602 | GRW | Grow Cloud Service |
| 10603 | CPQ | CPQ |
| 10604 | DGV | Digital Government |
| 10605 | FFS | Field Service |
| 10606 | AIM | Advanced Inventory Management |
| 10607 | DMO | Demonstration Environment Cloud Service |
| 10608 | MSR | Inventory Optimization Planning |
| 10609 | OTM | Transportation and Global Trade Management |
| 10610 | OWM | Warehouse Management |
| 10611 | SBS | Batch Processing |
| 10612 | SAS | Authorization |
| 10613 | SMS | Messaging |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASRC.LOOKUP | step | 3 | reference_lookup | ready->ASRC.DEFAULT;unresolved->ASRC.BLOCKED | ASRC.SEGMENT_REFERENCES | stop | Always |
