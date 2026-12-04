# Transfer Price Schedule Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and operation | Explicit target; create operation | Stop before reads or package construction | Identify the sandbox and create scope | Every request | |
| Header | Nonblank TpScheduleName and supplied StartDateActive; optional Description and EndDateActive | Request missing name or calendar start | Use a unique name and YYYY-MM-DD input date; do not use a workstation date | Every new schedule | |
| Lines | One or more lines with positive integer SortOrder and at least one LaborTransferPriceRule or NonLaborTransferPriceRule | Request the missing line identity or rule | Each line belongs to the exact proposed parent | Every new schedule | |
| Provider | ProviderOrganization | Stop that line | Supply an exact eligible provider name | DefaultFlag omitted or N; new-record omitted flag defaults N | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text | Name is nonblank, at most 50 characters; optional Description at most 240 | Every header | |
| Line number | Require an integer at least 1; reject fractional, zero or negative values | Every line | |
| Dates | Require valid calendar dates, with supplied end not earlier than its own start; line start may use the disclosed header inheritance | Header and every line | |
| Flags | Accept Yes/No or Y/N and normalize to disclosed Y/N; reject other values and explicit null | DefaultFlag supplied | |
| Percentages | Accept finite decimal numbers; reject negative values and more than four fractional digits without rounding. Four digits is the approved FSCR input policy, not a claimed database scale | LaborPercentageApplied or NlPercentageApplied supplied | |
| Input presence | Natural-language omission of an optional new-record value uses only its documented default or disclosed no-value result. Reject explicit null for mandatory fields, textual null sentinels and customer raw omission/blank/null experiments. Native package blanks for excluded or intentionally valueless optional new fields are constructed and disclosed by the route | Every request | |
| Scope | Reject existing-record edits, rename, end-date changes, deletion, replay, caller-supplied generated IDs, DFF values and project/task/contract assignments | Any such operation or field is requested | |
| Native shape | Require the current four-column header member and 33-column line member in their actual target order with unchanged current ASM metadata. Validate exact type/column/date conformance through the declared native route | Before preview | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPS.INPUT | decision | 1 | validate_input | valid->TPS.DEFAULTS;invalid->TPS.ISSUES | none | stop | Validate the create-only request and supplied input shape; do not submit a configuration change |
