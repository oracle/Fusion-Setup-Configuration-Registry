# Manage Tax Regions — Reference Lookups

Fresh populated FSM data exports are the primary source for baseline and
persisted-value verification. Consume the exported artifacts locally; this
rule node does not submit an export or import. The enclosing workflow selects
shared.setup-export.task-level-export, its approval checks and --data mode.
A template-only package is not a baseline. The optional Tax Regions REST GETs
below are convenience cross-checks, not prerequisites for the export route.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| find_income_tax_regions | Capturing or refreshing the complete region baseline before comparison or package preparation | Fresh populated AP_MANAGE_TAX_REGIONS data export obtained through shared.setup-export.task-level-export with --data; AP_INCOME_TAX_REGION.csv and ASM_SETUP_CSV_METADATA.xml; selected environment, actual export process identity, capture time, archive digest and unfiltered task scope | Validate the completed export and metadata for the selected environment, task and AP_INCOME_TAX_REGION object. Require all 27 unique expected CSV headers by name, consistent row widths, every data row and nonblank unique RegionShortName values. Preserve blank values separately from numeric zero. Match requested States exactly and check Code uniqueness across the entire collection; never call an empty template or a scoped subset a complete baseline | RegionShortName -> State; RegionCode -> Code; RegionLongName -> Description; ReportingLimit -> Amount; ReportingLimitMethodCode -> Method; ActiveDate -> From Date; InactiveDate -> To Date; environment, capture time, process identity, digest and scope -> baseline evidence | A State absent from a verified complete data export is absent from that baseline, not authority to create. Missing columns, unverified scope, incomplete export or duplicate State blocks matching; never infer absence from a failed export |
| find_income_tax_region_by_state | Verifying persisted values after an authorized status/results step has established import completion, or reconciling a previous uncertain import | A new populated task data export from the same environment, captured after the import or uncertain operation; exact State and approved before/after comparison | Apply the same package and collection checks as find_income_tax_regions, then require exactly one exact-State match. Compare all seven fields, numeric Code and decimal Amount, null/blank versus zero, intended changes and preserved fields. Compare unrelated rows against the complete before-export. Do not reuse the pre-import export or the submitted package as post-import evidence | Fresh export values -> observed persisted values; exact-State count and unrelated-row comparison -> verification evidence | Missing or duplicate State, stale export, failed/incomplete export or any field mismatch blocks a success claim. Preserve the observed result and reconcile before any retry |

## Export Acquisition and Evidence

| Situation | What Happens |
|---|---|
| A current baseline or fresh verification export is required | Delegate export acquisition to shared.setup-export.task-level-export with exact task AP_MANAGE_TAX_REGIONS, the selected initialized project and --data. Retain its process result and ZIP in that project's exports directory. Follow the shared export workflow's scope, access, approval, polling, failure and persistence rules; this local evaluation node performs no POST |
| Validating the returned export | Require completed process evidence and matching metadata task, business object, environment and export mode. Preserve the shared client's actual ProcessId; embedded metadata placeholders are not process identity. Reject an explicit process failure even if a file downloads. Validate ZIP integrity, expected member identity, all headers and every row before marking the baseline complete |
| Export scope is filtered, unknown or omits required rows | Do not use it to prove global Code uniqueness or State absence. Obtain the unfiltered task data export or resolve the specific scope limitation; do not fill missing rows from assumptions |
| An empty data export is returned | Accept zero rows only when independent completed data-export and unfiltered-scope evidence establishes an empty collection. A header-only template or failed export is never an empty baseline |
| Export contains CreatedBy, LastUpdatedBy and other audit/control-total columns | Preserve the source archive for evidence. The seven mapped business fields drive the comparison; audit/control-total columns are not extra writable business inputs. Their values must not be copied into import rows. CreatedBy/LastUpdatedBy values, including SEED_DATA_FROM_APPLICATION, do not determine maintenance eligibility or add an origin-specific validation gate |
| Export contains a null optional value or numeric zero | Preserve the exported blank/null representation and zero separately, with the field mapping and explicit unchanged/set/clear intent. Do not infer an omitted user value means clearing it |
| A post-import comparison is requested | First obtain the import outcome through core.data-loader under its explicit status/results request contract. Then obtain a fresh data export through the selected shared export workflow; an accepted initiation alone is not completion or authorization for automatic import polling |
| A valid optional REST response conflicts with the export | Record a conflict and reconcile scope, timing and persisted fields before proposing another mutation; optional does not mean conflicting evidence can be silently ignored |

## Live Lookups

Use these only when the user or enclosing workflow explicitly selects a REST
cross-check. Neither is required to complete the primary local export lookups.
Route selected GETs through core/fusion-api/rest-api-client/scripts/fusion_rest_client.py
with the selected OAuth properties and REST-Framework-Version=9.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_income_tax_regions_rest | An optional collection REST cross-check is explicitly selected | Selected environment and requested States; approved core REST client | GET /fscmRestApi/resources/11.13.18.05/payablesIncomeTaxRegions?fields=state,regionName,regionCode,reportingLimit,reportingLimitMethod,startDate,endDate&limit=100&offset=0&onlyData=true | state, regionName, regionCode, reportingLimit, reportingLimitMethod, startDate, endDate; hasMore, count, limit, offset | Exhaust pages until hasMore=false; detect repeated or stalled pages; match exact State and preserve capture time | Seven business fields -> optional cross-check evidence, kept separate from the primary export | A failed or partial REST read is not an empty collection. Record optional REST unavailable; a complete verified export remains usable. An actual data conflict requires reconciliation |
| find_income_tax_region_by_state_rest | An optional exact-State REST cross-check is explicitly selected | Exact State; same selected core REST client and environment | GET /fscmRestApi/resources/11.13.18.05/payablesIncomeTaxRegions/{state} | state, regionName, regionCode, reportingLimit, reportingLimitMethod, startDate, endDate | Encode State as one path segment and require exact returned State; State is the key, not regionCode | Returned fields -> optional independent observed values | Record unavailable or mismatched result without claiming success; REST access failure alone does not invalidate a complete verified export. Reconcile any actual conflicting values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TR.LOOKUPS | step | 20 | evaluate_result | resolved->TR.DEPENDENCIES;missing->TR.ERROR;ambiguous->TR.ERROR;failed->TR.ERROR | TR.INPUT | stop | Evaluate the fresh populated export and exact-State evidence locally; optional REST is not required |

## Catalog and Template References

The setup-task catalog at knowledge/setup-task-catalog/effective/setupTasksAll.json
establishes task identity and support flags. AP_INCOME_TAX_REGION.csv and
ASM_SETUP_CSV_METADATA.xml identify the task export and business object
AP_INCOME_TAX_REGION. The full 27-column mapping belongs to ora_input_validation.md.
