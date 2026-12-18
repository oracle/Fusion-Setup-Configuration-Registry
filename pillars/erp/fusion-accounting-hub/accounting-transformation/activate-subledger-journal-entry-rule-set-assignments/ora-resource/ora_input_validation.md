# Activate Journal Entry Rule Set Assignments Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and operation | One Fusion environment and explicit preview, new submission or resume intent | Block ambiguous target/intent | Resolve the enclosing workflow's target and requested operation before preparing any external action | Every request | |
| Subledger application | Exact business application name/code and canonical positive numeric ID | Block unresolved identity | Resolve the target LOV and reconcile every supplied identifier | Scoped preparation and resume reconciliation | resolve_activation_application |
| Accounting method | Exact method identity with canonical code and owner/type | Block missing or ambiguous identity | Resolve the method rather than defaulting its type from the report | Scoped preparation and resume reconciliation | resolve_activation_method |
| Effective job parameters | Verified deployed REST envelope and explicit STRING positional values; argument 4 N and argument 5 from the status-selection rules | Block an unverified executable request or a mode inconsistent with user intent | Apply declared defaults and status mappings, then verify the target job/envelope; log/output links and saved JERS state are not required | New submission preparation | verify_activation_job_contract |
| Resume identity | Positive whole request ID plus the original environment, XLAABACR identity and intended scope | Block incomplete or conflicting resume input | Retrieve and reconcile the exact existing request; never interpret resume as a new submission | Resume and status/result reconciliation | read_activation_request |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Numeric identifiers | Require a positive whole request ID for resume and a positive canonical numeric business application ID; serialize the resolved application ID as STRING for argument 2 | Supplied or resolved identifiers | |
| Scoped binds | Require nonblank method code, application ID and method type. Null values are open filters in the report cursor and must not represent a scoped request | New activation preparation | |
| Mode shape | Keep preview, normal activation, report-only and alternative compile modes distinct. Only the verified normal binding can be prepared for execution | Request mode supplied | verify_activation_job_contract |
| Status-selection input | Accept Incomplete Status Only as Yes/No or Y/N, ignoring case and surrounding whitespace. Treat an explicit activate-all-statuses request as No. Reject contradictory explicit selections; an omitted selection is resolved by the defaulting rules | Normal activation preparation | |
| Status scope versus application scope | All applications or all contexts does not mean all JERS statuses. Resolve application/context scope independently from the Incomplete Status Only selection | Broad scope requested | |
| Method-name and scope boundaries | In a method-only submission prompt, keep the full supplied method name, including any words that also name a subledger. Keep the application and status selection already established for the same pending activation unless the user separately changes them. If the wording still leaves competing interpretations, clarify before preparing the executable preview | Submission follows a separate scope-selection turn | resolve_activation_method |
| Selection shape | A per-JERS or event restriction is not a supported job parameter | Requested subset selection | |
| Request placeholders | Reject RESOLVED_* and VERIFY_TARGET_ARGUMENT_5 tokens or any other unresolved value in an executable request | Executable preview | verify_activation_job_contract |
| Job-result identity | Require a positive accepted request ID bound to the original environment, XLAABACR job and selected method/application scope; missing or conflicting identity blocks attribution. Completion verification uses only the matched Scheduler job status | Result verification | verify_activation_outcome |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Method name has several owners/types | Ambiguous | Resolve the intended owner before request preparation; do not select the first match | resolve_activation_method |
| Existing request is supplied | Verify | Reconcile the original request and scope rather than preparing a new submit | read_activation_request |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| XLAABACR.VALIDATE_INPUT | decision | 10 | validate_input | valid->XLAABACR.APPLY_DEFAULTS;invalid->XLAABACR.HANDLE_ISSUES | none | stop | Validate operation and supplied shape; require resolved technical values only after their declared lookups |
