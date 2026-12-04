# Defaulting Rules

## Default Sources

Apply supported mappings only to new rows or explicitly changed values.
Supplied business values take precedence. There is no universal calendar,
description, fiscal year or index-value default. The UI can initialize period
rows from its last-period state; that transient behavior is not a business
value proposal or an FSM default for this workflow. Never clone exported data
as a default.

The UI value-change listener can copy an entered value to later newly
initialized rows identified by transient PeriodNum state. That UI behavior
does not authorize an FSM package to expand the requested period scope. Apply
one value to multiple periods only when the user explicitly requests it.

## Standard Defaults

| Field | Internal | Default Value | Applies When | Replace Explicit Client Value? | Resolver |
|---|---|---|---|---|---|
| CalendarType | Yes | Exact selected calendar name | Create | No; reject conflict | resolve_price_index_calendar |
| Child parent reference | Yes | Exact owning PriceIndexName | New period row | No; reject conflict | resolve_price_index_identity |
| Period name and dates | Yes | Exact selected calendar period values | New period row | No; validate supplied dates against calendar | resolve_price_index_calendar |
| OriginalPriceIndexValue | Yes | Same exact decimal as PriceIndexValue | New row or supported unused-period value change, following entity setter behavior | No independent override | |
| UsedFlag | Yes | True empty field | New period row only; entity create has no usage default | No customer override | |
| Optional header additional information | No | Blank when no required or supplied segment applies | Create after definition discovery | No | resolve_price_index_dff |
| Detail additional information | Yes | Blank | New row without requested detail information; ownership is not inferred from columns | No | |
| Omitted update fields | No | Preserve verified current state | Supported update | No | resolve_price_index_identity |

## Fields with No Default

| Functional field | CSV Field | Missing-Value Behavior |
|---|---|---|
| Price index name | PriceIndexName | Request business identity |
| Description | Description | Request on create; preserve when omitted on update |
| Calendar | CalendarType | Request on create; preserve existing calendar on update |
| Period selection | PeriodName | Request periods or year; resolve exact period identities internally |
| Index value | PriceIndexValue | Request supplied value or explicitly scoped common value; do not insert zero/one or carry forward |
| Required additional information | Applicable header attribute columns | Request missing required business values after discovery |

## Blank and Update Safety

Write a true empty CSV field when blank is permitted, never a space, null,
None, zero or N sentinel. Preserve ordered headers and trailing empty fields.
Explicit blank in required text is invalid. Do not apply create defaults to
existing records or rewrite an immutable user-supplied ZIP.

For description-only updates, prepare only the scoped header change and retain
the required child CSV header with no child data rows. The importer merges by
alternate key; an omitted child is not a delete. This avoids replaying value
setters on unrelated rows. Fresh verification must still compare the entire
owned schedule with the baseline. Value updates include only affected children
and required parent context; preserve all other existing fields.

## Definition Proposal Preview

| Field | Value |
|---|---|
| Module | Fixed Assets |
| Price index name | Supplied name or Required |
| Description | Supplied description or Required; preserved value on update |
| Calendar | Selected business name or Required; verified existing selection on update |
| Period scope | Selected periods/year or Required |
| Index values | Supplied values or Required |
| Additional information | Configured required/supplied business fields after discovery |

Follow with Period, Start date, End date and Index value. Mark unresolved
calendar dates Needs verification. Show changed and preserved values for
updates. Keep technical flags, identifiers and CSV mappings out of the preview.
Use the parent's existing review gates; this table adds no approval step.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.APPLY_DEFAULTS | step | 30 | apply_default | applied->PINDEX.CHECK_DEPENDENCIES;blocked->PINDEX.HANDLE_DEFAULTS | PINDEX.RESOLVE_REFERENCES | stop | Apply only the documented internal mappings and unchanged-state preservation; never invent business defaults. |
