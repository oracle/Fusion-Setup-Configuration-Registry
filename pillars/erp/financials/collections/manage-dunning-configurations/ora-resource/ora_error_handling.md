# Dunning errors and execution boundary

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Error Situations

| Situation | What Should Happen |
|---|---|
| IEX:::IEX_ATTR_NOT_EXISTS_TARGET_INS | Report the exact surfaced reference diagnostics; the hook may remove input rows and retain recoverable errors. Not every child missing-set/bucket path explicitly rejects. Do not claim all-row rollback or successful preservation. |
| IEX:::NO_AGING_BUCKET; IEX:::POSITIVE_STAGE_REQUIRED; IEX:::POSITIVE_DAYS_REQUIRED; IEX:::NO_LETTER_NAME; IEX:::DUPE_DUNNING; IEX:::DUNNING_DETAILS_REQUIRED | Use the validation/design owner for the exact input or policy rule; disclose the actual message without inventing additional product constraints. |
| Report list empty or UI service error | Do not conclude that a target report/template is absent solely from an empty list or caught access/operation/parameter exception. |
| Accepted, running, partial, warning or unknown import status | Keep initiation, terminal process result and fresh persisted-state reconciliation separate; stop before retry. |
| Fresh read-back unavailable | Remain unverified; retain permitted process identity and request current-state evidence through the selected read/export route. |
| Blank clear fails mandatory/key/history/type/operation validation | Reject before candidate generation with the affected field/rule; retain the user's clear intent and do not convert it to omission or a default. |
| Read-back changes an omitted detail/translation row | Treat as preservation failure; do not report success, retry automatically or infer that restoring/deleting rows is supported. |
| Remaining operation/evidence gaps | Return evidence_unresolved with the exact entity/field, intended operation, omitted-versus-clear intent, unanswered question, evidence source/owner and next check. Preserve the original request and affected candidate hold; no automatic candidate, direct REST/browser write or submit fallback. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Evidence unresolved | Required source/target contract unqualified | Obtain exact evidence; do not label product unsupported |
| Application failure | Actual process/row error observed | Establish persisted state before a fresh approved attempt |
| Unknown outcome | Response/status cannot establish result | Stop; never resubmit automatically |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Static readiness | Show unresolved task caller/field/reference contracts, incomplete registry nodes and missing runtime/adapter/live qualification separately from passing static checks. MigratorHelper and the exact ApplCore SetIdSetPVO/SetIdSetCodeKey remain trusted dependencies; do not report their definitions as missing task evidence. |
| Future business design | Complete normalized design and unresolved eligibility; separate business confirmation |
| Future execution | Active core environment/task, immutable preview and candidate/session-specific approval; only one submission |
| Future verification | Terminal zero-failure result plus fresh exact-task export and requested/preservation reconciliation; outcome limits remain visible |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| This static draft | Do not submit setup, create operational jobs, generate/send correspondence, or infer create/update/end-date/delete support |
| Missing identity, key/audit or preservation controls | Do not use a readiness override or application-validation uncertainty acceptance to bypass a hard control |
| Partial or unknown outcome | Do not replay an approval/session or automatically retry |
| Cleanup | Do not assume physical deletion/restoration is supported; cancelling a strategy task does not stop scheduled letter delivery |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.EXECUTION_BOUNDARY | step | 60 | execution_gate | blocked->DUN.RETURN_ISSUES | DUN.DESIGN | stop | All requests; static draft has no execution-success branch |
| DUN.RETURN_ISSUES | terminal | 70 | terminal | none | none | stop | Return exact unresolved issues to the invoking workflow |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-TEMPLATE-IMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/view/DunningTemplateVOImpl.java (logical view read; 261119.0600.S) | executeQueryForCollection calls BIPUtil.getReportService(null).getReportDefinition(/Financials/Collections/Correspondence/SendDunningBatchProcess.xdo); list of template IDs populates TemplateName and TemplateNameDisplay. Exceptions are logged/caught; no deployment/readiness success inferred. |
| DUN-DOC-TASK-STATUS | https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/collections-task.html | An open automatic Dunning Letters strategy task can mean Send Dunning Letters is already scheduled; cancelling the task does not stop letter sending. Do not use task cancellation as delivery cleanup. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.

<!-- E2E-DISCOVERY:DUN-QUAL-PARTIAL-002 -->
## Observed partial failure and audit history

A native failed import has been observed to persist requested Description changes and native last-update history changes. Treat failure as a failed attempt, not proof of rollback. Obtain fresh whole-task readback and reconcile requested and untouched rows before designing a separately approved recovery. Copying fresh audit inputs does not guarantee unchanged server-managed last-update outputs. Never backdate audit fields or carry an acceptance of exact historical changes into a future drift waiver.
