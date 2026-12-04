# Receivables mapping reference lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_reversal_choices | When displaying choices or resolving a row | Target, language, Receivables view application 222 and each required lookup type | GET /fscmRestApi/resources/11.13.18.05/genericLookups with finder=LookupTypeFinder;LookupType=<type>,ViewApplicationId=222 then GET the returned lookupCodes child collection | Parent LookupType, ViewApplicationId and child link; child LookupType, ViewApplicationId, SetId, LookupCode, Meaning, EnabledFlag | Apply the choice contract below separately for CKAJST_REASON and REVERSAL_CATEGORY_TYPE | Confirmed reason and category code/meaning pairs | Ask for a valid choice on zero or ambiguity. For an unavailable reference service use equivalent target lookup evidence as described below |
| find_reversal_mappings | Before preparing any new mappings and when reconciling successful creation | Qualified target and resolved reason codes | GET /api/boss/data/objects/ora/erpCore/receivablesPayments/v1/receivablesReceiptReversalReasonToCategoryMappingsView | mappingId, reversalReasonCode.lookupCode, reversalReasonCode.lookupType, reversalCategoryCode.lookupCode, reversalCategoryCode.lookupType, enabledFlag, paymentStandard | Scan every page of the mapping collection once per batch using the collection contract below. Compare exact canonical reason code locally regardless of category, standard or enabled state | Per-reason cardinality and compared mapping values with a sanitized evidence reference | Any existing identity blocks CREATE. Only a complete and current zero is empty. A failed or unqualified read selects the FSM fallback |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_exported_reversal_mappings | Mapping REST stage failed or reconciliation requires current FSM evidence | Completed target task export in data mode under the selected project | Verify the FSM data coverage below and count rows by exact ReversalReasonCode including N flags. Read the same four columns for reconciliation | Source qualification, exact cardinality and observed values | Qualified zero means absent, one means existing, multiple means conflict. Unknown coverage blocks CREATE |
| verify_reversal_template | Candidate preparation and immutable preview | Fresh target task template/spec, candidate ZIP and normalized rows | Apply the package contract below and compare the parsed CSV to the request by canonical reason | Package identity, row count, ordered header, content fingerprint and field-level comparison | Missing metadata, drift, extra rows or changed bytes blocks preview |

## Choice contract

Use the standard Fusion client for the two parent GETs. Require one parent of the requested type with ViewApplicationId 222. Follow its advertised same-target lookupCodes child relation, including the returned opaque parent key. Read all child pages, preserving the session language. Keep only the exact requested lookup type, application 222 and SetId 0. Match EnabledFlag Y and either the exact code or an unambiguous displayed Meaning. If the input matches different rows as a code and a meaning, ask the user to choose. Resolve explicit code and label pairs to the same row. Never serialize the choice position. The AR_LOOKUPS view selects set 0 and the session language. The UI value views filter on enabled status and sort by meaning. Do not add a date filter to the UI rule.

If the lookup service is unavailable or cannot establish the AR lookup context, use current, same-target code/meaning/enabled evidence from Manage Receivables Lookups through the shared reference validator. A new populated export of that separate task requires an explicit request for its lookup data. Expose the unresolved lookup type if neither source establishes a choice. Creating a missing reason is separate setup. A lookup list identifies available choices only.

## BOSS collection contract

Use the BOSS route of core.fusion-api.rest-api-client with boss_scope and the exact registered view above. Its public accessors return nested lookup objects. Use the raw system parameters once through the client, for example:

```sh
python3 core/fusion-api/rest-api-client/scripts/boss-rest_client.py \
  /api/boss/data/objects/ora/erpCore/receivablesPayments/v1/receivablesReceiptReversalReasonToCategoryMappingsView \
  --query '$fields=mappingId,reversalReasonCode.lookupCode,reversalReasonCode.lookupType,reversalCategoryCode.lookupCode,reversalCategoryCode.lookupType,enabledFlag,paymentStandard' \
  --query '$limit=200' --query '$offset=0'
```

Use the client's output option with a fresh project artifact path. No name or code is interpolated into a query. Require a successful collection response with an items array, unique nonblank mapping IDs, typed accessors with the expected lookup types, boolean enabledFlag and nullable paymentStandard. For a qualified positive identity, stop CREATE even if other batch keys still require checking. For absence, exhaust pagination. With hasMore true advance by the actual items received. If hasMore is absent, advance until a terminal empty page. Cap the scan at 20 pages. Hitting the cap before completion selects FSM. Reject repeated pages, inconsistent totals, nonadvancing offsets, malformed responses and missing identity fields. Validate visibility of disabled as well as enabled rows and the freshness of this RODS-backed source for the target, principal and build before accepting absence. Use a documented current replication watermark or a target-qualified freshness guarantee covering the last known setup changes. When a recent mapping is known, verify its visibility before trusting a zero. If the deployment provides no sufficient freshness evidence, use FSM. A known lag or insufficient coverage is a primary failure. Do not equate HTTP success alone with complete visibility.

