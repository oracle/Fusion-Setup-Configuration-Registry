# Statistical units of measure diagnostics and validation exit

Sources: repository AGENTS.md, core.data-loader, core.data-loader.task-hook and
[source boundaries](../SKILL.md#sources-and-evidence-boundaries). The terminal indicates task-rule
validation only; approval, upload, initiation and completion remain downstream.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Native schema or lookup contract incomplete | Stop with file, field and missing contract; never interpret unknown support as successful validation |
| Native null account key despite populated source text | Compare raw CSV header, BOM, encoding, quoting and line endings with the compatible template. Retain the failed ProcessLog and reconcile the exact intended key through supported reads before preparing a corrected archive. Do not infer absence or replay the failed bytes |
| Successful complete BOSS result without a watermark | Accept exact-key cardinality and baseline values. Missing watermark/timeUpdated or unknown replica latency is not a failure, blocker or reason for full-data export |
| Failed BOSS assignment check | Retain the HTTP/transport/response-contract/pagination diagnostic after permitted core recovery. Only this failure authorizes routing to the approved full-data-export fallback; never treat failure as zero matches |
| Wrong task, target or incompatible template | Stop before payload preparation; obtain a compatible exact-task template through the shared export workflow |
| Rejected required value, length or duplicate key | Return row, business key, reason and correction without truncating or silently choosing a value |
| Same-key baseline changes after preview | Reconcile current state through the owning workflow and restart validation/approval for changed final bytes; do not edit an approval envelope |
| Export/import process pending or timed out | Preserve process/request ID, last native status, elapsed wait and next-check path in project diagnostics; do not resubmit |
| Native import failed or partial | Persist available ProcessLog and native result, reconcile actual rows and retain partial success; do not replay the full file |
| Initiation accepted | Report initiation only; the explicitly requested native status workflow must show terminal success, every submitted row processed successfully and zero failed rows before acceptance. Requested assignment field reconciliation uses BOSS first; full-data export only after BOSS failure |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing or malformed fields, duplicate input tuple | Correct input then revalidate |
| catalog_or_metadata_mismatch | Wrong task, template, native columns or unverified supported route | Resolve exact metadata; no substitute endpoint |
| authorization_or_privilege | Cache/login/privilege or data access rejected | Use core authentication or access diagnostics; core permits at most its declared single renewal for eligible reads |
| transport_or_environment | Network or target failure | Stop and report target/operation without credentials; only known recoverable reads may retry |
| fusion_api_error | Native business rejection | Retain safe native diagnostic and propose a correction; no automatic POST retry |
| process_timeout | Poll window exhausted | Return process identity and resume/check path; never treat as absent or failed data automatically |
| process_failed | Native job failed or partial | Retrieve supported logs and reconcile actual saved rows |
| artifact_persistence | ZIP/evidence cannot be safely persisted | Stop before side effects |
| approval_blocker | Required route approval or immutable artifact envelope missing | Complete the owning workflow gate; never fabricate approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Validation result | Applicable rules, passed/blocked/unknown outcomes and safe evidence refs. Compilation and registry readiness are not executed validation |
| Execution approval | Core Data Loader's exact final FSM artifact, task/Run Book binding and target; FSM initiation service: /hcmRestApi/resources/11.13.18.05/dataLoaderDataSets/action/initiateDataLoad through core.data-loader. Preserve its authoritative report and Task Hook envelope |
| Completion verification | Native terminal success, submitted versus processed/loaded row counts, zero failures and available ProcessLog. For bulk FSM, reconcile detail-row counts rather than equating object counts with CSV rows. Do not imply independent field read-back from process counts. Requested assignment field reconciliation uses BOSS, with full-data export only after BOSS failure; never UI/browser verification |
| Evidence persistence | Keep runtime identities and setup values under project/{project_id}; register durable results/runs and token usage through core services. Redact credentials, tokens and raw sensitive payloads |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Undocumented REST or BOSS URL | Do not guess a path from the table, BO, extract-view or task name; do not bypass Data Loader with direct writes |
| Cross-task/environment template | Do not reuse or edit another task's template metadata |
| Missing Task Hook envelope or inactive Run Book | Do not upload or initiate a task-routed data load |
| Failed or uncertain mutation | Do not retry without explicit retry authorization or established idempotency |
| Unsupported verification route | Never open or instruct use of the UI/browser. Missing API/export evidence cannot be replaced with screenshots or UI navigation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SUOM.VALIDATION_GATE | step | 60 | execution_gate | pass->SUOM.RETURN_VALIDATED;fail->SUOM.RETURN_ISSUES | SUOM.DESIGN | stop | Return success only for completed applicable read-only task checks; unknowns are blocking |
| SUOM.RETURN_VALIDATED | terminal | 70 | terminal | none | SUOM.VALIDATION_GATE | stop | Applicable task rules passed; this is not load approval or completion |
| SUOM.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return issues from any validation failure without a Fusion mutation |
