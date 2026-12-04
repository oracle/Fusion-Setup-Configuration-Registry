# Intercompany System Options Error Handling and Handoff Gates

Source: supplied Manage_Intercompany_System_Options.md, Execution and Safety Rules and First-Go Import Quality Gate; repository AGENTS.md error-handling discipline. Task-node completion here is a validation/handoff result, never evidence of a live import.

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input, lookup, default or design check fails | Stop and disclose the exact missing fact, owning rule, source gap and safe next action |
| Metadata, singleton identity or code mapping is ambiguous | Fail closed; do not select a first match, guess a value or generate a candidate import |
| XDF and target-bound task metadata disagree | Classify as catalog mismatch; show column, cited source revision and differing constraint without exposing sensitive values; stop until the target contract is resolved |
| A mandatory flag lacks an accepted value | Do not infer Y, N, Yes or No from VARCHAR2(1), NOT_NULL or a table comment; identify the unresolved mapped field |
| Database creation default is proposed for an update | Reject fabricated identity/version/audit/seed values. Keep supported native source representations and let the owning Data Loader/native workflow handle application conflicts; do not fetch a baseline to bypass the conflict |
| Calendar read returns no exact accounting match | Reject the selected calendar; distinguish a complete empty result from access, transport or pagination failure |
| Calendar read returns several exact identities or contradictory selectors | Return an ambiguity/input validation issue and request a typed selector or CalendarId; do not choose the first row |
| Calendar read is denied or incomplete | Preserve a redacted auth/authz, transport/environment or Fusion API diagnostic; do not misreport an unavailable lookup as a nonexistent calendar |
| A routed runtime operation later fails | Preserve redacted diagnostics and partial successes under the selected project workspace; follow the invoking executor's retry rules |
| Calendar replacement is requested | Delegate eligibility enforcement to core.data-loader and native FSM import; do not perform a separate FSCR period-status precheck or infer eligibility from the calendar LOV |
| Data Loader reports calendar replacement failure or an inconclusive result | Surface the owning Data Loader/native diagnostic and status. Do not report replacement success, force a change, alter periods or automatically retry an uncertain import; use the declared status/recovery workflow |
| Native FSM code or reference validation fails | Surface the Data Loader/Fusion diagnostic for the actual field or reference. Do not replace codes, generate a target-local key, force a default or automatically retry. A submitted package or successful upload is not proof of applied setup |
| An earlier write may have succeeded | Reconcile through the declared read-only verification route before any retry; never replay an uncertain import automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing or invalid user input | Correct the named field and revalidate |
| catalog mismatch | Task or support flags do not match the selected route | Resolve catalog identity; do not substitute a route |
| auth/authz | Missing identity or privileges | Use existing routed auth; cached-token refresh once only where permitted |
| transport/environment | Unreachable or incorrect target | Confirm target and client diagnostics before another declared read operation |
| Fusion API | Declared service rejects a request | Preserve sanitized response; stop before retrying a mutation |
| process timeout | Export/import job exceeds its polling limit | Report task, job/request ID, environment, last status and elapsed wait; use the owning workflow's next-check path |
| process failed | Job ends unsuccessfully | Retrieve ProcessLog/status when available via declared route; preserve partial success and nonzero result |
| artifact persistence | Evidence or package cannot be safely saved | Stop execution and correct destination or artifact integrity |
| approval blocker | Exact execution artifact or approval is missing | Follow the selected executor's preview and approval gate; do not collect a duplicate approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Execution preview | Use the owning Data Loader preview and approval workflow for the selected task/source. State intended business input and impact on new transactions; do not invent before values or claim an independently computed before/after comparison |
| First-attempt import readiness | Show the standard export outcome and native artifact reference through the existing workflow, applicable shared/Data Loader source-validation findings, Task Hook task-specific results, requested business changes and the owning workflow’s preview/approval state. Before import, require task-specific data completeness evidence and mapping/default evidence for transformed values. Do not require the user to reproduce the generic FSM member/header inventory or manufacture Core approval material; persist actual Core outputs only as its project evidence contract requires. |
| Technical gate | Failed export blocks use of that export result. Failed source validation, failed Task Hook checks, unsupported task-specific completeness evidence or unresolved mappings needed for a requested change block preparation/import. Missing pillar-authored generic member/header inventories do not themselves block invoking the shared export workflow. Standard export success does not make the task graph ready; normal planner readiness remains mandatory for task-graph execution. |
| Execution handoff | Route export to shared.setup-export.task-level-export; validation to shared.validation.setup-data-validator and shared.validation.reference-data-validator; FSM import to core.data-loader using its authoritative preview and approval workflow |
| Mutation boundary | No write is implemented by these resources. Use core FSM REST client and Basic Auth/OAuth only through the shared/core skills selected by the active workflow; never bypass a missing route with browser or direct REST |
| Future project run | Persist sanitized validation/readiness and run records plus token usage in the generated task's declared project paths; no secrets, customer values or protected runtime material in reusable resources |
| Failure | Exact task and current rule, failure class, environment, safe artifact refs, relevant external job identifiers when allowed, last status, partial successes and one safe next action; redact credentials and sensitive payloads |

