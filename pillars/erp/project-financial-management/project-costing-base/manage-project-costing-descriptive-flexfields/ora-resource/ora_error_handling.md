# Costing Descriptive Flexfield Outcomes and Recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Required identity, value set or column cannot be verified | The named costing flexfield dependency could not be verified. Complete the exact read; distinguish missing, ambiguous and failed lookup; no guessed creation. |
| Assignment reads fail, conflict or expose unexpected protected PJC state | Retain all discovered occupied columns; invalidate stale scope confirmation, report the exact missing coverage and hold allocation. Do not reroute, omit protected/disabled rows, or manufacture an availability flag. |
| Invalid field or incompatible display/default | The named field fails its length, allowed-value or compatibility check. Correct the input and regenerate the preview; exact localized product errors remain to be reconciled. |
| Import failed or timed out | Import outcome is failed or unknown; retain the execution identifier and diagnostics. Read current operation and business state before proposing any retry. |
| DataLoader SUCCESS but native FSM warnings or missing saved changes | Review the same submission's native FSM status, warning/process log and object/row messages, including skipped rows and conflict rewrites. DataLoader transport/load success is not configuration success. Reconcile against a fresh completed saved-state export; record missing evidence as incomplete, and requested changes skipped or differing as failed. Do not retry automatically. |
| Import completed but deployment failed | Configuration import completed, but deployment is not verified. Inspect deployment and validation diagnostics; do not report overall success or repeat import blindly. |
| Service synchronization reports SKIPPED_SYNC because segment configuration is absent | Record synchronization skipped with its exact reason separately from configuration persistence and ADF deployment. A Description-only update can complete without customer segment synchronization. If service/API exposure of an actual configured segment was requested, retain that exposure as unresolved and investigate applicability; do not create a placeholder segment or mark ADF deployment failed solely from this message. |
| Partial application | Some changes may have been applied; remaining scope is unresolved. Preserve before/after evidence and execution details. Reconcile affected records and seek approval for a concrete correction package. |
| Import deployment impact cannot be enumerated | The package can trigger deployment beyond its rows and the available reads do not establish the complete affected set. Hold production/general automated import unless complete affected-set visibility or a supported bounded operation is established. A specifically approved nonproduction test may use the Controlled FSM/API Test Contract with explicit broader-impact uncertainty acceptance; this does not certify isolation. A standalone deployment API or smaller package is not an assumed substitute. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required identity/evidence, runtime approval or route-impact precondition is unresolved | State exact missing field or evidence; status blocked; do not execute |
| UNSUPPORTED | Registration creation, storage creation, EFF design, transaction data, deletion via omitted rows, direct config REST or publishing is requested | Return owning task or separately reviewed route; do not substitute |
| FAILED | Validation, reference, auth/authz, transport, Fusion process, persistence or independent comparison fails | Retain sanitized diagnostics and external IDs; reconcile affected state |
| ALL_GOOD | Complete read-only inspection or local planning passed every applicable gate | Return read-only outcome and configuration_submitted=false; never claim create/update/deploy success |
| Unknown/incomplete | Submission result or durable receipt is lost, deployment not verified, or a partial commit occurred | Reconcile the same identifier and exact business state before any new approval or submission |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Route hold | FSM import impact and the user-confirmed exact-target API contract are separate. Missing or ambiguous evidence holds the selected operation. UI is not selected. Report actual stage-specific effects |
| Future preview | Exact target, parent/branch, supplied/defaulted/cleared/preserved values, UI side effects, package hash and operation. API preview requires its confirmed exact application/code, verified configuration, privileges and immutable payload; general-import preview requires verified affected scope, while the controlled FSM exception instead requires its specific broader-impact uncertainty disclosure and acceptance. Changed scope invalidates approval |
| Timeout or partial failure | Environment, task, process/request identifier, last status, elapsed wait, completed/uncertain effects and safe same-process next check |
| Sensitive evidence | Use shared redaction and artifact policy; no credentials, tokens or real fixture data in public skill outputs |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Operation outside the selected contract | Do not bypass a held operation by guessed REST, ESS/HDL/FBDI, browser writes or readiness overrides; use the declared shared FSM/API routes when their gates pass |
| Import or deployment status says complete | Do not infer exact configured values or verified deployment. Verify requested/preserved configuration and the confirmed target deployment; broader FSM impact remains separate. For the controlled FSM exception retain broader impact Unverified and withhold overall end-to-end success |
| Partial error or race | Do not claim atomic rollback, replay automatically or recreate an object from export absence |
| Functional verification or testing is incomplete | Do not claim a proposed scenario passed live testing or that unavailable evidence was verified |

## Configuration Completion Evidence

