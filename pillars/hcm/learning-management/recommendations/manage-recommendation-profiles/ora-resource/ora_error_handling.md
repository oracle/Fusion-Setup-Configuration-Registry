# Execution gate and failure treatment

REC-GATE returns validated task findings to Core; it is not load approval.
Core captures the sample, presents its final preview and waits for a subsequent
affirmative. Source or target changes require a new session and preview. Missing
or failed rule results cannot be labeled passed. Keep technical task validation
findings inside Core's full preview while preserving its user-facing format.
For administrator creation, preserve the
[access assessment limitation](../references/create-access-policy.md#core-preview-and-execution)
in the dependency resource's warning issues. It requires no additional approval.

REC-ERROR reports the failed node and corrective action, classified as input,
metadata, authorization, environment, Fusion API or approval blocker. Stop;
never retry writes or route around a missing provider. After a load request,
reconcile confirmed IDs and errors before another submission. A loader success,
a REST success and a processing success are separate outcomes. An unavailable
standalone privilege reader alone is not a creation failure under the creation
access policy. Distinguish an actual authorization denial from failed or missing
required observations; neither may be silently passed or relabeled as the other.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REC-GATE | step | 50 | execution_gate | passed->REC-DONE;failed->REC-ERROR | REC-DESIGN | stop | All task checks passed
| REC-DONE | terminal | 55 | terminal | none | REC-GATE | stop | Validated for Core preview, not approved |
| REC-ERROR | terminal | 60 | terminal | none | none | stop | Any failed node |

## Work-ticket evidence at preview (40336477)

For ticket creation, the same in-memory `recommendation_external_inputs.Readiness`
instance must call `gate_rule(existing_gate_result)` before Core findings and
preview. Missing, altered, foreign, incomplete or expired input evidence blocks.
Keep every existing error/change and enforce the earliest validUntil locally
before projecting Core's public rule fields. Core retains approval/submission
expiry; no absolute post-preview evidence deadline is newly enforced. No seal,
payload or approval is reconstructed on resume; reacquire through the
[qualified reader](../references/work-ticket-input-readiness.md).
