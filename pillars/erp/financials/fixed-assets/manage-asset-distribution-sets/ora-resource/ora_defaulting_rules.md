# Defaulting Rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| BeginDpis and EndDpis | Blank optional applicability bounds | Create with omitted bounds and compatible current contract | No |  |
| Employee reference fields | Blank; no employee assignment | Create with no requested employee and compatible current contract | No |  |

## No Business-Value Defaults

The reviewed header/line entities, service/UI views and create/setter methods
declare no book, Name, Description, account, location or percentage default.
Require the supplied values and validated reference results; do not invent a
100% first line, select the first book/account/location/person, copy another
set's distribution or use the agent date. The table's optional blanks are FSCR
preparation choices supported by source optionality, not measured FSM omission
behavior. The template is header-only and declares no defaults.

Resolved application, GL structure and location-structure values are reference
mappings from ora_reference_lookups.md, not business defaults. SysEffectiveDate
may carry the verified requested/application validation date when the current
contract requires it; it is not BeginDpis or a silently assigned current date.
No public numeric IDs or audit/version/agent values are authored. Schema
ObjectVersionNumber defaults are technical concurrency behavior, not task input.

## Omitted-Value Handling

| Situation | What Happens |
|---|---|
| Percentage serialization | Use exact decimal arithmetic and a lossless three-decimal textual representation after input precision validation. This preserves value; never round or rebalance allocations |
| Update omissions | Explicitly preserve every omitted header field and owned line from verified current state when safe under the current contract; do not assume a missing row is a delete |
| Existing employee omitted from an update | Preserve its exact verified person mapping; absence of new employee input is not a clear |
| Explicit clear | Treat separately from omission; block until supported clearing semantics and the exact intended delta are established |

The importer delegates persistence to MigratorHelper.readXML. The reviewed
module does not establish that blank CSV values automatically preserve current
fields or that an omitted child is automatically retained/deleted.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DS.APPLY_DEFAULTS | step | 70 | apply_default | applied->DS.ENFORCE_DESIGN;blocked->DS.HANDLE_ISSUES | DS.CLASSIFY_OPERATION | stop | Apply Standard Defaults, No Business-Value Defaults and Omitted-Value Handling. |