| Success Condition | Required Evidence |
|---|---|
| Template acquisition succeeds | The task-specific ZIP downloaded and contains thirteen header-only CSV files plus native metadata. This criterion passed for research acquisition only. |
| Configuration import succeeds | Require the same submission's terminal native FSM result and reviewed warning/process log plus a fresh independently completed saved-state export with exact requested/preserved field comparison. Record every warning and its disposition; requested-row skips, unintended rewrites, unresolved warnings or mismatches prevent success. Missing native logs or export evidence is incomplete/blocked. DataLoader SUCCESS, zero failed objects or an initiation receipt alone is insufficient; do not infer child-row totals from top-level object counts. |
| Deployment succeeds | Read actual persisted deployed state and validation/deployment diagnostics for the exact parent after import. This proves deployment, not business-value persistence. Historical tests do not establish the current outcome. |
| Reporting requirement succeeds | When requested and supported, verify the analytics-extension stage and the exposed attribute. Not run. |
| Existing state is preserved | Compare all retained identities, fields and translations with the approved before-state. Not run. |

## Task Nodes

## Controlled FSM/API Test Contract

This is the exception to the general operation hold for a specifically approved
nonproduction test of a valid supported change on the exact resolved PJC task
owner. It is not a source-verified bounded deployment guarantee, and it does
not enable production execution. UI operations are not
part of this FSCR execution contract. The existing shared services are the executors.

For API-only deployment of already verified configuration, select the common
DFF deployment/status flow in steps 4-5 and verify the confirmed target. Use the
user-confirmed exact application/code contract and record
api_target_scope_source=user_confirmation; this is not independent source
verification or a live receipt. No complete environment/cross-enterprise
inventory, new FSM package, column allocation, value-set lookup or FSM impact
acceptance is required for API-only deployment. Known conflicts, failed reads,
unverified configured state, uncertain prior operations, missing privileges or
missing action-time approval still block that operation.

1. Resolve the requested supported change, exact registered PJC owner and
   applicable native branch. Apply all selected parent/context/discriminator,
   segment, label, validator, reference, default and dependency rules. Resolve
   only the native choices required by that change; new segment columns must
   be verified available and compatible. Preserve unrelated business rows and
   intentional omitted-column semantics. No customer label, length, column,
   value set or technical identifier is a fixed test default. Inspect the exact
   native archive locally without uploading. Missing task-specific semantics
   or a public owning execution contract blocks preparation/execution; private
   generic parser/serializer implementation inspection alone is not a runtime
   prerequisite and cannot replace archive or roundtrip checks.
2. Present the concrete immutable archive/checksum, target test environment,
   exact fields, intended deployment call and the known uncertainty: FSM can
   trigger deployment outside the package. This uncertainty applies to FSM
   automatic redeployment; the API retains its separate identity/state/privilege/approval checks. Leave the FSM
   deployment_scope_verified=false until independently established. FSM test execution
   requires explicit acceptance of that FSM uncertainty for the concrete test as
   well as Data Loader's normal checksum approval. A previous test receipt or
   authoring approval is not approval of this new archive. If approval is
   missing, stop at the prepared preview, not before preparing it.
3. Import once through core.data-loader FSM CSV Import with the exact task and
   positive Run Book sequence. Poll the same request to terminal status, retain
   native FSM result and warning/process logs. Review requested-row skips,
   conflict rewrites, object/row messages and every warning disposition;
   DataLoader SUCCESS alone cannot satisfy this gate. Independently acquire a
   fresh completed saved-state export and compare the requested changes and
   preserved baseline. Missing logs/export is incomplete; skipped or differing
   requested changes are failed, even if DataLoader reported success. FSM itself requests patch deployment: reconcile persisted status/date/error before selecting any further deployment. If the requested configuration is freshly verified deployed, do not automatically submit a second API deployment. Any additional API operation still requires its own confirmed exact target and bound preview/approval. Do not retry a failed or uncertain submission.
4. For approved API deployment of the verified imported configuration, use
   core.fusion-api.apps-common.descriptive-flexfields, REST Deployment and
   Status, through core.fusion-api.rest-api-client and the default Fusion scope:
   derive the endpoint and status path from the verified ApplicationId,
   DFF type and DescriptiveFlexfieldCode through that unchanged common workflow.
   Use only its supported payload and options; do not hardcode an example
   owner's identity. Present the exact resolved target/payload immediately
   before this separate write and use current bound approval. Do not deploy
   after a failed import or guess an ESS job. Record returned job/validation
   diagnostics and poll the same deployment request through the common status
   workflow at ten-second intervals for at most 300 seconds.