## Precision Evidence Failures

| Situation | What Should Happen |
|---|---|
| Required currency Precision is missing, null, negative or not an integer | Stop applicable amount validation; do not assume 2, use ExtendedPrecision or misreport an unavailable precision as a nonexistent currency |
| Precision boundary conflicts with native float-to-string implementation | Preserve source-version and input-shape evidence, stop unsupported acceptance claims and require the declared validation workflow QA; no automatic rounding or precision workaround |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Technical readiness is incomplete | No ZIP submitted to discover defaults from a failure log |
| Export contract is missing | Do not fabricate an export result, reconstruct the native package from internal XML, or bypass the declared exporter. Before import, do not equate a generic FSM marker or successful download with complete task data. Preserve the expected-payload safeguard through the supported task/package contract without guessing outer ZIP members. Report missing or unsupported completeness evidence and block import preparation. Do not require user-authored fields for standard export. |
| Evidence or preview changes | No reuse of stale comparison, readiness result or approval |
| Unsupported or uncertain mutation | No automatic retry or substitute executor |

## Supplied Application Diagnostics

| Situation | What Should Happen |
|---|---|
| Negative minimum amount | Report FUN_NON_ZERO_AMOUNT; source permits zero |
| Positive minimum amount without Minimum Entered Currency | Report FUN_MIN_CUR_NOT_DEFINED |
| Both currencies are populated and differ | Report FUN_MIN_CUR_NOT_EQUAL_SYS_CUR |
| Currency-dependent amount precision fails | Report FUN_SOPT_AMT_PRECISION; retain boundary-test concern for large/scientific-notation values; do not silently round |
| Currency, numbering, rejection, summarization or calendar list validation fails | Report FUN_ICSETUP_LIST_VALIDATION with the owning field; no guessed alternate |
| Conversion type is invalid or excluded | Report FUN_TRX_CONVRATETYPE_INVALID |
| Default transaction type fails eligibility | Report FUN_SYSOPT_INVALID_TRX_TYPE |
| Hidden SubledgerIntercoCurrency is X and Intercompany Currency is absent | Report FUN_SYSOPT_NO_DEF_CURR |
| Existing application record is absent | Stop; inspected entity disables create/delete. Do not generate an initialization artifact |
| Save or Save and Close Commit reports errors | Do not report saved success; supplied handlers remain on the edit page |

## UI Action and Warning Boundaries

| Gate | What Must Be Shown |
|---|---|
| Save | Captures relevant changes and commits; warnings and saved confirmation follow success; remains on edit page |
| Save and Close | Commits and returns to setup list after confirmation; supplied handler does not invoke Save's change-warning routine |
| Post-save warnings | Currency/amount and summarization changes affect new transactions; minimum currency changed without amount change prompts amount review. These are informational after commit, not pre-write confirmation gates |
| Cancel and Done | Edit Cancel rolls back unsaved changes and returns to summary; summary Done returns to setup list |
| Reset to Default | Modifies the edit transaction only; requires later save. Do not equate it with a committed update or automatic FSM defaults |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.READINESS_GATE | step | 60 | execution_gate | ready->ICSO.HANDOFF;blocked->ICSO.ERROR | ICSO.ENFORCE_DESIGN | stop | Require complete evidenced readiness record before handing off; live approval remains pending under core.data-loader and this node authorizes no write |
| ICSO.HANDOFF | terminal | 90 | terminal | none | ICSO.READINESS_GATE | stop | Return ready for the existing Data Loader preview/approval workflow; live import has not run |
| ICSO.ERROR | step | 100 | error_handler | reported->RETURN_ISSUES | none | stop | Classify and disclose prior failure safely without retrying or inventing a route |
| RETURN_ISSUES | terminal | 110 | terminal | none | none | stop | Return blocking issues and safe next action; never success |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.
