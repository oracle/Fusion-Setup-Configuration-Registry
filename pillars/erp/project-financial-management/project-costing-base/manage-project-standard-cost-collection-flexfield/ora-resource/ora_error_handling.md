# Standard Cost Collection Flexfield Outcomes and Recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Reference missing or ambiguous | Proposed FSCR message: The context, segment or value set could not be resolved uniquely. Correct the exact identity or obtain complete lookup evidence; do not guess. |
| Invalid default or dependency order | Proposed FSCR message: The requested default or referenced segment is incompatible. Correct the default, compatible value set or earlier controlling segment, then revalidate. |
| Required field is blank or native deletion is requested | Proposed FSCR message: A blank requests null, or the requested removal is unsupported by this route. Supply required values; omit unchanged non-key columns. Do not invent a delete flag or infer removal from absent rows. |
| Import completed but deployment failed | Configuration processing completed but target API deployment is not verified. Preserve both results; resolve deployment before reporting setup/deployment success. Additional transaction persistence remains a distinct stage. |
| Accepted deployment says DEPLOYING, then status reports no submitted job | Preserve the original returned job key. Classify that lookup as UNKNOWN, not proven metadata deployment failure. Reconcile only through the existing common DFF REST Deployment and Status workflow. This pillar provides no cookie/session transport fix; if the owning core route cannot resolve the job, record the shared-service limitation and leave deployment completion unverified. Never replay the POST to make a pollable job. Independent saved-state/UI comparison may establish narrower results, but cannot be represented as a successful matching-job API receipt. |
| Timeout, partial result or unknown process outcome | Proposed FSCR message: Processing outcome requires reconciliation. Retrieve the same process status and logs, compare target state, and prepare only the remaining approved changes. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required identity/evidence, runtime approval or route-impact precondition is unresolved | State exact missing field or evidence; status blocked; do not execute |
| UNSUPPORTED | Registration creation, storage creation, EFF design, transaction data, deletion via omitted rows, direct config REST or publishing is requested | Return owning task or separately reviewed route; do not substitute |
| FAILED | Validation, reference, auth/authz, transport, Fusion process, persistence or independent comparison fails | Retain sanitized diagnostics and external IDs; reconcile affected state |
| ALL_GOOD | Selected read-only or setup stages passed their applicable gates | Report exactly which stages completed; configuration/deployment success requires their receipts and readback, not a local plan |
| Unknown/incomplete | Submission result or durable receipt is lost, deployment not verified, or a partial commit occurred | Reconcile the same identifier and exact business state before any new approval or submission |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Route selection | FSM automatic redeployment impact is separately disclosed; targeted API deploy is selected under its normal approval. Report actual submitted state, never blanket no-write or full-scope claims |
| Concrete preview | Exact target/context, supplied/defaulted/cleared/preserved fields, reference evidence, immutable checksum and operation. Include FSM impact disclosure only when import is selected; changed scope invalidates approval |
| Timeout or partial failure | Environment, task, process/request identifier, last status, elapsed wait, completed/uncertain effects and safe same-process next check |
| Sensitive evidence | Use shared redaction and artifact policy; no credentials, tokens, private source or real fixture data in public skill outputs |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Configuration requested | Use the selected controlled FSM/API route; no direct config CRUD, guessed ESS/HDL/FBDI, browser writes or readiness override |
| Import or deployment status says complete | Do not infer exact configured values or verified deployment; examine persisted state for every affected identity |
| Partial error or race | Do not claim atomic rollback, replay automatically or recreate an object from export absence |
| Source or test evidence is incomplete | Do not claim generic applcore validators were or proposed scenarios passed live testing |

## Configuration Completion Evidence

| Success Condition | Required Evidence |
|---|---|
| Template acquisition | Completed export and verified native members/headers; this proves the template contract, not a successful import. |
| Configuration change | Exact flexfield, context and segment have all approved values; untouched values are preserved and no unintended sibling context changed. |
| Deployment | Confirmed exact-target API returns DEPLOYED with diagnostics and no failure; configuration/preservation independently read back. Transaction behavior is an additional test requiring a declared adapter. |
| Repeat request | Verified matching state and no additional submission. |

## Controlled Test Task Nodes

### Preparation and Completion Gates

