# Transaction Calendar Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing name or malformed inputs | Stop before preview and identify the exact missing or invalid input |
| GL-780059 | Report current/original-name uniqueness conflict. Never retry unchanged bytes or silently switch to update |
| JBO-27014 required weekday or SecurityFlag attribute, possibly wrapped by JBO-25026/JBO-27024 | Identify the exact blank CSV attribute. Apply only the verified business default for an omitted workweek and serialize all seven flags explicitly; resolve security policy rather than inventing its default. Revalidate corrected bytes and reconcile failed/partial state before another approved import |
| REST 401/403 | Delegate bounded authentication handling to core; retain authorization failure if still inaccessible. Use the qualified full-data fallback for unavailable definition reads, not for bypassing privilege on writes |
| Full export has header-only CSVs | Treat as empty only after native successful status, internal package success and complete expected schema/scope checks |
| Export failed, including size error | Persist sanitized status/ProcessLog reference and block dependent import. A ZIP or header presence cannot override an error status |
| Export says completed with warnings but expected CSVs are absent | Inspect business-object ProcessLog. An intermediate XML size limit can produce COMPLETED_WARNINGS and a metadata-only ZIP even when the wrapper says exported successfully. Preserve that diagnostic and block; neither parent/date absence nor a valid import baseline can be inferred |
| Verification route unavailable | Report the missing log/API/export evidence and stop the affected confirmation. Never open the task UI or browser as a verification or reconciliation fallback |
| Data Loader accepted | Retain the request receipt and use the separate native status/log workflow. Accepted initiation is not completion. Read the import logs and error details before any confirmation |
| Native success but sparse date coverage | Validate intended date coverage in the source before upload. All supplied rows succeeding does not create unsubmitted rows. If a requested additional read reveals a gap, retain native success separately from the coverage finding; reconcile before importing a validated missing-date collection |
| Parent succeeded and BOSS returns zero dates | When an additional read is requested or required, distinguish a definition-only source from a full calendar. A successful complete zero-date read is not authorization failure. Initialize missing dates only through a separately validated FSM package with established intended scope; never through task UI navigation |
| Native completion logs | Inspect the parent and child ProcessLogs and error records before confirming. Terminal Data Loader/FSM success, all intended rows processed and no errors are sufficient; do not mandate a separate post-import BOSS read. Missing logs, incomplete processing or actual errors leave confirmation unresolved. Review warnings for substantive processing issues |
| Native partial failure | Preserve the immutable package, parent/date success and failure counts and actionable errors. Reconcile the actual target state before selecting a corrected subset or rebuilding |
| Native timeout | Preserve request/process IDs and last status; resume polling through the declared status route, without another import |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preview | Target, create/update intent, calendar name, selected workweek, description, requested date exceptions, defaults, current-state comparison and unsupported behavior |
| Completion | Reviewed native logs, terminal status, processed/failed counts with accurate units and any actionable errors. Error-free native success with all intended rows processed is valid confirmation. Additional API/export comparisons are disclosed only when requested or needed; never claim they occurred when they did not |
| Evidence persistence | Store required sanitized decisions, immutable upload artifacts, template receipts, status summaries and comparison results in the project. Core owns Task Hook preview, approval and validation envelopes; follow the selected core version's prescribed persistence and integrity checks. Never hand-author those envelopes or copy them into task resources or prose diagnostics |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing contract or evidence | Do not fabricate CSV fields, a REST resource, a native default, a successful import or a complete test claim |
| Retry after failed or uncertain write | Do not repeat the mutating request without reconciliation and the framework's required approval/idempotency checks |
| Customer or runtime values | Do not embed target URLs, client IDs, tokens, calendar names, request IDs, exports or test records in reusable resources |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TC.GATE | decision | 60 | execution_gate | success->TC.READY;failure->TC.RETURN_ISSUES | TC.DESIGN | stop | Check that applicable task validation has no unresolved issue; core import approval and execution remain later steps |
| TC.READY | terminal | 70 | terminal | none | TC.GATE | stop | Applicable task validation passed; return to the selected framework workflow |
| TC.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return accumulated errors and required next actions without a Fusion mutation |
