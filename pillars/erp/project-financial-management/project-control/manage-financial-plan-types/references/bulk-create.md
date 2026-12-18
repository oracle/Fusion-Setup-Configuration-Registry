# Several Financial Plan Types in one FSM package

Use the existing preparation command with a request envelope containing only
`requests`, a nonempty list of the existing single-record create requests:

```json
{"requests": [
  {"operation":"create","rows":{"PJO_FINANCIAL_PLAN_TYPE.csv":[{"Name":"Example Cost Budget","StartDate":"2030-01-01"}],"PJO_PLAN_OPTION_GEN_OPT.csv":[{}]},"intent":{"planClass":"Budget","planningAmounts":"Cost only","calendars":{"COST":"None"},"settings":[{"member":"PJO_FINANCIAL_PLAN_TYPE.csv","field":"StartDate","option":"","value":"2030-01-01","requested":"Start on January 1, 2030."}],"unresolved":[]}},
  {"operation":"create","rows":{"PJO_FINANCIAL_PLAN_TYPE.csv":[{"Name":"Example Cost Forecast","StartDate":"2030-01-01"}],"PJO_PLAN_OPTION_GEN_OPT.csv":[{}]},"intent":{"planClass":"Forecast","planningAmounts":"Cost only","calendars":{"COST":"None"},"settings":[{"member":"PJO_FINANCIAL_PLAN_TYPE.csv","field":"StartDate","option":"","value":"2030-01-01","requested":"Start on January 1, 2030."}],"unresolved":[]}}
]}
```

This illustrates shape, not qualified target reference values. Resolve business
choices through the existing readers and retain each original request. Each item
may use its own supported class, amount mode, calendar and optional references.
Every item has its own intent, settings, origins and optional actions. There is
no global business default and no mixed create/update or bulk-update operation.
Existing single-record create/update requests remain accepted unchanged.

Preparation validates every item against the same current complete baseline,
qualified target template and reference evidence. It then emits one metadata
member and the existing eight CSV members, with all requested parent/child rows.
It preserves metadata bytes and template ordering. Aggregate source/uncompressed
content stays within 32 MiB, with the existing 32 ZIP-entry safety bound and exact
task inventory. It never emits a ZIP of per-record ZIPs or submits individual
records in a loop. A failed or unresolved item prevents a loadable output file.

The standard resource-assignment default for a single-currency create is
currently unqualified for this native import route. Such a record returns
`not_ready` with `qualified_single_currency_assignment_default_mapping` and
its affected parent/option sides; the entire aggregate returns no ZIP, even
if another member is ready. Explicit/captured create assignment Y with
multicurrency N blocks under the native PJO-2205503 dependency. Do not choose
N/null/omission, alter multicurrency or submit a ready subset as a workaround.

A shared CSV column makes an omitted row value a native blank. Only create
Description/EndDate, option GenActAmtsThruCode and an omitted all-task Forecast
MapActSummaryFlag have supported cross-record blank filling in this batch contract.
Conversion type/date-type/fixed-date columns also permit native nulls when that
record omitted the entire conversion role, or when a fixed date is inapplicable
to its explicit line-start/line-end conversion date type. Each record must first
pass standalone conversion validation. A missing required paired value or fixed
date still rejects the record and whole batch. Record each permitted null and
its distinct provenance in `blankUnionCells`.
Other differing populated-row masks are held as `BATCH_MIXED_MASK_HELD`; separate
requests or an explicitly reviewed extension are needed. Budget creates explicitly materialize a null summary cell; non-A Forecast creates
materialize their native N before aggregation. Never assume blank is N,
clear an existing record, or silently choose a value from a neighboring parent.

Periodic multicurrency Budget cost-only and same-version combined records use
their own exact layout default from the Standard Defaults table in
`../ora-resource/ora_defaulting_rules.md`. They can share the layout column with
Award Budget records. This is per-record defaulting before aggregation, never
blank filling or a relaxation of the mixed-mask guard.

The returned intent is `{"records": {"Exact Parent Name": <retained intent>}}`.
Validate this complete mapping with the actual aggregate source at the current
Task Hook event. Every parent must have exactly one intent; unexpected or missing
names block. Global native-key/orphan checks precede per-parent validation. A
reference to another new parent is not established by inclusion in the package;
financial-source references must resolve in the independent baseline.

Use the installed Data Loader preflight and Task Hook workflow in [load-session.md](load-session.md)
for the one aggregate ZIP and the existing task context. Evaluate all record
partitions and all planned rules before requesting its preview. Show the per-record
origin summary separately and display core's prescribed preview unchanged. Core
alone owns the current approval and one submission. Changing any record, reference
evidence or target requires a new capture/preview/approval; stale evidence must not
be renewed in place. Do not import a passing subset automatically.

After terminal status and row messages, acquire a fresh independent complete
exact-task export. `verify_readback.py` checks every requested parent, its option
shape, exact submitted persisted fields, parent-scoped generated translations, unexpected
relationships and every baseline row. It returns per-parent results and global
preservation issues. A missing/failed/skipped parent or unexpected side effect
prevents aggregate acceptance. Do not promise server atomicity or retry a partial
or uncertain batch; reconcile each identity through the owning workflow first.

TransCurrencyName is a nonpersistent display field. The comparison retains its
submitted/exported values separately; the owning workflow must retain the live
currency resolution and captured validation. Currency codes and relationships
remain strict, and all existing baseline export fields remain preserved exactly.

Native saved-state verification does not establish UI parity. Manual equivalents
and reopened imported records must still be compared for every selected valid case.
