# Assignment error handling

For `update`, select [Data Loader profile edits](../references/data-loader-edit.md); for `cancel`, select [Data Loader profile cancellation](../references/data-loader-cancel.md). Both use the task-local `profile_edit_loader.evaluate` branch before the creation checks below. It evaluates current operation-specific lifecycle rules and exact Core-captured rows without calling or waiving the sibling create-only scope guard. Explicitly requested direct REST lifecycle operations retain their separate declared route and approval. Creation and other selected legacy operations retain their existing rules.

Apply [fresh requests and recovery](../references/data-loader-edit.md#fresh-requests-and-recovery)
before carrying an earlier failure forward. A fresh edit request runs current
checks and the normal Core preview/approval; a historical terminal failure is
not a blocker or a reason to ask the user to confirm a fix. Report failures
observed in this attempt. Keep automatic replay prohibited and reconcile
uncertain/in-flight submissions before risking a duplicate.

Lifecycle discovery distinguishes genuinely ambiguous identities from historical
representations of one resource. `PROFILE_DISCOVERY_CONFLICT` stops inconsistent
resource keys; distinct profile IDs, learning items or self paths also block.
Use the independently read date-scoped item as the business baseline, and repeat
its complete read after the children. `PROFILE_CHANGED_DURING_READ` stops item
business/version/ETag drift; incomplete/replayed pages and unsafe links also stop. Do not tell
the user that multiple profiles exist without distinct identity evidence.
`PROFILE_EFFECTIVE_DATE_REQUIRED` or `PROFILE_EFFECTIVE_DATE_MISMATCH` means the
host must pin today's product-calendar date and rebuild the read/preview. Every
profile and child page must use that same `effectiveDate`. Do not omit the date
or select a historical row to get past a scoped identity or current-item conflict.
Unavailable, ambiguous or stale cancellation choices require the declared
lookup refresh or owner correction, never a free-text/native-code workaround.
Retain other business answers and refresh only the affected choice questions.

For cancellation reason qualification, `CANCEL_REASON_SETUP_IDENTITY_REQUIRED`
or `CANCEL_REASON_SETUP_CODE_REQUIRED` means the declared Common Lookup owner
could not bind the exact type/code. `CANCEL_REASON_ELIGIBILITY_REQUIRED` means
the setup record lacks explicit enabled/date fields; their absence from the
compact LOV alone is expected. `INVALID_REASON_SETUP_ROWS` or
`INVALID_CHOICE_ELIGIBILITY` identifies duplicate, conflicting-type or malformed
setup data. `CANCEL_REASON_ELIGIBILITY_CONFLICT` stops disagreement between the
LOV and setup. Preserve auth/authz, transport and timeout failures; do not turn
denial into not-found, switch views or widen credentials. Refresh the declared
paired read after owner correction. No unverified reason menu or mutation follows.

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input validation or catalog mismatch | Return field/component/task findings, preserve all source rows and stop before preview. Event title lookup failures, changed identities or incomplete pages are not no-match; retain EVENT_TITLE_* diagnostics and follow ../../references/event-title-lookup.md. Selection/no-match requires the smallest business follow-up |
| Person-file preparation or capture mismatch | Return redacted PERSON_LIST issue codes and source positions; preserve every unresolved input; no partial file, ID-kind fallback, source reread or individual-criteria substitution |
| Person-file create-key mapping is unavailable | Return LAP-PERSON-LIST-LINKAGE and the missing native parent/create contract; do not invent keys or submit a root-only profile |
| Person-file expansion is partial despite loader/job success | Compare the complete expected learner set with actual profile/catalog-item/requested-type/status records; preserve missing, extra, duplicate and failed counts with nonzero overall result; reconcile the original receipt without resubmission |
| Direct-report generated-ID or date-overlap failure | Reject a supplied generated criterion ID locally with GENERATED_CRITERION_ID_ON_CREATE. For Fusion 27127 / AssignmentDestinationDEO gaps or overlaps, retrieve full Core diagnostics and reconcile the failed receipt and exact profile number. Inspect source identity mapping before proposing a correction; do not assume the business start date is invalid. A corrected source requires fresh capture and approval, never automatic replay |
| Hierarchy count or record mismatch | Keep the exact manager criterion and complete-paging evidence; use direct_reports.reconcile with the selected criteria_type and item_family to report pending, duplicate, invalid and per-record error outcomes. Server audience count is not an independent workforce roster or an ESS receipt |
| User Group reference/membership | Classify malformed input as input validation; missing/ambiguous/empty/inactive/unsettled/count drift as catalog mismatch; denied/private-manager failure as auth/authz; bounded read expiry as process timeout; and Core transport failures under their original class. Preserve the group selection. No match routes CUSTOM_MANAGE_USER_GROUPS to Learning Audience / Manage User Groups; never create it, broaden access, replace it with people or replay a profile load. USER_GROUP_CHANGED_RECONCILE_REQUIRED after submission means reconcile the original result with fresh group and learner evidence. Persist only sanitized status/stage/class/counts/references, never raw group membership or payloads |
| Analysis catalog or report identity | Preserve ANALYSIS_* and CURRENT_ANALYSIS_REPORT_REQUIRED findings with Core redacted HTTP/auth diagnostics. Empty lists can hide BI failures and are unresolved, never an empty population. ANALYSIS_REPORT_FOLDER_MISMATCH requires a report directly in the configured folder; preserve the original input and never retry by name alone. Stop changed folder/name/metadata, duplicate pages and exhausted bounds; no report authoring, principal widening or endpoint fallback. After submission, reconcile the original receipt; never replay on report drift or partial expansion |
| Auth/authz or transport/environment | Report the failed read and exact next action; never replace live evidence with stale source snapshots |
| Worker or Learning selection access is unknown, denied or stale | WORKER_LIST_ACCESS_REQUIRED / WORKER_LIST_SELECTION_ACCESS_UNVERIFIED or LEARNING_LIST_ACCESS_REQUIRED / LEARNING_LIST_SELECTION_ACCESS_UNVERIFIED is auth/authz. Wrong-kind observations or action permissions block; one list kind cannot authorize the other. Refresh the same-user Core role assessment or current owner audit; a known deny, invalid supplied audit, incomplete account or failed read cannot use role fallback. No Learning UI prerequisite or broader-principal fallback. Preserve unverified grant/deployment warnings for successful source-mapped role assessments |
| Fusion API or process failed | Preserve confirmed partial outcomes, error array and existing receipt; do not replay |
| Explicit Process response has no usable job ID | Run assignment_policy.process_request_id on the losslessly parsed Core response. PROCESS_RESULT_UNVERIFIED after dispatch means indeterminate acceptance: reconcile the original action, retain its diagnostics and do not repeat Process or submit a replacement ESS job. This check does not apply to a create response or prove that its transaction-local processId can be recovered later |
| Process timeout | Report target, operation, TaskCode, job/request ID, last state, elapsed wait and resume-by-ID path |
| Artifact persistence or approval blocker | Report the intended safe artifact path or missing bound approval; no side effects until resolved |

## Disclosure Rules

Distinguish an upstream Run Book creation permission pause from an edit
capability blocker. When approval review rejects creation before dispatch,
report that project tracking is awaiting permission and the profile has not
been changed; do not say renewal editing failed or attribute the pause to
audience mappings. Use the plain-language exact-target prompt in
[Run Book approval messaging](../references/data-loader-edit.md#explain-a-run-book-approval-pause-separately).
Keep normal automatic initial creation and Core's eventual edit preview/approval
unchanged. Only an actual permission rejection selects this recovery prompt.

For default Data Loader edits, run the early registration preflight before
detailed business intake. `PROFILE_REGISTRATION_OVERRIDE_REQUIRED` includes the
selected component and `MetadataOverride` in `fields`;
`PROFILE_EDIT_MAPPING_FIELD_REQUIRED` identifies a missing mapping field.
Preserve those safe details and classify unavailable evidence as catalog or
metadata mismatch. Explain which change cannot be verified and route the
supported-reader gap to Core Data Loader metadata ownership. Do not infer
missing user privileges or missing deployed configuration. Keep selected areas
and existing answers; no silent partial load or automatic evidence-route switch.
`EDIT_REGISTRATION_PREFLIGHT_REQUIRED` and
`EDIT_REGISTRATION_PREFLIGHT_EXPIRED` require the host to obtain a current check
through the selected reader, not repeat business intake.

| Gate | What Must Be Shown |
|---|---|
| Execution gate | Run validate_load_readiness on the actual Core plan and complete ordered ruleResults before requesting preview. Incomplete, blocked or overridden checks stop here with original findings and corrective action; no waiver prompt. Core retains its unchanged preview and approval contract |
| Outcome | Keep validation, initiation, load, processing and independent business readback separate |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Uncertain earlier mutation | No duplicate load, process or ESS submission |
| Incomplete graph or protected values | No implicit override, fabricated resolver, source reparse or credential/payload persistence |

For Processing Frequency, preserve CURRENT_FREQUENCY_* blockers on missing,
stale, wrong-target or changed metadata/choices, and FREQUENCY_* input conflicts.
No failed read permits a delivered-default fallback. Capture/readback mismatch
findings from profile_processing remain blocking or UNVERIFIED/nonzero; reconcile
the original receipt and never resubmit creation or launch a scheduler to repair
these findings.

For Evaluate As, preserve CURRENT_EVALUATE_AS_* and EVALUATE_AS_* findings from
profile_evaluate_as and their failure classes. Missing/denied/empty/stale/changed
identity or scoped eligibility evidence never falls back to the logged-in user,
a legacy endpoint or broader credentials. Ambiguous names require explicit
current selection. Evaluator changes invalidate audience evidence and capture.
Capture mismatch blocks preview; saved mismatch remains UNVERIFIED/nonzero.
Reconcile the original receipt without replaying creation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAP.CHECK_EXECUTION | decision | 6 | execution_gate | ready->LAP.READY;blocked->LAP.RETURN_ISSUES | LAP.ENFORCE_DESIGN | stop | Selected task request; apply only the documented operation and conditional rules |
| LAP.READY | terminal | 7 | terminal | none | LAP.CHECK_EXECUTION | stop | All applicable task rules passed; ready for Core preview, not submission or business completion |
| LAP.RETURN_ISSUES | terminal | 8 | terminal | none | none | stop | Any blocked, unsupported, failed or incomplete condition |

## Post-load processing and ingestion

Follow [processing and incremental ingestion](../../references/processing-and-ingestion.md)
after the Core load/processing gate, not inside a preapproval task node. Accepted
initiation enters automatic 30-second monitoring for at most 30 minutes per
stage, with interruptible waits and updates at least every 60 seconds. Honor
submit-only, setup-only and user stop. No readback or unsubmitted job follows a stop.

| Situation | What Should Happen |
|---|---|
| Processing receipt, batch program, job application or parameter contract is unknown | Block the affected continuation with LAP-CORRELATION or LAP-INGEST-CONTRACT; obtain attributable current evidence, never guess an ID or use the index as a batch name |
| Processing ends Warning with independently verified successful assignments | Preserve per-record errors and continue only for verified outcomes; overall partial success remains nonzero |
| Matching application-submitted ingestion exists | Track its exact ID and parameters, including terminal failure; do not submit another job |
| Duplicate lookup is incomplete, ambiguous, or a direct ingestion fallback may have run | LAP-INGEST-DUPLICATE or LAP-INGEST reconciliation; absence of an ESS row alone does not prove no ingestion |
| Ingestion approval did not include the resolved batch | Present the exact remaining ingestion plan once and bind consent to the setup receipt |
| Submission was reserved or response acceptance is uncertain | Preserve journal and reconcile; no automatic replay |
| Polling stops or reaches its deadline | Keep the original ID, stage, last state, elapsed time and resume path; do not cancel Fusion or label timeout as job failure |
| Ingestion succeeds but search readback is missing or incomplete | Report visibility unverified; search mismatch and assignment errors remain independent from ESS success |

## Related Materials boundary

Related Materials file attachments and URLs are unsupported by this skill. Do not offer or collect them during optional intake, prepare uploads, or use Direct REST or unqualified Data Loader child sections as a fallback. If explicitly requested or present in an older workbook, explain the limitation and obtain a revised scope before proceeding. Person-list audience files remain supported through their existing Data Loader workflow.
