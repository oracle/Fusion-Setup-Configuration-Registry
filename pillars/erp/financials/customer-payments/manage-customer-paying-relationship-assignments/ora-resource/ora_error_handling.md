# Paying Relationship Assignment Error Handling

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous target or required business value | Return all bounded clarification needs; create no candidate while material hard input/identity remains unresolved |
| End date earlier than start | Report source comparison EndDateActive>=StartDateActive when end nonnull; message key FND:::FND_CMN_END_ERLY_EQ_STRT_DATE; do not fabricate localized message text |
| Lookup access is unavailable | Distinguish evidence/route unavailability from zero matches and invalid value; disclose missing callable path as TBD; do not guess import validation fallback |
| Import returns a processing error | Retain redacted localized processing error and permitted request evidence; source hook catches exceptions into MigratorStatus; do not invent row-specific diagnostics |
| Import fails, times out, or initiation outcome is unknown | Stop before retry; retain accepted identity through active core status workflow, obtain fresh exact-task state when permitted, and require a fresh corrected preview/approval for any later submission |
| 26.10 execution, blank clearing or inherited helper behavior cannot be qualified | Return TBD contract blocker with exact missing evidence; no direct REST/browser write or older branch fallback |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Malformed package, wrong task, invalid date comparison, duplicate/conflicting request or missing exact target | Correct request and rerun the declared preflight |
| Evidence or catalog mismatch | Wrong template/baseline/release binding or incomplete source contract | Obtain correct same-task/release evidence; do not relabel as a Fusion data rejection |
| Auth/authz or transport/environment | Declared target read/lookup/export cannot be completed | Use owning auth/diagnostic workflow; no guessed alternate environment |
| Fusion API/process failure or timeout | Accepted operation reports failure or lacks terminal outcome | Inspect permitted result/log and original process identity; never resubmit automatically |
| Approval blocker | Exact preview/environment/operation lacks current governing approval | Return to the active Data Loader approval workflow; design confirmation alone is insufficient |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task-rule handoff | Exact task/operation, validated tuple, requested versus preserved values, unresolved field/reference/release facts and source-based limitations |
| Before live action | Active Run Book and core.data-loader own immutable preview and candidate-bound approval; generated resource nodes do not submit imports |
| After attempted execution | Keep initiation, terminal processing outcome, fresh-export reconciliation, preservation and Run Book synchronization separate; success at one stage proves no later stage |
| Unqualified behavior | TBD — omitted/blank handling, source helper flag semantics, inherited imported-reference validation and unsupported cleanup details are not established |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Source lookup lacks callable API | Do not invent a REST path, use a direct database query, or label source evidence as developer-local lookup authority |
| Uncertain or failed mutation | Do not retry, resubmit same failed candidate or infer completion from upload/initiation |
| Portable deliverable | Do not embed tokens, credentials, private exports, business data rows, environment-specific role grants or machine paths |
| Source-proven constraints or missing mutation authority | Do not use an uncertainty/readiness override to bypass exact identity, audit restrictions, package integrity, proven-invalid rules or governing approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.READY | step | 60 | execution_gate | pass->PAYREL.VALIDATED;fail->PAYREL.ERROR | PAYREL.DESIGN | stop | Every selected request |
| PAYREL.VALIDATED | terminal | 70 | terminal | none | PAYREL.READY | stop | Return validated task-rule findings only; no Fusion completion or mutation authority |
| PAYREL.ERROR | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | Any declared prior-node failure |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Issue disposition returned to invoking workflow |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-CS-AM-IMPL | PayingRelationshipServiceAMImpl.java; same recorded revision; exclusions185–189, importData228–287 |
| SRC-CS-EO | PayingRelationshipAssignmentEO.xml; FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309; attributes53–446, AltKey447–460, date validator581–599 |
| SRC-CS-SERVICE-VO | Service PayingRelationshipAssignmentVO.xml; same recorded revision; EntityUsage50–52, exported attributes53–244, AltKey245–250 |
| FSCR-CORE-CONTRACT | Selected repository core/runbook and core/data-loader SKILL.md/references at execution time; no replacement task-owned submit route |
