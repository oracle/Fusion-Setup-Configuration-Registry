# Execution Contract

## Runtime Sources

| Source | Purpose |
|---|---|
| Shared FDOS FSM export/import and validation skills | Supported package operations |
| Core FSM REST client and OAuth skill | Approved shared primitives only |

## Execution Contract

| Situation | What Happens |
|---|---|
| Direct REST write contract unavailable | Mark TBD; do not invent endpoint, payload, or UI-label code |
| Live import | Require preview, read-only discovery, readiness record, and explicit approval |
| Successful UPDATE_SHORTHAND_FLAG | Verify the desired saved flag and business preservation before the deployment request, then perform core KFF deployment and verify its status; no post-deployment saved-state export is required |

## Post-update KFF deployment

This is the enclosing post-load workflow. It does not add deployment, upload or other side effects to the pre-import Task Hook graph; READY_UPDATE continues to mean validation readiness only. Follow core/fusion-api/apps-common/key-flexfields/SKILL.md and its references/key-flexfields.md for transport, approval, status and failure handling.

| Stage | Required action and result |
|---|---|
| Qualify | Require a successful flag-changing Data Loader request with dataSetErrors and FSM ProcessLog checked, followed by a fresh independently verified desired flag and unchanged exported business data. Do not deploy after failed/incomplete imports or no-op requests. |
| Resolve identity and scope | Use the exact parent KeyFlexfieldCode and ApplicationId from the validated baseline, not the instance number. For accounting GL#/101, the deployment covers the whole GL# flexfield, potentially other configured instances. Confirm the target environment and privileges through the owning core workflow. |
| Preflight status | Invoke get_shorthand_kff_deployment_state through the declared core client. Retain the complete preflight response and local observation time, including returned job/status fields, timeTaken and server timestamps when present. Reconcile an existing active/error/ambiguous deployment; do not race or replace it. An older DEPLOYED result does not prove this new update was deployed. |
| Prepare and approve | Present the exact target endpoint and immutable JSON payload and obtain the approval required by the core workflow. Honor an explicit standing auto-approval for this active scope. The standard route is POST /fscmUI/applcoreApi/latest/flexfields/metadata/deploy/{application_id}/KFF/{url_encoded_flexfield_code}, with forceDeployment set to string false unless the user separately authorizes a different supported value. Encode GL# as GL%23. |
| Submit once | Delegate the approved POST to core.fusion-api.rest-api-client; record the local request time, exact payload and attempt/response, including jobId, jobStatus, deploymentStatus, validationStatus, validationReport, deploymentErrorMessage and returned links when present. Never blind-retry a POST or silently change forceDeployment. |
| Verify deployment | Use get_shorthand_kff_deployment_state with the same environment/application/KFF. Require DEPLOYED evidence attributable to this accepted submission using the correlation rules below. A reused jobId or stale DEPLOYED response alone is insufficient. When monitoring is authorized, follow the owning core contract: 10-second interval, 300-second maximum window; stop successfully only on attributable DEPLOYED and stop the window on any terminal error. Preserve ambiguous/stale responses without marking completion. A timeout requires a continuation under that contract; explicit user continuous-monitoring authorization may cover further bounded windows of the same deployment. |
| Saved-state timing | Desired flag and exported business preservation must already be verified before the deployment request, as required by Qualify. For the final Y leg, original-Y versus saved-Y preservation must also pass before the POST. After deployment, monitor deployment status only; do not dispatch a post-deployment flag/business verification export by default. |
| Complete and sequence | Pre-deployment saved_flag_verified=true plus deployment_verified=true completes a leg. Complete the N deployment before preparing Y. A round trip additionally requires original-Y versus saved-Y preservation verified before final deployment. No post-deployment saved-state export is a completion gate. |

### Correlate deployment evidence with the current submission

The service can reuse a jobId such as GL#_101_KFF across deployments. Matching that value, fetching a response after the POST, or seeing DEPLOYED does not by itself distinguish the current job from a cached prior result. Compare the retained preflight, accepted submission and subsequent status evidence. Use a distinct run identifier or server submission/completion timestamp tied to the current request when returned; otherwise retain coherent progress and completion evidence that distinguishes this accepted deployment from the prior snapshot. In the recorded test, a changed timeTaken corroborated completion, but a duration difference is neither a universal requirement nor sufficient proof by itself.

If available fields cannot distinguish the current deployment, or responses conflict with its progress, retain the last verified saved flag and mark deployment_verified=false. Stop or continue read-only reconciliation only under the owning core status/continuation contract. Do not infer success, resubmit POST, change forceDeployment, invent timestamps, or run a post-deployment flag/business export to replace missing deployment evidence.

Oracle's 26D [Considerations for Managing Flexfields](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/considerations-for-managing-flexfields.html) states that deployment makes the latest configured definition available. Rechecked 16 December 2026; the corresponding 27A page was unavailable. This source supports the lifecycle requirement; the selected core skill owns the environment-verified REST contract. This task does not invent another deployment API.
