# Cross-Validation Rules FBDI Handoff and Errors

## Handoff Rules

| Situation | What Happens |
|---|---|
| Native CSV or ZIP is selected for this task | Route only to core.data-loader with task GL_MANAGE_CROSS-VALIDATION_RULES, offering Financials and mode FBDI. Let core perform mandatory native-source, safety, registered-route and project/Run Book checks |
| Task data validation | Delegate entirely to Oracle FBDI by developer instruction dated 2026-11-24. Do not execute row/field/metadata/audit/comparison checks or ask for confirmations. Record the delegated validation policy in Task Hook evidence; never mark omitted business checks as passed |
| Task Hook evaluation | Evaluate this graph against the immutable FBDI archive's preflight and the selected task context. Check the route and binding without rewriting the data, performing lookups or overriding registry readiness |
| Permitted handoff | Bind the Task Hook preview to the preflight archive digest. After Data Loader authorization, verify that archive and return the unmodified Task Hook envelope through the release's file-based submission route |
| Unsupported route or core prerequisite failure | Stop with the actual owning workflow's error; no alternate environment, FSM route, direct API or automatic retry |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Oracle rejects source data | Report the actual FBDI validation errors through core.data-loader status/error retrieval when requested. Do not pre-emptively invent a missing-field or metadata failure |
| Interface loading succeeds | Report that stage only; do not infer successful application import |
| Application import fails | Report verified outcome per COA, preserve partial outcomes and use the core diagnostics workflow. Read available failed-job text logs and output reports, then apply Post-Import Failure Diagnosis and Output Report Error Analysis below; links alone are insufficient. Do not replay automatically |
| Timeout or uncertain upload/initiation | Stop and return safe known request/status references and one next-check path. Never submit another job as a probe |
| Required core artifact cannot persist | Return artifact persistence failure through the owning workflow before submission |
| Approval is missing or approved archive or context changed | Wait at the preview when authorization is pending. When the archive or context changes, stop and repeat file-based preflight and approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Task result | Exact task identity, selected FBDI route, validation delegated to FBDI, known side effects and any actual handoff blocker |
| Approval and initiation | Core Data Loader's prescribed user-facing Markdown. Keep approval bindings and technical identifiers in the internal envelopes |
| Requested status | Preserve core's complete status report and append the evidence-based task diagnosis, impact and ordered next actions below. Show applicable diagnostic links; never claim target correctness from a ready task registry |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CVR.HANDOFF | decision | 10 | execution_gate | ready->CVR.DONE;blocked->CVR.ERROR | none | stop | Select the declared FBDI/core.data-loader route and retain existing core workflow gates; no task data validation or lookups |
| CVR.DONE | terminal | 20 | terminal | none | CVR.HANDOFF | stop | Return routing success with data validation delegated to FBDI; this is not proof of a successful upload/import |
| CVR.ERROR | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | Disclose an actual handoff/core workflow failure; never fabricate a data-validation blocker |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return unsupported/missing/failed handoff state with one safe next action; no automatic mutation retry |

## Post-Import Failure Diagnosis

Apply after a requested status check reveals a failed application import, or when the user supplies an import log or output report. These are post-failure recommendations, not Task Hook validators. Keep the existing handoff graph and delegated FBDI validation policy unchanged.

| Situation | What Should Happen |
|---|---|
| Failed job has available logs | Read the failed application's text log and relevant parent/child logs returned by the release Data Loader status workflow. Analyze the separate application output report when supplied or available through that workflow. If the status result contains only logs and refers to an unavailable report, state which application output is missing and ask for a readable copy before claiming row-level analysis |
| User supplies a local log or output report | Read that file directly. Associate its request, COA, mode and job outcome with the reported run where available; do not infer the current status of the overall load or other COAs from a single artifact |
| Error evidence | Identify the failed stage and first causal error supported by the log; corroborate with surrounding messages, not only the last ERROR line. Separate confirmed cause from hypotheses. Aggregate duplicate messages and retain the diagnostic link and a short redacted evidence excerpt |
| No data-set errors or counts are zero | A failed application job is still a failure even if interface loading succeeded or the data-set error list is empty. Do not describe the overall load as successful or say no errors without explaining the failed stage |
| Output or rejected records | Apply Output Report Error Analysis below to readable text or structured CSV reports. This is task-specific analysis of report diagnostics, not generic log-text parsing of CSV/binary content. Do not dump source/rejected rows or interpret binary files as text. Output links alone do not establish the cause |
| Logs missing, unreadable or contradictory | Report the failed stage and available evidence, state that the root cause is unconfirmed, and identify the specific missing job log/report needed. Preserve partial diagnostics; never guess auditing, CSV errors or successful target changes |
| Recovery recommendation | Explain what must change, who should act, whether source correction or a fresh upload is needed, and how to verify the next attempt. Keep environment changes advisory. Any requested audit change or resubmission must follow its own routed workflow; core.data-loader owns the fresh immutable preview and contextual approval |

## Output Report Error Analysis

