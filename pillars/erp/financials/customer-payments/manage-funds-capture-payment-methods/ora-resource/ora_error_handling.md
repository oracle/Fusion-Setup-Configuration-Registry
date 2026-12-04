# Funds capture payment method error handling

Source authority: reviewed exact-task FSM metadata, ADF service/EO contracts and Oracle documentation identified below. Validation of supplied values and package structure uses those explicit contracts. Live values require the named read-only resolver; cached examples are not target authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_GATE | step | 60 | execution_gate | passed->FCPM_READY;failed->FCPM_STOP | FCPM_DESIGN | stop | Selected task request; apply only the conditional source rows relevant to the request |

## Task failure terminal

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_READY | terminal | 70 | terminal | none | FCPM_GATE | stop | Return accumulated task-rule results to Run Book; no mutation |
| FCPM_STOP | terminal | 90 | terminal | none | none | stop | Any failed task gate; report exact failure and safe next action |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Readiness passed | Return task validation results to Run Book. Data Loader owns package processing, immutable preview, approval, one submission and status. This gate does not submit. |
| Overlength string | Report affected field, actual length, maximum and unit from input rules; request corrected business text. Never truncate or hash silently. |
| Missing or duplicate identity | Stop before candidate generation and request exact key; FND_CMN_RCRD_VAL is source-indicated uniqueness validation, not an observed live diagnostic. |
| Invalid date range | Explain StartDate must not exceed EndDate; FND_CMN_TO_ERLY_EQ_FRM_DATE is source evidence. |
| FSM processingError or job failure | Preserve sanitized process diagnostics and attempt identity. No automatic retry. Correct a new candidate only through the active central workflow. |
| Timeout or uncertain result | Retain original initiation identity; use authorized status/reconciliation before any new submission. |
| Verification mismatch | Report expected/actual target and preserved non-target differences. Successful initiation or process status alone is not business completion. |
| Reverse update | Build from validated before/after exports and exact changed fields; use current preview/approval. Do not claim rollback of a create without a qualified removal path. |
| Run Book sync failure after Fusion success | Keep Fusion outcome and project synchronization separate; retain successful attempt and report recovery; do not replay import. |


Source: SRC-CODE-01/04/05 and active core.runbook/core.data-loader contracts. Classify input, catalog, auth/authz, transport, Fusion API, timeout, process failure, artifact persistence and approval errors separately. Never expose tokens or credentials.
