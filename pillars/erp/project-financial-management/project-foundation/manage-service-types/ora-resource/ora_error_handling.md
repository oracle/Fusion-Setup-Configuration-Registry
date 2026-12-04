# Service Types Gate and Errors

## Native FSM gate

FSM_READY authorizes only the owning Loader validation/preview step. Follow
its installed documented validation and immutable approval workflow, with no
alternate importer, task-owned approval file or auto-retry. Report terminal import/row results,
independent saved export and UI readback separately. A schema mismatch is
catalog_mismatch; incomplete provenance/current references block dependencies;
unexpected saved values are verification failures. Unknown submission outcome
requires read-only reconciliation, never another import. Preserve partial
successes and unrelated baseline records. Record blank versus N distinctly.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.ROUTE | decision | 1 | execution_gate | rest->PJFST.VALIDATE;fsm->PJFST.FSM_VALIDATE;unsupported->PJFST.UNSUPPORTED | none | stop | Select FSM for create/update and read-only Apps Common for review; explicit REST mutation is unsupported |
| PJFST.FSM_READY | terminal | 5 | terminal | none | PJFST.FSM_MAPPING | stop | Native eligible for Data Loader preview; no success claim |

The tables below support read-only review and local comparison. REST mutation
is retired; an explicit REST write request is unsupported, never permission to
silently switch to native import. Native writes use the FSM branch only.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing or invalid input | Report exact missing business value; no lookup/write past failed input |
| Wrong parent, failed access, failed or incomplete pagination | Stop; do not infer absence or switch to import/browser |
| Existing conflicting value | Report differences; no automatic upsert or update |
| Fusion rejects DisplaySequence | Classify fusion_api; show the safe field-validation message and stop remaining creates. Do not drop or change the value or retry automatically; a corrected value requires revalidation and fresh approval |
| No-op or review only | Return current evidence without mutation approval |
| Approval absent, refused, ambiguous or stale | No write; any changed preview requires fresh explicit approval |
| POST failed or timed out | Stop remaining rows; do not replay. Read to reconcile exact state once; retain unknown outcome if evidence remains insufficient |
| Verification mismatch | Report discrepancy and stop; no compensating update or delete |
| Batch partial success | Report each verified success, failure, unknown and unattempted row; never claim atomicity |
| Unsupported request | Explain create/review boundary; no workaround through another endpoint, Data Loader or UI |
| Evidence cannot be persisted | Stop before write and report artifact_persistence |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required fields or supplied field syntax fail | Correct and revalidate |
| catalog_mismatch | Task/context/parent differs | Correct selection; never silently substitute |
| auth/authz | Owning client cannot authenticate or authorize | Follow core bounded read recovery; stop mutations |
| transport/environment | Connectivity or wrong target | Preserve sanitized evidence and restore target |
| fusion_api | Fusion rejects a request | Report safe diagnostic; no automatic mutation retry |
| process_timeout | Client request exceeds owning timeout | Reconcile by read; report elapsed wait and status |
| artifact_persistence | Required preview/audit unavailable | Repair local persistence before execution |
| approval_blocker | No valid approval for current preview | Show business preview and await explicit decision |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Customer preview | Environment, operation in business words, exact code/meaning, proposed optional values, effective dates, defaults and no-op rows; existing data will not be changed |
| Internal execution record | Task, node path, per-code classification, target, method, endpoint, exact payload fingerprint, approval reference and independent verification evidence |
| Customer result | Actual verified outcome per code and actionable blockers; no raw endpoints, methods, JSON, checksums or internal node IDs by default |
| Technical detail requested | Show sanitized operation detail on request; never credentials, tokens or headers |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Not approved | No POST |
| Existing row | No PATCH, PUT, DELETE, upsert or mutation of seeded values |
| Unsupported optional field | Do not silently omit it and execute the rest |
| Uncertain write | No blind replay, compensation or success claim |
| Secrets | No credentials, bearer tokens, authorization headers, client secrets or token-cache contents in logs |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFST.GATE | decision | 70 | execution_gate | create_ready->PJFST.CREATE_READY;review_complete->PJFST.REVIEW_COMPLETE;no_op->PJFST.NO_OP;issues->PJFST.ISSUES | PJFST.DESIGN | stop | Create_ready when at least one absent eligible code and no blockers; no_op when every requested create already matches; review_complete for review |
| PJFST.CREATE_READY | terminal | 80 | terminal | none | PJFST.GATE | stop | Local comparison ready only; REST mutation is retired, not approved or executed; a separately selected native write must pass its own FSM rules and owning Data Loader approval |
| PJFST.REVIEW_COMPLETE | terminal | 81 | terminal | none | PJFST.GATE | stop | Requested read completed, including verified not-found |
| PJFST.NO_OP | terminal | 82 | terminal | none | PJFST.GATE | stop | All requested create values already match; no write or approval needed |
| PJFST.ISSUES | terminal | 90 | terminal | none | none | stop | Missing input/evidence, conflicting existing code, optional-policy hold or approval issue; no write |
| PJFST.FAILED | terminal | 91 | terminal | none | none | stop | Failed or incomplete live read; no eligible preview |
| PJFST.UNSUPPORTED | terminal | 92 | terminal | none | none | stop | Operation outside create/review; no alternate execution route |
