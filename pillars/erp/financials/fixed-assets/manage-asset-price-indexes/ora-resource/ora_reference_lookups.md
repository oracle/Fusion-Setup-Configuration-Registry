# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_price_index_fsm_contract | Before package preparation | Exact task and selected target | shared.setup-export.task-level-export for ORA_FA_MANAGE_ASSET_PRICE_INDEXES, template and data modes | Completion, FileContent, archive members, ordered headers, XML task, target, release, types and node paths | Apply Import Contract below through the export owner's approval checks | Verified current package contract | Stop on incomplete export, unsafe archive, task/target mismatch or schema drift |
| resolve_price_index_identity | Create, comparison, update and post-import verification | Exact price index name | Same-task complete unfiltered data export through shared.setup-export.task-level-export | All header and owned period fields, UsedFlag, process, target, filters, completion, time and hash | Apply Existing Index Retrieval below | Confirmed absence in accessible scope, complete existing state or exact differences | Failed or partial retrieval cannot establish absence; duplicates and orphan rows block |
| resolve_price_index_calendar | Before new period preparation | Selected calendar business name; requested periods or fiscal year | Delegate read-only exact-name reuse to erp.financials.fixed-assets.manage-asset-calendars, resolve_existing_asset_calendar_by_name and its Complete Lookup Source Selection | Exact calendar identity, linked fiscal-year name, complete period names/numbers/start/end dates; fiscal-year date rows when a year is selected | Apply Calendar and Period Resolution below; use the owner's core.fusion-api.rest-api-client BOSS views or governed FA_MANAGE_CALENDAR export fallback | Exact CalendarType and selected period names/dates; verified requested coverage | No calendar or missing requested period blocks; never create or extend prerequisite setup implicitly |
| resolve_price_index_dff | Header create and applicable comparison | Price index header, supplied business labels and context | core.fusion-api.apps-common.descriptive-flexfields through the declared FA_MANAGE_FIXED_ASSETS_DESCRIPTIVE_FLEXFILEDS data-export route | ApplicationId, DescriptiveFlexfieldCode, enabled contexts/global/context segments, RequiredFlag, Prompt, ColumnName and ValueSetCode | Apply Additional Information below; header scope application 140 / FA_PRICE_INDEXES | Validated header mapping, required business inputs or NO_CONFIGURED_DFF | Missing metadata is unverified; absent configured definitions in a complete scope is NO_CONFIGURED_DFF; never infer detail ownership |

## Import Contract

Require completed same-target exact-task exports and valid FileContent ZIPs.
Retain the unmodified ASM_SETUP_CSV_METADATA.xml and exact CSV headers,
including their encoding, BOM state, column order and trailing empty fields.
The reviewed template has ORA_FA_PRICE_INDEX.csv with 29 columns and
ORA_FA_PRICE_INDEX_VALUE.csv with 33 columns. Counts are drift checks, not
replacement templates. Metadata defines 29 header attributes and 32 detail
attributes; the child CSV adds its qualified parent reference.

The header node is /PriceIndexVO/PriceIndexVORow. Its child is
/PriceIndexVO/PriceIndexVORow/PriceIndexValue/PriceIndexValueVORow. The task
ObjectShortName is ORA_FA_MANAGE_ASSET_PRICE_INDEXES. The observed batch is
PriceIndex, using the PriceIndexService specified in the exported metadata.
Keep manifest businessObject empty for FSM. Internal service BO constants
are not substitute task codes or CSV filenames.

| File | CSV Field | Business Value or Mapping |
|---|---|---|
| ORA_FA_PRICE_INDEX.csv | PriceIndexName | Exact price index name; header identity |
| ORA_FA_PRICE_INDEX.csv | Description | Supplied description |
| ORA_FA_PRICE_INDEX.csv | CalendarType | Exact verified calendar name, not an invented ID/code |
| ORA_FA_PRICE_INDEX_VALUE.csv | ORA_FA_PRICE_INDEX.PriceIndexName | Exact owning parent name |
| ORA_FA_PRICE_INDEX_VALUE.csv | PeriodName | Exact selected calendar period name; child alternate key with parent |
| ORA_FA_PRICE_INDEX_VALUE.csv | PeriodStartDate, PeriodEndDate | Actual selected calendar period dates |
| ORA_FA_PRICE_INDEX_VALUE.csv | PriceIndexValue | Supplied decimal index value without currency or percentage conversion |
| ORA_FA_PRICE_INDEX_VALUE.csv | OriginalPriceIndexValue | Derived from the supplied value for a new row or supported value change; preserve existing original on unchanged rows |
| ORA_FA_PRICE_INDEX_VALUE.csv | UsedFlag | Internal usage state; blank on new rows, unchanged on retained rows; never user-controlled |
| Both files | Attribute1 through Attribute15 | Separate string storage fields; only map supported scoped business segments |
| Both files | AttributeNumber1 through AttributeNumber5 | Separate decimal storage fields; no string/number coercion by column position |
| Both files | AttributeDate1 through AttributeDate5 | Separate date storage fields; use actual package date format |
| Both files | AttributeCategory | Scoped context code; never infer context from column presence |

