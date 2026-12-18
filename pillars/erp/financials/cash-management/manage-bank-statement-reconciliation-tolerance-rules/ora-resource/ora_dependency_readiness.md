# Tolerance Rule Dependency Readiness

<!-- fscr-supported-operations: create, update -->

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Workflow and executor | Bind selected environment, project, exact task and effective privileges to the approved executor |
| 2 | Template and baseline | Use the shared export route; verify task, release, checksum, freshness and target matching |
| 3 | Assignment safety | Before changing ActiveFlag, require fresh exact-rule evidence that it is not assigned to bank accounts or rule sets |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| CETOL.EXECUTOR | Approved effective privileges | Yes | Before live handoff | Blocked until evidence is supplied | Environment-bound effective privilege report or administrator attestation, including inherited grants | | A successful export proves that action only | Resolve missing entitlement evidence through the access workflow | Executor, environment, observation time and effective entitlement receipt |
| CETOL.ASSIGNMENT | Existing rule usage | Conditional | Existing ActiveFlag would change | Blocked until fresh absence-of-assignment evidence is supplied | Authorized exact-rule UI usage evidence or reviewed supported reference report | | SRC-CE-UI-EDITABILITY prevents UI edits for assigned rules; FSM enforcement is unproven | Ask for missing exact-rule usage proof; do not guess a REST lookup or bypass an assignment | Exact ToleranceRuleName, environment, observation time, bank-account and rule-set usage result |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required current evidence is supplied and validated | Only through its declared shared/core route |
| Blocked | Effective access or applicable assignment evidence is missing, stale or mismatched | No candidate or import for the affected request |
| Not applicable | Bank, bank-account, BU or set creation | No related-setup creation is implied |

No external business prerequisite is invented from the Cash Management parent. Rule use by other setup objects is not a child row in this task package. Assignment and privilege evidence remain runtime prerequisites, not fabricated live facts.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CETOL.DEPENDENCIES | decision | 30 | resolve_dependency | valid->CETOL.DEFAULTS;blocked->RETURN_ISSUES | CETOL.IDENTITY | stop | Check applicable workflow and field-specific prerequisite receipts |
