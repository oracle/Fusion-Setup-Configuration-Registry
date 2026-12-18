# Transaction Calendar Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target identity and workflow | Resolve the selected project, environment, task, authentication, active Run Book for import and core privileges through the framework |
| 2 | Existing accounting calendar | Verify prerequisite coverage for creation; a transaction calendar is independent and does not select one accounting calendar as its owner |
| 3 | Current transaction calendar state | Resolve duplicate or update evidence through the supported read hierarchy before preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| accounting_calendar | Existing accounting-calendar setup | Yes | Create | Verify | Successful complete supported Fusion lookup | verify_accounting_calendar_dependency | Oracle documents date generation from the range of existing accounting calendars | If no accounting calendar exists, provide a separately scoped setup request; never create one implicitly | Prerequisite evidence |
| current_calendar | Complete definition/date snapshot | Yes | Pre-import duplicate/update checks; requested or issue-driven additional readback | Lookup | Current supported REST reads, or authorized successful full-data export fallback | resolve_transaction_calendar_snapshot | Identity and preserved values must be established before changing setup | Resolve exact target; inaccessible data is inconclusive | Current parent and all linked dates |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is complete, current and target-bound | Read-only lookup as selected by workflow; no implicit dependency creation |
| Blocked | Prerequisite absent, unresolved or inaccessible | Obtain missing evidence or a separate user decision; do not invent references |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TC.DEPENDENCIES | step | 30 | resolve_dependency | success->TC.DEFAULTS;failure->TC.RETURN_ISSUES | TC.LOOKUPS | stop | Evaluate resolved dependency outputs for the requested operation |

## Evidence

[Oracle 26D average balance setup](https://docs.oracle.com/en/cloud/saas/financials/26d/faugl/set-up-average-balance-processing.html) establishes the accounting-calendar prerequisite and independent transaction-calendar model. Ledger assignment, average-balance enablement, bank/payment template assignment and posting execution are separate tasks, not prerequisites to saving this setup definition. Preserve their scope boundaries.
