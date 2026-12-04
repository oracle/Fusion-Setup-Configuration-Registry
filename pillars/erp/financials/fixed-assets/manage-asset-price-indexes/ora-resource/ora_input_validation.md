# Input Validation

## Operation Scope

Create a price index with an explicitly scoped period schedule, compare an
existing index, update its description, or change values on verified unused
periods. Keep name, calendar, period identity and period dates unchanged on
updates. Deletion, calendar changes, period renaming/reparenting, independent
original-value/usage-state changes and unqualified DFF mutations are outside
the supported write scope. Do not substitute delete/recreate.

## Required Client Inputs

| Input | Required When | Validation |
|---|---|---|
| Price index name | Create, update or comparison | Nonblank text, maximum 40; exact identity |
| Description | New header or explicit description change | Nonblank text, maximum 240; preserve when omitted on update |
| Calendar name | New header | Nonblank text, maximum 15; verify exact existing calendar |
| Period scope | New schedule or affected period values | Explicit period names or fiscal year within the selected calendar; resolve actual dates internally |
| Index values | Each selected new period or value change | Supplied finite decimal, or an explicitly scoped common value; no invented value |
| Additional information | Required by current header configuration or supplied | Collect configured business labels and scoped values after definition discovery |

Name, description and calendar are required by the reviewed entity/service
contract. A nonempty period schedule is the skill's usable-setup creation
scope; do not claim an Oracle database requirement that a header must have
children. Reuse valid supplied input before asking for missing business values.
Do not ask for set, book, category, currency, database IDs, parent references,
OriginalPriceIndexValue or UsedFlag.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Required text | Reject blank names, descriptions and calendar selections and values exceeding their documented precision; never truncate | Create or changed text | |
| Decimal values | Require finite decimal input; reject nonnumeric values, NaN and infinity. Preserve supplied precision; no currency/percentage conversion or invented positive-only/upper-bound rule | Affected values | |
| Calendar and periods | Require exact existing calendar and selected period coverage; supplied dates must agree with returned real period dates | New period scope | resolve_price_index_calendar |
| Period name | Require nonblank exact calendar period name with maximum 15; never synthesize from a month/year label | New or affected row identity | resolve_price_index_calendar |
| Original value | New row/value change maps original to the supplied index value; reject an independently conflicting original value. Preserve original on unchanged rows | Package validation | |
| Usage state | Reject user attempts to set or reset UsedFlag; use current authoritative state for change eligibility | Create/update/package | resolve_price_index_identity |
| Duplicate ownership | Reject conflicting duplicate headers, duplicate parent/period keys, orphan rows and mismatched child parent references | Bulk/package | resolve_price_index_identity |
| Dates | Require real dates with start no later than end and exact calendar membership; resolve ambiguous date input before serialization | New period rows | resolve_price_index_calendar |
| Additional information | Validate current requiredness, context, storage type and value set. String attribute precision 150; context precision 30; decimal and date attributes retain their native types | Applicable header information | resolve_price_index_dff |

The reviewed detail entity uses BigDecimal and does not declare a numeric
minimum or maximum. Do not copy the Ceilings nonnegative rule or turn a public
example into a range constraint. Negative-value product policy beyond that
contract is not asserted here. Missing values stay missing; zero is distinct
from omission and must not be silently replaced.

The UI displays period names and dates as read-only values. Its number
converter displays up to 15 fractional digits; this is not evidence of an FSM
numeric limit or permission to round supplied decimals during packaging.

## Input Conversation

Show the Definition Proposal Preview from Defaulting Rules. Ask together for
remaining missing name, description, calendar and period/value scope. Resolve
period dates and technical mappings internally; ask for dates only to clarify
an ambiguous business selection. A year alone cannot select a calendar.

After DFF discovery, ask only for missing required business segments using
their configured labels and owning index. Keep optional blanks out of the
question. A missing mapping is a technical blocker, not a request to invent
storage column names. Retain valid input across corrections and revalidate only
affected facts. An input reply does not approve a ZIP or import.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PINDEX.VALIDATE_INPUT | decision | 10 | validate_input | valid->PINDEX.RESOLVE_REFERENCES;missing->PINDEX.HANDLE_INPUT;invalid->PINDEX.HANDLE_INPUT | none | stop | Apply Operation Scope and Field Validation before external retrieval when an input error or unsupported operation is already known. |