| Gate and phase | Required evidence | Declared outcome and boundary |
|---|---|---|
| SCCF.TEST_GATE, pre-import FSM preparation | Applicable input, baseline, default, dependency and design checks passed; exact immutable native package and target/task binding; planned targeted API endpoint/payload; concrete FSM automatic-impact disclosure; plan for same-process import status, target API deployment and independent requested/preserved-state readback | prepared to SCCF.DONE_PREPARED. Owning Data Loader preview/approval, FSM-impact acceptance, upload/import, separate API approval, deployment and final readback remain pending. No future receipt or approval is asserted. Missing applicable preparation facts returns incomplete. |
| SCCF.TEST_GATE, targeted API execution or continuation after FSM import | Current exact API preview/approval and configured-target evidence: either independently verified already-configured state for API-only work or the documented terminal successful-import handoff bound to the validated immutable archive. A selected FSM import must already have its owning approval/impact acceptance and successful receipt; no second import is authorized | approved to SCCF.TEST_VERIFY under the existing documented API executor. Missing required current approval, failed/uncertain import or changed target/artifact returns incomplete. Never substitute the preparation outcome for approval. |
| SCCF.TEST_VERIFY, completed-operation evaluation only | Actual same-operation receipts for every selected submission, exact-target API DEPLOYED without failure diagnostics, independent saved-state comparison of requested/derived fields and preserved business projection; report unresolved FSM automatic impact and additional runtime limits separately | verified to SCCF.DONE_TEST. Missing or mismatched receipts, failed/unknown deployment or incomplete saved-state/preservation evidence returns incomplete. This node is not evaluated as passed during pre-import Task Hook validation. |

The phase is determined by the owning workflow stage, not invented customer
input. Resume the same validated operation after the preparation handoff:
retain its completed prerequisite evidence and fingerprint, recheck current
target/artifact binding and stage-specific approval, and stop on material drift.
Prepared validation does not certify configured state or authorize a write.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCCF.TEST_GATE | decision | 6 | execution_gate | prepared->SCCF.DONE_PREPARED;approved->SCCF.TEST_VERIFY;incomplete->SCCF.ISSUES | SCCF.DESIGN | stop | Apply Preparation and Completion Gates for the actual phase: prepared means FSM preview eligibility only; approved requires actual current targeted API approval and configured-target handoff |
| SCCF.TEST_VERIFY | decision | 7 | execution_gate | verified->SCCF.DONE_TEST;incomplete->SCCF.ISSUES | SCCF.TEST_GATE | stop | Completed-operation evaluation only: require actual selected-operation receipts, exact target configuration/preservation readback and API DEPLOYED; never pass future verification during preparation |
| SCCF.DONE_TEST | terminal | 14 | terminal | none | SCCF.TEST_VERIFY | stop | Return verified controlled test stages, actual side effects and remaining impact/runtime evidence; never imply full production readiness |
| SCCF.DONE_PREPARED | terminal | 15 | terminal | none | SCCF.TEST_GATE | stop | Return PREPARED for owning Data Loader preview only, configuration_submitted=false and deployment_submitted=false; all owning approvals, submissions and final verification remain pending |

## Inspection and General Hold Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCCF.READ_GATE | decision | 8 | execution_gate | verified->SCCF.DONE_READ;incomplete->SCCF.ISSUES | SCCF.DESIGN | stop | Accept only complete declared read-only evidence; no mutation performed or inferred |
| SCCF.HOLD_GATE | step | 9 | execution_gate | held->SCCF.DONE_HELD | SCCF.DESIGN | stop | Return unresolved deployment-impact or missing-adapter limitation for operations outside the controlled test contract |
| SCCF.ISSUES | step | 10 | error_handler | diagnosed->SCCF.DONE_ISSUES | none | stop | Classify missing inputs/references, invalid requests and incomplete/failed evidence; no blind retry |
| SCCF.DONE_READ | terminal | 11 | terminal | none | SCCF.READ_GATE | stop | ALL_GOOD for verified read-only inspection or planning only; never configuration success |
| SCCF.DONE_HELD | terminal | 12 | terminal | none | SCCF.HOLD_GATE | stop | MISSING with status blocked, exact route precondition and configuration_submitted=false |
| SCCF.DONE_ISSUES | terminal | 13 | terminal | none | SCCF.ISSUES | stop | Return MISSING, UNSUPPORTED or FAILED as classified; preserve a safe resume stage |