The Receivables Payments v1 API registers the mapping view over the RODS extract. The 26D public ADF catalog documents receipt operations but supplies no equivalent mapping collection. Use public ADF for a mapping read only if a later task contract verifies and declares an equivalent collection. A failed selected REST call always goes to the FSM data fallback. Neither a transactional receipt endpoint nor a lookup endpoint can answer this duplicate question.

## FSM data coverage and candidate package

Before starting a populated export, verify that the user's recorded request covers all current mappings in the selected task, project and environment for the purpose of this read. For duplicate checking, evaluate this condition only after a failed BOSS read. If the request is missing, declined or outside scope, leave the result unknown and stop before export. For post-import reconciliation, use the mapping GET or an explicit request covering a fresh reconciliation export.

Pass the matching request, project, task code and catalog context to shared.setup-export.task-level-export with `--data`. One unfiltered snapshot covers the batch. Bind it to its successful process, environment, task code, project, time and access scope. Require coverage of enabled and disabled mappings and all requested reasons. Missing members, template-only output, partial processes, stale evidence or unverified filtering yield unknown. A header-only file establishes absence only when the process and scope establish a complete empty dataset. If the export omits a known matching row or excludes a class of setup records, report unknown. Store the snapshot separately from the candidate.

| Package element | Required contract |
|---|---|
| Metadata | Exactly one ASM_SETUP_CSV_METADATA.xml from the target template, ObjectType TASK, ObjectShortName ORA_AR_MANAGE_RECEIVABLES_REVERSAL_REASON_TO_CATEGORY_MAPPING |
| Object | ORA_AR_REVERSAL_REASONS, sequence 1, /ReceiptReversalMappingVO/ReceiptReversalMappingVORow, four string attributes |
| Data member and header | ORA_AR_REVERSAL_REASONS.csv with ReversalReasonCode,ReversalCategory,PaymentStandard,EnableFlag in that order |
| Row encoding | One new row per resolved reason, case-preserved codes, optional standard as an empty cell or exact supplied text, final flag Y or N |
| Construction | Preserve target ASM metadata and compatible member paths, encoding and CSV dialect. Write with a CSV writer. Parse the result back and compare every field including commas and quotes. Reject duplicate members, unsafe paths, unexpected object data or inconsistent headers |
| Excluded fields | MappingId, version and audit fields belong to Fusion. No set, BU, translated labels, checkbox booleans or action column is added to the four-field CSV |

## Source evidence

Oracle documents the task, lookup setup and the unique index on reason. The lookup view identifies the Receivables application stripe. [26D mapping task](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/iso-rejection-code-mapping-to-reversal-categories.html) · [Mapping table and indexes](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arrcptrvrslmpngs-12366.html) · [AR lookup view](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/arlookups-4099.html) · [Generic lookup finder](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html) · [Financials REST catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html)

The UI presents lookup meanings. The FSM package stores their lookup codes and omits the generated mapping ID.

Qualify the registered BOSS view and its projection on the selected target before using it to establish absence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.LOV | decision | 25 | reference_lookup | resolved->RMAP.CHOICES;missing->RMAP.ERROR;failure->RMAP.ERROR | RMAP.INPUT | stop | Run resolve_reversal_choices for both lookup types. Use documented same-target reference evidence when the reference service is unavailable |
| RMAP.BOSS | decision | 40 | reference_lookup | empty->RMAP.DESIGN;existing->RMAP.ERROR;failure->RMAP.EXPORT_SCOPE;blocked->RMAP.ERROR | RMAP.CHOICES | continue | Run find_reversal_mappings on every candidate key. A wrong target or unsafe path blocks before reads |
| RMAP.EXPORT_SCOPE | decision | 45 | evaluate_result | authorized->RMAP.FSM;blocked->RMAP.ERROR | none | stop | After a recorded BOSS failure, verify an explicit user request for the full mapping data export for duplicate checking in the selected project and environment. Missing, declined or mismatched scope blocks the export |
| RMAP.FSM | decision | 50 | evaluate_result | empty->RMAP.DESIGN;existing->RMAP.ERROR;unknown->RMAP.ERROR | RMAP.EXPORT_SCOPE | stop | Pass the verified request to the shared exporter and evaluate find_exported_reversal_mappings for the remaining keys |
