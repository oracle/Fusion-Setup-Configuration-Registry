# Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by BEXR.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at BEXR.RELEASE_BLOCKED before task input validation, balance or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm optional report composition | Allow zero included exceptions for report creation; validate distinct compatible bindings only for supplied entries. Report execution readiness is separate from definition creation. |
| 2 | Confirm restriction compatibility | Validate any Payroll or Consolidation Group restriction against the selected LDG. |
| 3 | Confirm FSM schema and child relationship | For import, use only current task-specific export evidence;do not infer the CSV contract, reuse the adjacent task template, or copy parent view/key values into the included-exception child. |
| 4 | Confirm live-operation approval | Immediately before an FSM import, bind approval to the exact target pod, task code, immutable ZIP/hash, and operation. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Included exceptions are supplied | Error | evaluate_balance_exception_for_fsm | Duplicate exception or supplied exception lacking an LDG-owned or compatible seeded/shared FSM binding | Correct the supplied membership; an empty list is valid for definition creation | Yes |
| A definition restriction is supplied | Error | resolve_payroll_by_ldg | Consolidation Group or Payroll is unresolved or incompatible with the selected LDG | Correct or remove the optional restriction | Yes |
| FSM import is prepared | Error | verify_report_task_template_export | Current task-specific template/export ZIP, schema, or target-pod evidence is unavailable | Obtain a current template export and capture redacted evidence | Yes |
| FSM import contains included exceptions | Error | verify_report_task_template_export | A `PAY_EXCEPTION_REPORT_SUFFIX` row does not use `BalanceExceptionReportEntryMigration`, or its grouping key is not `BaseBalExceptionName,LDG,ReportName` | Correct the child view instance and grouping key from current task export evidence | Yes |
| FSM import has no definition restriction | Error | verify_report_task_template_export | `ConsolidationSetId` or `PayrollId` is an empty CSV field rather than `#null` | Preserve blank display names and encode omitted identifier values as `#null` from the current task export pattern | Yes |
| FSM import contains included exceptions | Error | evaluate_balance_exception_for_fsm | The user-supplied exception name has no usable FSM binding after seeded/shared applicability evaluation | Evaluate the UI name against selected LDG and legislation applicability; do not use an existing-report export or require the user to supply an ID | Yes |
| FSM import is submitted | Error | verify_report_task_template_export | Exact approval is not bound to target pod, task code, immutable ZIP/hash, and operation | Obtain explicit approval immediately before submission | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| evaluate_balance_exception_for_fsm | Included exceptions are supplied | BaseBalExceptionName;BalExceptionId;LDG;legislation context;seed/shared provenance;duplicate status | ora_reference_lookups.md |
| resolve_consolidation_group_by_ldg | A Consolidation Group restriction is supplied | ConsolidationSetId;selected LDG | ora_reference_lookups.md |
| resolve_payroll_by_ldg | A Payroll restriction is supplied or the report will be run | PayrollId;selected LDG;effective payroll context | ora_reference_lookups.md |
| verify_report_task_template_export | FSM import is prepared or submitted | Task-specific ZIP/hash;CSV schema;target-pod evidence;approval evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEXR.CHECK_RELEASE | decision | 2 | design_enforcement | supported->BEXR.VALIDATE-REQUEST;unsupported->BEXR.RELEASE_BLOCKED;blocked->BEXR.RELEASE_BLOCKED | BEXR.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later balance design rules |
| BEXR.ENFORCE-FSM-DESIGN | step | 13 | design_enforcement | passed->BEXR.EXECUTION-GATE;blocked->RETURN-ISSUES | BEXR.APPLY-BASE-NAME-DEFAULT | stop | A validated report definition or FSM import is prepared |

## Minimum Release Enforcement Source

- Developer instruction: all Payroll Balances tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
