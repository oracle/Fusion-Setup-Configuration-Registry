# Transfer Price Schedule Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current header/line baseline | Establish absent exact identities through find_transfer_price_schedule_state |
| 2 | Existing typed rules | Resolve all supplied rules through resolve_transfer_price_schedule_rules |
| 3 | Amount and conditional organization references | Verify codes and each supplied organization through their owning resolvers |
| 4 | Native package and execution services | Confirm target task eligibility, exact schema, declared route and durable Run Book context |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TPS.BASELINE | Absent new identities | Yes | Every create | Verify | Fresh target task export | find_transfer_price_schedule_state | Prevent existing-record modification or replay | Choose an absent name; do not resubmit an existing fixture | Absence and preservation baseline |
| TPS.RULES | Manage Transfer Price Rules | Yes | Any rule slot supplied | Verify | Fresh Rules task export | resolve_transfer_price_schedule_rules | The schedule uses existing typed calculation rules | Correct the reference or complete its separately approved prerequisite first | Verified typed names and coverage |
| TPS.AMOUNT | Supported amount type | Yes | Every line | Verify | Current target lookup | resolve_transfer_price_schedule_amount_type | Stored codes must be enabled and effective | Select a verified code; never infer combined-type availability | Canonical amount code |
| TPS.ORGS | Eligible organizations | Conditional | Provider or receiver supplied | Verify | Current organization LOV | resolve_transfer_price_schedule_organizations | Native resolution must identify one eligible organization | Resolve exact names and native reference context before preview | Organization identities and context |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable reference and absence evidence is complete | Read-only lookup; proceed to design checks |
| Blocked | Missing, wrong-type, ambiguous, ineffective or failed reference evidence | No dependent preview or write; no automatic prerequisite creation |
| Separate prerequisite | A referenced rule or organization must be established | Hand off to its owning task and distinct approval; resume after independent verification |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TPS.DEPENDENCIES | decision | 4 | resolve_dependency | ready->TPS.DESIGN;blocked->TPS.ISSUES | TPS.LOOKUPS | stop | Evaluate every applicable prerequisite using only the owning resolver results |
