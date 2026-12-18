# Manage Intercompany Exceptions Error Handling

Successful task-rule evaluation returns to the caller's preview. It is not import approval or proof of Fusion completion. Core Data Loader owns the live session and approval transition.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing, ambiguous or invalid input | Stop before mutation with row and field diagnostics; request only the missing correction |
| Unsupported original-task package | Report the transport mapping mismatch and return to the declared association export stage; do not rename its metadata |
| Legal entity not found | Block the affected row and the unsplit batch; prerequisite setup belongs to its owning task |
| Stale, changed or wrong-environment source | Recapture and revalidate through the caller; no approval transfer to different bytes or rows |
| Data Loader cannot bind business task separately from native transport | Record the task codes, client stage and actual diagnostic; stop. Do not switch to direct import, UI or DB |
| Incomplete or ambiguous submission | Retain external IDs and status; no blind resubmission |
| Failed or warning-bearing Fusion result | Retrieve available process logs through the selected core service, preserve partial success and errors; do not mark the whole setup successful |
| Bounded status wait expires | Stop with environment, operation, business and transport task codes, external IDs, last status, elapsed wait and next-check path |
| Import success but readback differs | Record verification failure and actual row differences; do not repair automatically or claim completion |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing identities, invalid dates, duplicate conflicts or malformed native package | Correct input and rerun validation |
| catalog_or_metadata_mismatch | Unsupported flags, task/BO/context/header drift or missing native source authority | Preserve evidence; resolve mapping before retry |
| auth_expired_or_invalid | Cached credential rejected | Delegate one eligible refresh; user performs sign-in if needed |
| authorization_or_privilege | Missing setup/export/import permission or final authorization rejection | Correct target role/privilege; do not mask as not found |
| transport_or_environment | Network or wrong/unavailable target | Use bounded core read retry; preserve target identity |
| fusion_api_error | Fusion HTTP failure | Persist status, endpoint, sanitized body and ECID when supplied |
| process_timeout | Bounded wait ended | Preserve IDs and last status; next action is status check, not new submission |
| process_failed | Terminal failure, partial success or readback mismatch | Preserve successful units and errors array; inspect process log and selected rows |
| artifact_persistence | Source or diagnostic cannot be saved under project | Stop before losing evidence; repair project artifact path |
| approval_blocker | Required approval absent, captured source changed, or unsupported retry | Return to the owning preview/approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation return | Exact target; business task and native transport; canonical ordered pairs; dates/default business timezone; create/update/no-op classification; preserved fields and explicit end-date clears |
| Before core Data Loader approval | Bind captured native source, baseline provenance, row diff, rule results and any explicitly authorized exceptions to the full internal session preview. Display only the exact user-facing preview required by core.data-loader; do not replace or extend its approval UI. No hard-coded bypass, second approval envelope or pillar-owned upload |
| Completion | External identifiers, terminal counts and warnings, readback differences or exact no-op evidence, diagnostic/artifact locations; distinguish accepted submission from verified setup |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Package contents unverified or context unsupported | No live import, metadata relabeling or copied global baseline |
| End date omitted | Do not silently clear the existing date |
| Start date changed on an existing pair | Do not claim it will update through this importer |
| Execution client or route incomplete | No UI, direct REST mutation, SQL write or external workaround inside the skill |
| Login required | Do not collect, persist or expose passwords, tokens or private keys |
| Failed/unknown live operation | No automatic POST replay without idempotency or specific retry approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.GATE | decision | 60 | execution_gate | ready->RETURN_SUCCESS;blocked->ICEX.ISSUES | ICEX.DESIGN | stop | All applicable validation passed; return to caller preview, not execution |
| ICEX.ISSUES | step | 70 | error_handler | recorded->ICEX.BLOCKED | none | stop | A declared blocked transition was reached; preserve original evidence |
| ICEX.BLOCKED | terminal | 80 | terminal | none | ICEX.ISSUES | stop | Return unresolved issues without a live mutation |
| RETURN_SUCCESS | terminal | 90 | terminal | none | ICEX.GATE | stop | Return validated facts and proposed changes to the caller; this is not an import completion signal |
