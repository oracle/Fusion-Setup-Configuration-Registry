# Manage Payables Profile Options Error Handling

Return useful diagnostics from the unchanged core provider. A validated handoff does not authorize a write or establish that Fusion has persisted the intended result.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) and its [reference](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md) own approval and error handling.

## Error Situations

| Situation | What Should Happen |
|---|---|
| An applicable required input is missing, or the intended action is genuinely ambiguous | Return input_validation with the exact missing input or ambiguity. Definition and effective-session reads need no configured level or scope. An omitted create/update choice for a value-setting request is resolved through the scoped read. |
| Core cannot resolve the exact definition, applicable user GUID or scoped identity | Return the resolver diagnostic; do not manufacture an identity or select another scope. |
| Scoped child record already exists for create-only | Report the existing exact record and stop before handoff; preserve create-only intent without selecting update or create-or-update. |
| Scoped child record is absent | Before handoff, preserve absence as valid evidence for create, explicit User create-or-update, or view; update-only and delete require an existing exact record. After an approved delete, absence verifies the same exact identity. |
| Requested write level is disabled or non-updatable, access is denied, or the provider rejects the value | Report the core capability, access or validation result and its correction path. |
| Core write approval is missing or the intended effect changes | Let the core skill obtain its existing exact approval before mutation; do not add another approval flow. |
| A configured-value mutation is ready for Core handoff | Require the existing explicit-token execution mode described in the [Core write handoff](../SKILL.md#core-write-handoff). If that mode cannot be selected, return input_validation and stop before submission; no mutation token is needed for preparation or reads. |
| BOSS reference routing is selected for a profile request | Return input_validation before authentication or submission; retain the standard Fusion profile workflow and actor gate |
| A submitted mutation returns 401 or 403 | Preserve Core's error without refreshing and replaying the mutation. Re-establish authentication or access through Core, then read the configured scope before preparing any later approved attempt. |
| Core operation fails or has an uncertain result | Preserve the returned status and diagnostics and follow the unchanged core error contract; use a configured-state read to establish saved state before any later explicitly requested attempt. |
| Core reports write success | Verify the same configured scope before reporting a saved value or deleted record; report effective-session evidence separately. |
| The requested read completes | Return the definition, configured assignment or authenticated-session observation requested; a read does not require a mutation approval. |
| Preparation completes | Return the selected operation, current state and proposed effect; stop before mutation. |
| A write succeeds but its verification read fails | Preserve the write result and disclose unresolved verification. Do not report verified saved state or replay the write. |

## Error Classifications

Preserve Core's failure_class unchanged. Use the canonical identifiers below
for task-owned diagnostics; display wording must not replace the stored code.

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required request shape or exact input is missing or invalid | Correct the input and rerun task validation. |
| catalog_or_metadata_mismatch | The supplied task, selected Financials / Payables context or required service metadata is inconsistent | Resolve the exact task or metadata identity. |
| auth_expired_or_invalid | Core reports invalid or expired authentication | Re-establish authentication through Core; do not replay a submitted mutation. |
| authorization_or_privilege | Core establishes missing required access or a privilege failure | Follow Core's privilege correction path; do not treat token refresh as proof of permission. |
| transport_or_environment | Core cannot obtain a reliable result from the selected target | Preserve diagnostics and follow the core recovery contract. |
| fusion_api_error | Core returns a rejected resource, scope, value or operation | Retain the HTTP status, sanitized response and ECID when available; correct the provider-reported issue. |
| artifact_persistence | A required durable result or diagnostic cannot be saved | Preserve any known operation outcome, report the destination failure and retry persistence without replaying the mutation. |
| approval_blocker | Core mutation approval is missing or no longer matches the intended target and effect | Return to the existing core preview and approval step. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Core write preview | Target environment, task, exact profile code, level, resolved scope, current configured state, selected operation with its state evidence, proposed effect and relevant level flags. |
| Core operation result | Requested operation, exact target, preparation/read/write stage, safe HTTP summary and ECID or request identifier when returned. |
| Saved-state verification | Exact configured scope and verification result; distinguish this evidence from any effective-session observation. |
| Failure | Failure class, stage, sanitized provider diagnostic and the next action prescribed by core. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Existing core write approval is absent or stale | Do not release a mutation outside the core approval workflow. |
| A definition or capability-flag change is requested | Do not turn configured-value maintenance into definition creation, deletion or flag editing. |
| Core reports an error | Do not substitute a task-local client or browser edit to bypass the provider result. |
| Effective-value resource identity is supplied for a configured write | Apply core's resource identity separation; return to the requested configured scope. |
| Sensitive authentication or value data is present | Do not print or persist credentials, tokens, Authorization headers or sensitive values in diagnostics. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPO.HANDOFF_GATE | decision | 8 | execution_gate | ready->PPO.READY;blocked->PPO.ERROR | PPO.DESIGN_GATE | stop | Validate the exact request context and declared core executor; require Core explicit-token mode for mutations; mutation approval remains owned by core |
| PPO.READY | terminal | 9 | terminal | none | PPO.HANDOFF_GATE | continue | The request is validated for core handoff; no write is authorized or reported as saved by this terminal |
| PPO.ERROR | step | 10 | error_handler | handled->PPO.FAILED | none | continue | Any task validation, resolver, dependency, design or handoff failure |
| PPO.FAILED | terminal | 11 | terminal | none | PPO.ERROR | continue | The direct request has unresolved validation or handoff issues |
