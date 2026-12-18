# Error Handling

## Minimum Release Error Situations

| Situation | What Should Happen |
|---|---|
| Verified target release is below 11.13.27.01.0, or release verification is missing, invalid, or failed | Return CGR.RELEASE_BLOCKED. For a verified lower release, classify as input_validation and report status unavailable with detected and required versions. Unknown or invalid evidence returns status blocked with input_validation; classify retrieval failures under their actual auth/authz, transport/environment, Fusion API, or timeout failure class. Stop before task-specific reads, metadata, sample generation, export, validation, preparation, preview, approval, or import; no waiver or alternate route may bypass eligibility. |

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| A Component Group Rules request is received | End the current task as REDIRECTED and return the exact Payroll Components handoff to the invoking Implementation Router; do not process the request in this task. |
| The invoking workflow cannot consume the redirect handoff | Show the exact handoff and stop. Do not load or execute the Payroll Components SKILL.md from this task and do not fall back to the legacy route. |
| The requested legacy function may not be supported by Payroll Components | Preserve the normalized business objective and let a fresh Payroll Components run classify the function as supported, deferred, or unsupported. Do not claim feature parity. |

## Error Classifications

| Result Category | When Used | Next Action |
| --- | --- | --- |
| Redirected | Every request for this setup task | End the Component Group Rules run and have the outer Implementation Router start a fresh Payroll Components task run. |

## Disclosure Rules

| Gate | What Must Be Shown |
| --- | --- |
| Redirect identity | result=REDIRECTED; requested_task_code=PAY_MANAGE_DEDUCTION_GROUP_RULES; requested_task_name=Component Group Rules; target_task_code=ORA_PAY_MANAGE_COMPONENTS; target_task_name=Payroll Components; target_skill_id=hcm.global-payroll.calculation-cards-and-calculation-values.payroll-components; router_skill_id=router.implementation-router; reuse_legacy_execution_state=false |
| Handoff state | Preserve the normalized implementation objective only. Do not carry legacy artifacts, approvals, resolved identifiers, CSV assumptions, task-node state, or retry state into the destination run. |
| Scope boundary | The target is a replacement route, not a one-to-one parity promise. The Payroll Components skill independently determines supported, deferred, and unsupported functionality. |
| Side effects | Disclose the read-only environment-release preflight. This task performed no task-specific Fusion API call, browser action, export, import, Data Loader operation, or external mutation. |

## Refusal Rules

| Situation | What Must Not Happen |
| --- | --- |
| A request is redirected | Except for the declared read-only environment-release preflight, do not execute the legacy CSV export/import workflow, Data Loader, Fusion API, browser, or another external integration from this task. |
| A request is redirected | Do not directly load or execute the Payroll Components SKILL.md and do not encode a transition to a Payroll Components task node. |
| A request is redirected | Do not reuse legacy artifacts, approvals, identifiers, assumptions, task-node state, retry state, or an uncertain prior outcome. |
| A request is redirected | Do not claim that Payroll Components provides one-to-one feature parity with Component Group Rules. |
| A request is redirected | Do not redirect back to Component Group Rules after the fresh Payroll Components run begins. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CGR.RELEASE_BLOCKED | terminal | 14 | terminal | none | none | stop | Release eligibility failed; disclose unavailable with detected and required versions for a lower release, or blocked with the actual failure class for missing, invalid, or failed verification; no task-specific operation is authorized |
| CGR.REDIRECTED | terminal | 4 | terminal | none | CGR.REDIRECT | stop | Always |
