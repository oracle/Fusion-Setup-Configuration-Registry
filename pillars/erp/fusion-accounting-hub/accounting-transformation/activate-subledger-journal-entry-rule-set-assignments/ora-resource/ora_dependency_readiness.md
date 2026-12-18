# Activate Journal Entry Rule Set Assignments Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Method and application | Resolve exact enabled method code/type and intended application scope |
| 2 | Job parameters | Validate the selected target envelope and explicit mode arguments |
| 3 | Existing request | When resuming, preserve and reconcile the known accepted request identity; a new submission does not require global Scheduler history |
| 4 | Completion | Verify only the matched Scheduler job status |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|---|
| XLAABACR_JOB | Declared ESS job and request contract | Yes | New executable request preparation or reference inspection | Verify | Exact XLAABACR job/argument contract and a selected target reference request when inspected | verify_activation_job_contract | The prepared request must bind the correct Scheduler job and business scope; a reference request has its own historical scope | Use application FscmEss, product XLA and named STRING arguments. Before dispatch, match the approved target environment and REST origin to the ESS adapter's selected effective properties and managed authentication context | Validated job/envelope and explicit arguments; observed reference fields when applicable |
| XLAABACR_APP | Business application | Yes | Scoped preparation and request identity reconciliation | Lookup | Target subledgerApplicationsLOV | resolve_activation_application | The business application ID is different from the Scheduler application | Resolve every selected business application exactly | ApplicationId, ApplicationName and ApplicationShortName |
| XLAABACR_METHOD | Enabled accounting method | Yes | New activation preparation | Verify | Target accountingMethods | resolve_activation_method | The method code and type bind arguments 1 and 3 | Resolve one enabled method matching the supplied identifiers | AccountingMethodCode, AccountingMethodTypeCode, EnabledFlag |
| XLAABACR_REQUEST | Accepted request identity | Conditional | Resume or status verification | Verify | Same-target Scheduler request and retained submission receipt | read_activation_request | Status must belong to the accepted target/job/request | Preserve the original request ID and scope | Matched request identity and Scheduler status |
| XLAABACR_OUTCOME | Scheduler job result | Conditional | Completion verification | Verify | Matched Scheduler request status | verify_activation_outcome | Job status is the only completion check for this task | Apply the activation status verification rule to the matched response from the shared ESS submitter | Job-level result and returned status diagnostics |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable identity, scope, parameter and request evidence is established | Only selected read-only checks before the enclosing workflow's approved submission |
| Pending | A known accepted request is nonterminal | Track the same request; no duplicate submit |
| Blocked | Required submission or request-identity evidence is missing/conflicting | Stop the affected path and report the exact prerequisite |
| Not Applicable | The operation does not require a dependency | Skip that dependency without adding report or JERS-state checks |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| XLAABACR.CHECK_DEPENDENCIES | decision | 40 | resolve_dependency | satisfied->XLAABACR.ENFORCE_DESIGN;blocked->XLAABACR.HANDLE_ISSUES | XLAABACR.RESOLVE_REFERENCES | stop | Evaluate only operation-applicable dependencies; pending or unresolved prerequisites cannot produce submission readiness or a successful job-status claim |