5. Reconcile existing deployment before any POST if its outcome is uncertain.
   A GET with jobId null and request-not-submitted after an accepted API POST is also not proof that the API failed to deploy. Preserve the status-tracking error and use the task-qualified Definition Read Procedure for the exact resolved owner without repeating the POST. Require fresh persisted DEPLOYED state, an advanced deployment date, no returned error, and independently matching requested/preserved configuration for the confirmed target. Apply only the existing shared 10-second/300-second read window; missing or conflicting evidence remains unresolved. A missing request is not proof that FSM failed
   to deploy. Record separate configuration, API deployment and impact statuses.
   Do not infer API failure from a scheduler helper's success=false when raw
   Fusion state is SUCCEEDED and the helper rejected a missing cause.
6. When a separate API deployment is selected, capture its diagnostics and independently verify the confirmed application/code target. Otherwise record that API branch Not Applicable with its reason; do not require the API contract checks, API approval or an extra POST for an FSM-only run. In either case verify the requested configuration and its actual persisted deployment state; exact-owner readback proves that owner only. Keep an unresolved preceding FSM import's impact separate from the API result. Fresh setup export verifies configuration,
   not transaction value persistence.

A later broader request, unexpected
target, conflict, error or partial result requires reconciliation and a new
concrete approval. Do not edit shared rule validation to erase original findings;
retain any validation/unsupported-operation hold rather than overriding it to
force this test through. Resolve a failing task contract within its owning
scope and obtain a new immutable execution preview when required. Never
default missing risk acceptance to approval.

## Controlled Test Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.TEST_GATE | decision | 7 | execution_gate | approved->CDFF.TEST_VERIFY;incomplete->CDFF.ISSUES | CDFF.DESIGN | stop | For a selected FSM import recheck native-template/composite-key order on the identical immutable ZIP before submission, then require its immutable package approval and disclosed broader-impact uncertainty acceptance; for selected API deployment require the user-confirmed exact application/code contract, verified configuration, effective privileges and concrete action-time approval; record each unselected branch Not Applicable with a reason |
| CDFF.TEST_VERIFY | decision | 8 | execution_gate | verified->CDFF.DONE_TEST;incomplete->CDFF.ISSUES | CDFF.TEST_GATE | stop | For a selected FSM import require reviewed native FSM result/warning logs and fresh completed saved-state export matching requested/preserved fields; DataLoader SUCCESS alone is insufficient. Verify actual persisted deployment state; verify the confirmed API target only when that operation was selected; retain unknown broader FSM impact Unverified and do not claim production isolation |
| CDFF.DONE_TEST | terminal | 15 | terminal | none | CDFF.TEST_VERIFY | stop | Return verified controlled test stages, actual side effects and remaining impact/runtime evidence; never imply full production readiness |

## Inspection and General Hold Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CDFF.READ_GATE | decision | 9 | execution_gate | verified->CDFF.DONE_READ;incomplete->CDFF.ISSUES | CDFF.DESIGN | stop | Accept only complete declared read-only evidence; no mutation performed or inferred |
| CDFF.HOLD_GATE | step | 10 | execution_gate | held->CDFF.DONE_HELD | CDFF.DESIGN | stop | Return the exact unresolved dependency or deployment-impact limitation for operations outside the controlled test contract; business acceptance remains a separate outcome |
| CDFF.ISSUES | step | 11 | error_handler | diagnosed->CDFF.DONE_ISSUES | none | stop | Classify missing inputs/references, invalid requests and incomplete/failed evidence; no blind retry |
| CDFF.DONE_READ | terminal | 12 | terminal | none | CDFF.READ_GATE | stop | ALL_GOOD for verified read-only inspection or planning only; never configuration success |
| CDFF.DONE_HELD | terminal | 13 | terminal | none | CDFF.HOLD_GATE | stop | MISSING with status blocked, exact route precondition and configuration_submitted=false |
| CDFF.DONE_ISSUES | terminal | 14 | terminal | none | CDFF.ISSUES | stop | Return MISSING, UNSUPPORTED or FAILED as classified; preserve a safe resume stage |

## Template Export Status Reconciliation

When a selected task-template export has completed but its helper reports
unknown status and exit 3, preserve that diagnostic and apply
find_costing_flexfield_template_result in ora_reference_lookups.md before
classifying template acquisition as unresolved. Its CDFF.BASELINE lookup owns
the request, identity checks and result qualification. A qualified receipt
allows only normal preparation to continue; retain every other applicable
prerequisite and the separate executor approval gates.

If the lookup is not applicable or does not resolve, retain the original
process, archive evidence and prescribed hold/next action. Do not create a
replacement export, override validation, certify the helper's unknown result
as success, or infer template completion from archive metadata alone.
