# Manage Revenue Methods — Error Handling

Prefix the task-authored codes below with PJB_REVENUE_METHOD. They are FSCR findings, separate from actual Oracle PJB errors. Return one consolidated independent-blocker report, deduplicate shared technical causes and mark dependent checks Not assessed.

## Error Situations

| Situation | What Should Happen |
|---|---|
| MISSING_INPUT | A required business value is missing. Name the missing field and applicable choices |
| REF_UNAVAILABLE | The supported reference read failed or qualified application-date context is unavailable for an included extension. Implementation owner restores access/route; dependent eligibility not assessed. Do not prompt for a method date or block ordinary no-assignment methods |
| REF_INCOMPLETE | Scope, pagination or required evidence is incomplete, including malformed application-date context or missing/invalid extension effective dates. Complete the evidence; do not report not-found |
| EVENT_TYPE_NOT_FOUND | A supplied exact event type name has no current REST match: state that it does not exist; the user must create a revenue-only event type that disallows adjustments, then supply its exact name. Do not create one automatically. This is the event-specific REF_NOT_FOUND exception/message |
| REF_NOT_FOUND | A complete exact lookup has zero matching identities. Report exact missing prerequisite; no automatic substitution |
| REF_AMBIGUOUS | Multiple distinct identities match. Resolve full identity; never select first result |
| REF_INELIGIBLE | Actual evidence proves a specific eligibility rule fails, including a selected extension starting after or ending before the qualified application date. Identify the rule and affected field |
| VERIFY_UNAVAILABLE | Full saved-state evidence cannot be obtained. No success claim; qualify independent reader |
| EXEC_UNSUPPORTED | No supported implemented path for the requested operation. Record exact gap/owner; do not switch to direct REST or UI |
| Oracle task validation error | Retain exact native message and relevant row/field. PJB_REVENUE_METHOD_NAME is duplicate name; PJB_BILL_RATE_TYPE_REQD requires both rate fields despite its wording; PJB_CFG_EVT_TYPE_NON_ADJ rejects adjustable process-configurator events |
| Native timeout/error/partial result | Do not automatically retry or claim whole-batch rollback. Reconcile every parent, assignment and translation through the owning workflow |
| Missing execution qualification | Supported creates and event-only updates may reach governed live execution after qualified state/reference checks and owner approval. Distinguish local validation from native saved-state acceptance. Other existing-state mutation remains held |
| Event update preservation | Any unrelated field/key drift, missing sibling/language row or unqualified baseline blocks handoff. An unchanged selected event is no_op and submits no import; never remove/recreate the assignment |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing or proven invalid supplied value | Correct the identified business input |
| catalog_or_metadata_mismatch | Task, R scope, header, schema or immutable artifact mismatch | Resolve binding before preparation |
| auth_authz | Declared core workflow reports authentication/authorization failure | Use owning core policy; no task-local login |
| transport_environment | Network/service request fails | Retain bounded diagnostics; no write replay |
| fusion_api | Native response rejects request | Retain actual error and reconcile saved state |
| process_timeout | Owner polling window expires | Retain request/process and last status; resume status only |
| process_failed | Native job reports failure | Retain ProcessLog and reconcile survivors |
| artifact_persistence | Required evidence cannot be saved | Stop before mutation or report uncertain persistence |
| approval_blocker | Exact owner approval is absent or changed | Return the owning Data Loader approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Handoff | Exact target, task, retained intent, validated full delta and references; task readiness is not mutation approval |
| Native completion | Report execution and independent business verification separately. ALL_GOOD is validation readiness only; final business success requires observed matching saved state |
| Secrets | Never print tokens, secrets, private keys, raw credentials or base64 ZIP content |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Incomplete graph/readers | No override, fake approval, guessed API or private core-function call |
| Uncertain submission | No blind replay or automatic cleanup |
| Downstream setup | Do not create plans, contracts, events, budgets or forecasts, or run Generate Revenue as part of this task |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.RM.HANDOFF | step | 60 | execution_gate | ready->PJB.RM.RETURN_SUCCESS;issues->PJB.RM.ERROR | PJB.RM.DESIGN | stop | Return validated facts and immutable artifact to owning core.data-loader only when every contract is qualified; do not submit here |
| PJB.RM.RETURN_SUCCESS | terminal | 70 | terminal | none | PJB.RM.HANDOFF | stop | Return task validation readiness; never report a Fusion write or business PASS from this terminal alone |
| PJB.RM.ERROR | step | 80 | error_handler | reported->PJB.RM.RETURN_ISSUES | none | stop | Classify established causes and retain actual partial state; a blocked graph cannot reach mutation |
| PJB.RM.RETURN_ISSUES | terminal | 90 | terminal | none | PJB.RM.ERROR | stop | Return consolidated blockers and one safe owner next action |
