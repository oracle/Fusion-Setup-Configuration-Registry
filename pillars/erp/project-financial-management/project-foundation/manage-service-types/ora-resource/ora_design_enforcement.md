# Service Types Design Enforcement

## Native FSM mapping and preservation

Compare captured native parent/children/metadata with the independent original
producer's exact business mapping and verified baseline. Preserve original
metadata bytes and parent business values. Output selected changed children
only; reject foreign parent joins, unexpected rows, changed audit cells or
unrequested existing-field changes. New audit cells are empty; explicit
updates retain unspecified cells and require matching expected-current guards.
Check code/meaning, description, Enabled, dates, integer sequence and Tag,
omission/default/blank provenance, row counts and no-op exclusions. One conflict
holds the whole package. Native readiness means eligible for Loader preview,
never approved, imported or verified. Review/no-op produces no import.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.FSM_MAPPING | step | 4 | design_enforcement | satisfied->PJFST.FSM_READY;issues->PJFST.ISSUES | PJFST.FSM_DEPENDENCIES | stop | Exact captured mapping, defaults and preservation checked |

The following rules are the separate Read-only Apps Common and local comparison rules.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fixed parent | Confirm lookup identity, extensibility and access from the parent resolver |
| 2 | Classify every row | Use complete current-state evidence; determine absent, identical, conflicting or review-only |
| 3 | Input validation evidence | Retain the normalized date-order result from input validation; no additional lookup is needed for that input-only rule |
| 4 | Batch boundary | A conflict or missing evidence holds all requested creates; no silent partial submission |
| 5 | Preview readiness | Separate new creates from unchanged no-ops; approval follows preview, never precedes validation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every supported request | Blocker | resolve_service_type_parent | Wrong/missing parent, not extensible, or failed access | Stop without changing parent or switching routes | No |
| Every create/review | Blocker | find_service_type_codes | Failed or incomplete read, or multiple exact matches | Require complete unambiguous state | No |
| Create absent code | Information | find_service_type_codes | None when all input and design checks passed | Classify create; preserve existing codes | No implicit update |
| Create existing code | Blocker | find_service_type_codes | Any supplied or defaulted desired value differs from existing row | Show differences and explain update is outside this release; no POST or PATCH | No |
| Identical repeat create | Information | find_service_type_codes | None when all supplied/defaulted values equal existing state | Classify no_op; omitted optional fields are not comparison constraints; never write | No |
| Read-only review | Information | find_service_type_codes | None after complete successful read | Report requested current rows or verified not-found; do not ask for mutation approval | No |
| Multiple requested codes | Blocker | find_service_type_codes | Any row conflicts or lacks required evidence | Show all classifications and hold the write batch; changes to selected rows need a new preview | No silent row exclusion |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_service_type_parent | Every supported request | Exact parent, extensibility, security/access evidence | ora_reference_lookups.md |
| find_service_type_codes | Every supported request | Complete rows and exact match counts | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.DESIGN | step | 60 | design_enforcement | satisfied->PJFST.GATE;issues->PJFST.ISSUES | PJFST.CODES | stop | Every supported request; classify per-code create/no_op/review, hold all creates on any blocker |
