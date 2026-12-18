# Activate Journal Entry Rule Set Assignments Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and mode | Bind the exact method code/type, business application and status selection |
| 2 | Execution handoff | Validate the required envelope and approval binding before one ESS submission; preserve the accepted request ID before polling |
| 3 | Completion | Use only the matched Scheduler job status |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Accounting method identity | Error | resolve_activation_method | Missing, ambiguous, disabled or conflicting method identity | Resolve the exact enabled method and its type | No guessed identity |
| Subledger application identity | Error | resolve_activation_application | Missing, ambiguous or conflicting application identity | Resolve the exact selected application and its canonical ID | No guessed application ID |
| Normal execution preparation | Error | verify_activation_job_contract | Unverified required envelope or parameters inconsistent with user intent | Send all arguments as STRING; argument 4 N and argument 5 Y by default, or N for all statuses / Incomplete Status Only No | No null or omitted mode arguments or silent selection override |
| Status scope | Error | | All applications or contexts is treated as an all-status selection | Keep application breadth and status mode independent | No implicit status broadening |
| New submission | Error | | The same approved action was already dispatched, an earlier attempt has an uncertain outcome, or an accepted request is being treated as a new submission | Delegate the exact approved request once; retain the approval-consumption record and persist the accepted request ID with its target/job/scope receipt before polling. No global active-request precheck is required; leave execution overlap to Scheduler | No blind resubmission or reuse of a consumed approval |
| Execution route | Error | | The enclosing workflow has not selected the ESS route | Preview the exact request and delegate submission exclusively to core.fusion-api.ess-job-submitter after approval | Select the ESS route before preview and obtain approval before dispatch |
| Resume identity | Error | read_activation_request | Wrong request, environment, job or retained scope | Reconcile the original accepted request before attributing its status | No unrelated request substitution |
| Job completion | Error | verify_activation_outcome | Matched Scheduler status fails to verify success | Apply the activation status verification rule to the response from the shared ESS submitter | Report only the verified job-level outcome |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_activation_method | Scoped request preparation | Exact enabled method code/type | ora_reference_lookups.md |
| resolve_activation_application | Scoped request preparation | Exact subledger application and canonical ID | ora_reference_lookups.md |
| verify_activation_job_contract | Executable preparation | Required job/envelope and explicit parameters | ora_reference_lookups.md |
| read_activation_request | Resume or status tracking | Matched accepted request identity and status | ora_reference_lookups.md |
| verify_activation_outcome | Completion verification | Matched Scheduler status fields and diagnostics | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| XLAABACR.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->XLAABACR.RETURN_READY;blocked->XLAABACR.HANDLE_ISSUES | XLAABACR.CHECK_DEPENDENCIES | stop | Validate scope, mode, applicable request/result evidence and execution boundary; return readiness only, never submit or poll from the resource graph |
