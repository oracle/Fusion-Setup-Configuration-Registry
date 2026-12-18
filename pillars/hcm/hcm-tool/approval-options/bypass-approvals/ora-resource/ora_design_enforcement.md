# Design Enforcement

## Oracle Documentation Sources

| Source | Documented guidance |
|---|---|
| [Bypass Approvals — How You Manage HCM Approval Transactions](https://docs.oracle.com/en/cloud/saas/human-resources/faucf/how-you-manage-hcm-approval-transactions.html) | Enabling Bypass Approvals commits the transaction on submission and does not route it for approval. |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate approval process | Require a nonblank approval_process. |
| 2 | Resolve approval process | Resolve one process through find_approval_process_by_name, including a fresh user choice whenever the current lookup is ambiguous. |
| 3 | Scope option configuration | Apply approval options only to the resolved approval process. |
| 4 | Select bypass mode | Enable regular bypass, asynchronous bypass, or neither; never enable both. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every approval-options request | Error | find_approval_process_by_name | approval_process is missing, absent from the finder response, or ambiguous | Supply the requested Process Name; when find_approval_process_by_name reports ambiguity, obtain a fresh choice under its lookup rules. Never reuse a historical selection. | Yes |
| Bypass Approvals configuration | Error |  | regular Bypass Approvals and Asynchronous Bypass Approvals are both enabled, or the requested mode would leave the other option enabled | Select regular, asynchronous, or disabled. Disable the other bypass option before enabling the requested option. | Yes |
| Enabling Bypass Approvals | Warning |  | None | Confirm that immediate transaction commitment without approval routing is intended. | Yes |
| Bypass Approvals mutation | Error |  | The executor does not use the configured Data Loader business object bypassApprovalsCases | Route the mutation through the configured bypassApprovalsCases Data Loader business object; do not substitute a direct REST route or another business object. | Yes |
| Any approval-options report that includes Async Bypass | Error | resolve_async_bypass_flags | The report does not apply the documented support/enabled flag pair, treats an omitted field as null, or requires UI verification for a supported pair | Apply Async Bypass Reporting after resolving the exact process; use the exact labels and disclose missing or inconsistent flags | Yes |

## Async Bypass Reporting

| Situation | What Happens |
|---|---|
| AsyncBypassSupportedFlag=false and AsyncBypassEnabledFlag=null | Report Async Bypass as Unsupported. |
| AsyncBypassSupportedFlag=true and AsyncBypassEnabledFlag=null | Report Async Bypass as Supported but not set. |
| AsyncBypassSupportedFlag=true and AsyncBypassEnabledFlag=false | Report Async Bypass as Supported but disabled. |
| AsyncBypassSupportedFlag=true and AsyncBypassEnabledFlag=true | Report Async Bypass as Supported and enabled. |
| Either flag is omitted, has an unexpected type, or the pair is not one of the four combinations above | Report Async Bypass as Not verified — missing or inconsistent flags and disclose the actual returned values. Do not treat an omitted field as null or infer a supported pair. |

This policy is owned by APPROVAL_PROCESS.ENFORCE_SCOPE and applies to reporting through both the parent Approval Options skill and this nested task. Use the exact labels above without requiring UI checkbox verification. It replaces the earlier UI-dependent reporting policy, changes reporting only, and does not add an async mutation route or relax an approval gate. Source: user-provided four-combination flag reporting requirement in this authoring request.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_approval_process_by_name | Before configuring Bypass Approvals | Canonical Process Name and one-result confirmation | ora_reference_lookups.md |
| resolve_async_bypass_flags | Before reporting Async Bypass | Exact-process support/enabled flag pair and field-presence evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_PROCESS.ENFORCE_SCOPE | decision | 3 | design_enforcement | allowed->BYPASS_OPTION.ENFORCE_EXCLUSIVITY;blocked->APPROVAL_PROCESS.NOT_FOUND | APPROVAL_PROCESS.FIND_BY_PROCESS_NAME | stop | Exact approval process lookup completed |
| BYPASS_OPTION.ENFORCE_EXCLUSIVITY | decision | 4 | design_enforcement | regular->APPROVAL_PROCESS.DONE;asynchronous->APPROVAL_PROCESS.DONE;disabled->APPROVAL_PROCESS.DONE;conflict->BYPASS_OPTION.CONFLICT | APPROVAL_PROCESS.ENFORCE_SCOPE | stop | Exact approval process lookup completed |