Use the actual exported date format; the reviewed target export uses YYYY/MM/DD.
Do not add IDs, WHO fields, fiscal-year numbers, PeriodNum, reference data set,
currency, book or category columns. These are not fields of this task package.

## Existing Index Retrieval

Require a successful complete unfiltered same-task, same-target data export,
including both CSVs and metadata. Record target, task, process, read time,
filters, scope, status, hash and row counts. A template or an incomplete export
cannot prove absence. Index headers by exact PriceIndexName and children by
exact qualified parent name plus PeriodName. Reject duplicate keys, orphan
children and contradictory names/dates. Preserve case and punctuation.

Compare decimals numerically without binary floating-point rounding, dates as
real dates and business strings exactly; retain original CSV text for unchanged
fields. A complete exact match of the requested effect is no change. A create
collision with differences blocks overwrite. An update requires one exact
existing parent and all affected rows; missing means stop, not create.

For a value change, inspect the existing child's UsedFlag before approval and
again immediately before import. Y, case-insensitive, blocks the change: the
reviewed importer retains the current value for such a row. A present empty
field or N is eligible under this source behavior; a missing column, unknown
value or failed read is unverified. Never reset the flag to make a row editable.
The last pre-import check must also confirm the original reviewed values have
not changed. A changed state invalidates the proposal and package approval.

After terminal import success, the parent obtains a fresh complete export and
verifies every approved changed field, selected period, original value and
usage state, plus preservation of unrequested fields and rows. Accepted jobs
or a pre-import snapshot are not verification.

## Calendar and Period Resolution

Reuse the Calendar skill's existing exact-name read-only route and paging/
export fallback checks; do not hand-build a new reference endpoint. Resolve
the selected calendar without creating it. Match period names exactly within
that calendar and retain their actual dates. The calendar is an index header
choice, not a default taken from another index.

When a fiscal year is supplied, delegate complete fiscal-year retrieval through
the Calendar skill for that calendar's linked fiscal-year name. Select the
exact year row, then only calendar periods whose start and end both lie within
its inclusive dates, matching the reviewed FiscalCalendarPeriodVO join. Require
complete coverage for a request covering the entire year. Do not infer a fiscal
year from the label suffix, the current year, or Gregorian months. For explicit
period requests, require each named period; do not expand to unrequested years.

Use returned period dates internally. If input also supplies dates, require an
exact match; do not silently replace conflicting dates. Duplicate or missing
periods, ambiguous year coverage and incomplete sources remain blockers. A
constant value may be applied to all selected periods only when the request
explicitly supplies that scope. No automatic carry-forward of a previous
period's value is authorized by this task.

## Additional Information

The reviewed header entity declares FA_PRICE_INDEXES DFF ownership. Apply the
parent's Shared Fixed Assets DFF Rules, including NO_CONFIGURED_DFF. Obtain one
complete current-target definition export for an unchanged preparation batch,
then scope it to application 140 / FA_PRICE_INDEXES. Retain export identity,
completion and scope. An export from another target or an incomplete export
cannot establish that no segments are configured.

The reviewed task UI exposes its header DFF in global mode. Read enabled
global segments and inspect context definitions to detect unsupported input;
do not infer context-specific create support from AttributeCategory alone.
A requested context or context segment requires independently qualified task
mapping before preparation. Blank context does not waive required globals. Require all
applicable mandatory values, including hidden required segments. Resolve each
business Prompt/Name uniquely to ColumnName. Map ATTRIBUTE1–15,
ATTRIBUTE_NUMBER1–5 and ATTRIBUTE_DATE1–5 only to their corresponding
current header CSV fields. Preserve existing context on supported updates.
Reject absent headers, unsupported storage types,
duplicate mappings and out-of-context assignments. Delegate applicable value
set checks to Manage Fixed Assets Flexfield Value Sets through its declared
read-only route; unsupported membership rules remain unverified.

The detail CSV's attribute columns do not prove an exposed detail DFF. Keep
them empty on new rows when no detail information is requested. Supplied detail
information requires independent ownership and mapping evidence and blocks
that affected operation until resolved. Preserve existing attributes on updates.
Explicit DFF changes or clears require a qualified mutation contract; ordinary
create mapping does not authorize them.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.RESOLVE_REFERENCES | decision | 20 | reference_lookup | verified->PINDEX.APPLY_DEFAULTS;blocked->PINDEX.HANDLE_REFERENCES;missing_input->PINDEX.HANDLE_REFERENCES | PINDEX.VALIDATE_INPUT | stop | Execute applicable named resolver contracts through their owners; retain evidence, never infer success. |
