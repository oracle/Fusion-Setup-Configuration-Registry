# Expenditure Type Reference Lookups

The target is authoritative. Inputs identify requested scope; they do not establish current configuration. The invoking Run Book and owning export/reference services obtain read-only evidence. This task does not invent a category endpoint, run SQL, create prerequisites or turn a failed request into an empty result.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| inspect_expenditure_type_native_evidence | Before any package preview and on independent native readback | Exact target/task, proposed name, current template/state receipts and downloaded native packages | Completed native exports supplied by shared.setup-export.task-level-export for PJF_MANAGE_EXPENDITURE_TYPES; inspect the referenced original packages through the owning validators | Exact task/target, terminal status, file/hash, scope/completeness, all five native CSVs, ASM metadata, physical headers, rows and parent/child keys | Verify receipt/package identity and hashes, safe ZIP members, exact native header order/widths and completed authoritative state coverage. Require the proposed exact parent name absent before create. Preserve the pre-import baseline and all unrelated rows; template-only evidence cannot pass | NativeSchema, BaselineReceipt, BaselineDigest, AuthoritativeNameAbsent and preservation expectations; after execution independently matching parent/class/set values | Existing name blocks create, never upserts. Missing, partial, stale, wrong-target/task or altered evidence blocks preview. Obtain fresh evidence through the owning workflow; no invented filenames or submission |
| find_expenditure_type_header | During identity preflight and visible independent readback | Exact proposed ExpenditureTypeName and selected target | GET /fscmRestApi/resources/11.13.18.05/expenditureTypesLOV with onlyData=true, escaped exact-name q and complete pagination through core.fusion-api.rest-api-client | ExpenditureTypeId, ExpenditureTypeName, ExpenditureCategoryId, ExpenditureCategory, RevenueCategoryCode, UnitOfMeasureCode, UnitOfMeasure, ExpenditureTypeStartDate, ExpenditureTypeEndDate and pagination | Compare exact name after the server filter; group repeated rows by distinct ExpenditureTypeId. A positive identity conflicts with create. Zero visible rows is provisional until inspect_expenditure_type_native_evidence proves authoritative absence | VisibleIdentity, CurrentTypeId and returned current header fields | A positive match holds create; conflicting distinct IDs or incomplete/failed reads block. Do not use class-specific expenditureTypes row count as header cardinality or global absence |
| resolve_expenditure_type_references | After identity and native evidence, before defaulting and design | Requested category, revenue code, Projects UOM, class, set and explicit dates; target; optional already verified target reference receipts | GET expenditureTypesLOV with documented exact category/reference predicates and complete pagination; GET standardLookups/PJF_REVENUE_CATEGORY/child/lookupCodes; GET standardLookups/PJF_UNIT/child/lookupCodes; GET setIdSetsLOV?onlyData=true&limit=500; GET expenditureTypesLOV/{resolved reference type ID}/child/ExpenditureTypeClassesLOV. All paths are under /fscmRestApi/resources/11.13.18.05 through core.fusion-api.rest-api-client. A verified owning-task reference export may supply category/class evidence when the LOV cannot prove the requested reference | Category name/ID; revenue LookupCode/Meaning/EnabledFlag/date bounds; UOM code/meaning/enabled/date bounds; SetCode/SetName; class ExpTypeClassCode/ExpTypeClassName and reference-link dates; all page-completeness evidence | Resolve each requested identity exactly and require one distinct canonical code/ID for that requested reference; multiple reference types sharing the same category/class do not create false ambiguity. For this scope use Projects HOURS or DOLLARS, require enabled/effective revenue/UOM, and resolve a set from the complete unfiltered set collection without invented enabled/date/SetId fields. Resolve class code/meaning positively from current target evidence; reference-type linkage dates describe that reference, while the new linkage must satisfy its own parent dates | ResolvedCategory, ResolvedRevenueCode, ResolvedUomCode, ResolvedUomMeaning, ResolvedClassCode, ResolvedSetCode and current ReferenceReceipts | Missing/ambiguous identities, inactive selected revenue/UOM or failed/incomplete pages block the affected action. A missing LOV relationship is not proof the underlying category/class is absent; use its declared owning-task evidence rather than guessing or creating a prerequisite |

## Lookup Execution Rules

For a complete, already fetched PJF_REVENUE_CATEGORY or PJF_UNIT receipt,
`scripts/check_lookup_eligibility.py` can check exact code uniqueness, enabled
status and the requested effective interval before handoff. Its receipt must
include all pages, `offset=0`, a matching total item count and `hasMore=false`; it rejects
missing eligibility fields. The caller must establish the receipt's target,
source, freshness and aggregation provenance independently. This local check
does not perform the lookup or replace any other reference resolver.

For a batch, execute identity checks for every proposed parent and resolve every distinct requested class and set. One absent name or one resolved child does not establish the rest of the batch.

| Situation | What Happens |
|---|---|
| Read safety | Use only declared read-only clients/owning export routes for the selected task/target; no direct product REST mutation or arbitrary external endpoint |
| Filter safety | Escape business-name quotes before constructing q, then pass query parameters through the core client for URL encoding. Follow trusted next links/pages and retain the full response; never silently use the first page |
| Set lookup | Read the complete setIdSetsLOV collection without a guessed finder, q or fields projection; resolve canonical code/name from the complete response |
| Reference authority | Fresh target receipts establish returned identities and selected eligibility. User-supplied values, a historical fixture and the submitted CSV are not target evidence |
| Tax eligibility | Do not invent or require a pre-import business-unit/tax-code eligibility lookup. Preserve the supplied exact business unit and code, disclose that eligibility is unverified, and rely on the Fusion business layer to validate the pair during the approved import. Treat success, rejection and saved-state readback separately; never claim the pair is valid solely because FSCR prepared it |
| Freshness | Recheck exact target/task/name absence and references before immutable preview; any changed target/reference/current state invalidates approval |
| Readback completeness | A LOV omits some flags and assignments. Use fresh native task export evidence for all remaining values and child cardinalities before reporting a passed create |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ETYPE.NATIVE | step | 20 | reference_lookup | verified->ETYPE.IDENTITY;issues->ETYPE.ISSUES | ETYPE.INPUT | stop | Run inspect_expenditure_type_native_evidence for current schema and authoritative name absence |
| ETYPE.IDENTITY | step | 30 | reference_lookup | absent->ETYPE.REFERENCES;conflict->ETYPE.REFUSAL;issues->ETYPE.ISSUES | ETYPE.NATIVE | stop | Run find_expenditure_type_header; only native-confirmed absence plus no visible conflict continues |
| ETYPE.REFERENCES | step | 40 | reference_lookup | resolved->ETYPE.DEFAULTS;issues->ETYPE.ISSUES | ETYPE.IDENTITY | stop | Run resolve_expenditure_type_references for the requested category, revenue, Projects UOM, class and set |
