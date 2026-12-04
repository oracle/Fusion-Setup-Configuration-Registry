# Validation, handoff and recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing reason/category, invalid option or ambiguous label | Return all affected rows with the missing choice. Preserve other answers |
| An existing reason or AR-857108 | Stop CREATE even when the existing row is disabled or the category or standard differs |
| Mapping GET unavailable, incomplete or stale | Record the primary failure. Run the full mapping export when its scope check passes. Otherwise record unknown and stop before export and creation |
| FSM fallback is unusable | Record both sources, classify absence as unknown and stop |
| Timeout, failed import or partial result | Record target, task, external ID, elapsed time and last status. Retrieve the process log when available and reconcile per reason. Never replay an uncertain submission automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Invalid choice, duplicate reason or unsupported operation | Return row-specific corrections |
| catalog_mismatch | Task, object, member, metadata or flag mismatch | Refresh target evidence and rebuild |
| auth_authz | Client authentication or read privilege fails | Allow the owning client one cached-token refresh; on mapping GET failure use the declared fallback |
| transport_environment | Wrong target, interrupted read or unavailable service | A wrong target blocks all calls. For a failed qualified mapping read use fallback |
| fusion_api | Fusion rejects a request | Preserve the sanitized error and applicable source receipt |
| process_timeout | Export or load exceeded the delegated wait | Stop with process ID and safe status lookup. Never submit again to poll |
| process_failed | Terminal failure or partial import | Preserve row-level outcomes, permitted logs and outstanding keys |
| artifact_persistence | ZIP, validation receipt or fingerprint is missing or changed | Stop and repair the project artifact before proceeding |
| approval_blocker | Missing or stale Data Loader approval | Return the immutable candidate through the normal preview route |

Store redacted stage, classification, message, next action, project, environment and evidence references with the run. Preserve identifiers required for resuming through the owning service. Keep passwords, tokens, session URLs and private keys out of diagnostics.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RMAP.GATE | decision | 70 | execution_gate | ready->RMAP.READY;blocked->RMAP.ERROR | RMAP.DESIGN | stop | Return validated candidate and evidence to the Data Loader Task Hook, which owns preview, approval and submission |
| RMAP.ERROR | step | 80 | error_handler | handled->RMAP.STOP | none | stop | Classify the failure, retain completed evidence and identify the first safe resume stage |
| RMAP.STOP | terminal | 90 | terminal | none | none | stop | Return blocking findings and per-row outcomes |
| RMAP.READY | terminal | 100 | terminal | none | RMAP.GATE | stop | Task validation has passed for the exact target and candidate; return to Data Loader |