Apply this guidance to the report from the failed application job. For structured CSV, run [local diagnostic extraction](../references/local-file-workflow.md#failed-import-report-diagnosis) before interpreting the findings. If extraction reports ambiguity, inspect the available text and report structure using the table below. Do not depend on the shared report generator recognising the attachment type, extension or error wording.

| Situation | What Should Happen |
|---|---|
| Select the evidence | Use the output/report linked to the failed application job and same load attempt, not a successful interface-stage output or another retry. Read every available failed COA job's report. Preserve the original bytes and link the actual analysed file |
| Readable text output | Inspect the content even if the attachment is named Output or has a .txt extension. Read the complete relevant error section, including a report preamble or summary; do not stop at ERROR: null or a list of validation checker names in the log. Checker names alone do not prove those checks failed |
| Structured report | Locate the actual header/table after any title, parameters or separator lines. For CSV content, use a CSV reader that preserves quoted commas, quotes, empty fields and multiline records. Extract the diagnostic column or clearly labelled error section rather than treating complete business rows as log messages |
| Diagnostic column identity | Distinguish the rule's supplied violation-message field from Fusion's import-validation diagnostics. Use the report structure and content together; do not blindly take the last field, which may be a load request ID. If data width differs from the header, inspect the alignment: an additional diagnostic field can precede a trailing technical field. Use that mapping only when unambiguous; otherwise disclose the ambiguity and link the report without guessing |
| Share actual errors | Return a Cross-validation import errors table with Report row or rule reference, Reported error, Affected rows or occurrences, and Recommended action. Preserve each distinct server diagnostic's meaning and applicable code, with sensitive values redacted. Group repeated errors without losing row references or separate causes. A row with multiple errors counts once in affected-row totals and may contribute to several error groups |
| Counts and impact | State the number of report records and records with errors only when determinable. Label report-row references as such; do not claim they are original CSV line numbers without evidence. Rows without diagnostics are not proof of successful application import, especially for a failed COA's all-or-nothing result |
| Evidence-based next actions | Tie each recommendation to the reported error, such as correcting the flagged technical segment code/value or choosing an operator appropriate to the intended parent/child semantics. Do not invent replacement codes, query new metadata, change the CSV or resubmit automatically. Separate primary application diagnostics from parent cancellation/wrapper errors; do not imply the user cancelled solely from an ORA-01013 message |
| Empty or contradictory core summary | Explain that No data-set errors describes only that error endpoint; list the output-file errors regardless. If core's unchanged report contains a generic correction recommendation, explicitly identify the task-specific action supported by the actual evidence. Never conclude no errors from empty counters or an unrecognised log format |
| Missing, binary or unsupported output | Share any verified log errors and identify the unavailable/unreadable report and the missing diagnostic detail. Do not claim complete row-level analysis. Use the existing core retrieval path if available, or request a readable report when necessary; never run another import to obtain evidence |

## Known Failure: Cross-Validation Rule Auditing Disabled

| Evidence or Step | Interpretation or Next Action |
|---|---|
| Import log says cross-validation rules cannot be imported unless auditing is enabled, corroborated by Audit Checker Disabled or Audit Disabled | Confirm an auditing prerequisite failure at application import, classified as process failed. Do not label it a CSV validation error or suggest changing data without separate evidence |
| Impact | Report failure for the COA named in this job. Oracle documents all-or-nothing application import per COA; do not extrapolate to other COAs or other attempts. Interface-stage success does not mean rules were imported |
| Administrator action | In Setup and Maintenance, use Financials > Application Extensions > Manage Audit Policies. Under Configure Business Object Attributes, select product Oracle Middleware Extensions for Applications and object Key Flexfield Cross Validation Rule; configure the required audit attributes and save. Ensure the Oracle Applications Cloud audit level is Auditing. An administrator with Manage Audit Policies privilege should perform this action |
| Interface cleanup | If this run's log states that interface records were deleted, explain that an application-job-only retry cannot rely on those rows. Recommend a fresh upload of the original approved CSV/ZIP through core.data-loader after auditing is enabled. If cleanup is unconfirmed, state the uncertainty rather than claiming rows remain or were removed |
| Source and mode | This auditing error alone provides no reason to edit CSV values. Retain the intended import mode; do not switch Increment to Replace as a workaround |
| Next attempt | Once the user requests recovery and the prerequisite is addressed, prepare a fresh Data Loader preflight and Task Hook preview and use the same approval flow. After submission, a requested status check must verify both interface and application stages and inspect any new failure log. Do not promise success merely because auditing was enabled |

## User-Facing Failure Guidance

Append a concise task-specific explanation and the output-error table to core's unchanged Markdown status report. For a supplied local log/report, give the findings with the evidence link without inventing a live status table. Include the failed stage/scope, actual reported errors, supported cause, impact, and ordered next actions. If no output errors can be extracted, state the evidence limitation instead of fabricating table entries. Avoid raw internal job identifiers; keep correlations in the owning diagnostics workflow. Redact secrets and sensitive values from excerpts, and never copy customer logs/reports into reusable skill files. Durable implementation diagnostics use the selected project's existing artifact/run workflow and root error-handling requirements; this authoring change creates no project run.

## Sources

Developer instructions on 2026-11-24 to delegate data validation to FBDI and on 2026-12-01 and 2026-12-02 to report actual failed-import diagnostics. The release [file-based handoff](../references/local-file-workflow.md#file-based-data-loader-handoff) governs preflight, Task Hook and approval.

Documentation checked 2026-12-01 against the published Oracle Financials 26D guide:

- [26D Manage Cross-Validation Rules Import](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/manage-cross-validation-rules-import.html): auditing is required for incremental changes/replacement.
- [26D audit configuration](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/audit-configuration-for-business-object-attributes.html) and [audit policies](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/audit-policies.html): object/attribute configuration, application audit level and administrator privilege.
- [26C detailed import processing](https://docs.oracle.com/en/cloud/saas/financials/26c/faigl/how-cross-validation-rules-import-data-is-processed.html): product/object selection, per-COA all-or-nothing behavior, interface cleanup and reload recovery. The equivalent 26D detailed topic could not be retrieved during this review; these details use 26C guidance and must be reconciled with the actual run's log and target-release UI.
