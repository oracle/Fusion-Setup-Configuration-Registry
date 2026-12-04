# Reference Lookups

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_process_context | Always | Task code, target and selected workflow context | Require PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS and exactly one authorized target; verify the payload host matches it | VerifiedTask, VerifiedTarget | Reject conflicting identity or target; unavailable is not absent |
| verify_request_preview | After local payload construction | Payload file, local validation output, target and distinct durable output path | Require a locally validated preview with valid=true and network_call_made=false, exact fixed job and argument shape, retained payload_sha256, no unapproved selectors and a writable task-local receipt destination | PreviewPath, PayloadSha256, ReceiptPath | Hold local mismatch before a business call; do not silently substitute an adapter |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_expenditure_organization | Submit with organization name or ID | Supplied OrganizationName or OrganizationId and target-bound active workflow REST preflight evidence | GET /fscmRestApi/resources/11.13.18.05/projectClassifiedOrganizationsLOV through core.fusion-api.rest-api-client | OrganizationId, OrganizationName, OrganizationClassificationId, ClassificationCode, Status | Use the task adapter's resolve command to call the supported REST CLI. Query ClassificationCode='PA_EXPENDITURE_ORG' and Status='A', optionally filter the canonical numeric ID, and match the exact supplied name locally; follow all pages and retain only exact matches. Deduplicate classification rows by organization identity. Require exactly one distinct OrganizationId/name pair and verify both supplied fields when present. | OrganizationId, OrganizationName, ClassificationEvidence | Zero distinct identities means missing; multiple identities mean ambiguous. Failed/incomplete reads do not mean absent. Never use BusinessUnitId, OrganizationClassificationId or PA_PROJECT_ORG as the process OrganizationId. |
| track_process_request | Resume or post-submit tracking | Captured requestId, expected fixed job and target | GET /ess/rest/scheduler/v1/requests/{requestId}, only through core.fusion-api.ess-job-submitter | requestId, jobDefinitionId, state, processPhase, cause, completion time, errors and ECID when available | Require exact request/job identity; persist each status result. This resolver cannot submit. | RequestIdentity, StatusReceipt, LatestState | Reject missing/mismatched identity or failed response; timeout is pending, never a new-submit instruction |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| ADF REST request preflight | Apply the enclosing SKILL.md Organization lookup REST preflight policy: applicable selected Core client policy, compatible explicit run selection, then reviewed task fallback 9. This is the task-local version-selection exception to the offering preflight; its remaining request checks apply. No user version question is needed when the policy or fallback resolves the selection. |
| Organization lookup version evidence | The owning workflow prepares --rest-preflight-file inside selected project artifacts with matching environment/restBaseUrl, the selected positive rest_framework_version and evidence_reference naming the selection source and actual contract, run instruction or task fallback documentation. A missing Core default alone does not block preparation. The adapter requires valid evidence and forwards the exact value using the supported Core REST --header REST-Framework-Version option on every page. Retain the version and evidence in the identity result. Stop on missing/malformed evidence or a specific applicable policy or established target conflict; never silently downgrade. |
| ESS status requests | Follow the Scheduler service contract through Core ESS. ADF REST framework-version headers do not apply. |

## Expenditure organization identity

The customer supplies an expenditure organization name or ID, not a Business Unit. Resolve an omitted ID from the exact name using the public lookup above. Do not require the customer to discover both values. Require current active classification and compare supplied values without silently replacing a conflict. Use the task's resolve command, which delegates GETs to the Core REST CLI. When a name is supplied, add an exact OrganizationName equality filter on every page, quoting it as a string literal and doubling embedded apostrophes. Retain the active expenditure classification filters and the optional numeric ID filter. The Core client owns URL encoding. Recheck the exact supplied name locally before accepting an identity. A synthetic name lookup is:

```bash
python3 -B pillars/erp/project-financial-management/burdening/submit-process-to-build-new-organization-burden-multipliers/scripts/run_approved_process.py resolve \
  --organization-name "Example New Child Organization" \
  --project-id <selected-project-id> --properties <selected-properties> \
  --rest-preflight-file <project-artifacts>/rest-preflight.json \
  --output <project-artifacts>/organization-identity.json
```

Continue pagination if `hasMore=true`. Only the resolved OrganizationId and exact OrganizationName become the two ESS arguments. This lookup does not prove membership in a compiled burden schedule hierarchy or absence of existing compiled sets. A newly classified organization can appear here while remaining ineligible for the burden process; disclose that limitation. The owning workflow invokes resolve before preparing the payload; submit does not repeat the lookup. Read-only calls use --no-open-browser; if authentication is unavailable, hand off to Core authentication under the active workflow.

Lookup failures return the stage and sanitized diagnostic described in
ora_error_handling.md. A failed lookup never establishes absence or grants
permission to retry. A persisted failure occupies its output path; use a new
path only when a later attempt is independently permitted by the active workflow.

For the published lookup contract, see [Oracle classified organization REST contract](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectclassifiedorganizationslov-get.html).

## Optional independent business evidence

Independent before/after business evidence may be supplied separately and is
not a condition of identity resolution, preview or submission. No automatic
report installation or SOAP report reader is selected by this workflow.
Missing verification profiles must not block submission. Report scheduler
success separately from any multiplier assertions and disclose evidence coverage.

## Retained ESS logs and output

Use core.fusion-api.rest-api-client with the configured target, explicit token cache and `--no-open-browser` to GET `/fscmRestApi/resources/11.13.18.05/erpintegrations`. Query `finder=ESSExecutionDetailsRF;requestId={requestId}` for execution details. For existing retained files use `finder=ESSJobExecutionDetailsRF;requestId={requestId},fileType=LOG`, then `fileType=OUT` for output. These are read-only retrievals; never rerun a report or process to obtain diagnostics.

Require HTTP success and the captured request identity (`ReqstId`) before using the response. For `downloadESSJobExecutionDetails`, decode `DocumentContent` as base64 ZIP, validate archive integrity, reject absolute paths, traversal and excessive decompressed sizes, and retain safe members under the active task artifact directory. Do not print base64 payloads. A valid empty ZIP means no retained files were returned; record that coverage limit without inferring success or absence of errors. Inspect returned logs/XML for arguments, no-work and errors, and keep scheduler status separate from independent business-effect verification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BNM.REFERENCES | step | 4 | reference_lookup | passed->BNM.DESIGN;failure->BNM.ISSUES | BNM.DEPENDENCIES | stop | For submit resolve the active expenditure organization using resolve_expenditure_organization; resume uses the accepted receipt and does not perform a new organization lookup |
