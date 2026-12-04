# Labor Costing Multiplier Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Multiplier identity | MultiplierName and StartDateActive | Report missing or blank name/start; do not use an internal ID | Supply exact name and explicit From Date | Create or existing-row operation | |
| Multiplier value | MultiplierNum | Report missing or blank multiplier | Supply an exact finite decimal | Create or value change | |
| Change intent | Existing Name plus From Date and explicit action/changes | Do not infer a clear or delete from omission | State intended change; affected imports remain held | Update, rename, end-date, clear or delete | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require nonblank text of at most 20 characters; do not truncate or silently rename | Name supplied | |
| Numeric storage | Require finite decimal within precision 22 and scale 4; reject excess fractional digits in FSCR planning rather than round | Multiplier supplied | |
| Zero, negative and upper limit | Zero is a documented uncompensated-overtime example; do not impose a positive-only rule. Negative acceptance and an upper business limit remain unverified; hold affected branches | Multiplier supplied | |
| Date shape | Require real calendar dates and reject To Date before From Date; normalize proposed calendar dates to native YYYY/MM/DD without changing the day | Dates supplied | |
| Optional end | Omitted To Date on new-name create emits empty native field; supplied end emits YYYY/MM/DD. Reject an explicit null token; existing-row blank/null changes remain held | To Date omitted, blank, null or supplied | |
| Field surface | Accept only the four native fields and declared proposal action/identity; reject generated internal ID, child and undeclared fields | Every proposal | |
| Proposed duplicate | Reject repeated names within a multi-create request, regardless of dates; validate every row before any submission. Current target uniqueness remains a separate read/design gate | Multiple rows proposed | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCM.INPUT | decision | 1 | validate_input | valid->LCM.DEFAULTS;invalid->LCM.ISSUES | none | stop | Every multiplier proposal |
