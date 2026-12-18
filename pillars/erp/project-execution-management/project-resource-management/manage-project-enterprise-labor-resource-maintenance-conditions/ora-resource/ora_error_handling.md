# Maintenance Condition Errors and Handoff

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MCC.HANDOFF | step | 60 | execution_gate | prepared->MCC.PREPARED;invalid->MCC.ISSUES | MCC.DESIGN | stop | Preparation/validation handoff only; core owner retains exact runtime approval |
| MCC.PREPARED | terminal | 80 | terminal | none | MCC.HANDOFF | stop | Return prepared with actual task results; no condition-import success asserted |
| MCC.ISSUES | terminal | 90 | terminal | none | none | stop | Return evidenced input/identity/scope issues without inventing reference failures |

## Task Error Catalog

These are FSCR task messages, not invented Oracle localized error strings.
Retain an actual native message separately when received.

| Code | Class / Result | Affected Fields / Checks | Message | Owner / User Action | Next Action |
|---|---|---|---|---|---|
| MCC.INPUT_REQUIRED | MISSING_BUSINESS_INPUT / needs_input | Required business choice, INPUT-REQUIRED | Supply the named missing condition value or selection. | User supplies only the actual missing business choice | Show the specific field and available business options |
| MCC.ORDER_INVALID | input_validation / invalid | ProcessOrder, VAL-ORDER | Process Order must be a positive whole number within the native integral field. | User corrects the supplied order | Preserve the original value; do not round |
| MCC.TEXT_LIMIT | input_validation / invalid | DisplayName/Description, VAL-TEXT | The supplied text exceeds this field's native length. | User revises the affected text | Identify field and allowed maximum; do not truncate |
| MCC.FLAG_INVALID | input_validation / invalid | Four Y/N flags, VAL-FLAG | The flag value does not resolve unambiguously to Yes or No. | User clarifies actual choice | Normalize only unambiguous wording |
| MCC.PERSON_TYPE_INVALID | input_validation / invalid | PersonTypeCode, VAL-PERSON | Person Type must identify Employee, Contingent Worker, or both. | User corrects actual category | Resolve to EMP, CWK or ECWK |
| MCC.RATE_INVALID | input_validation / invalid | CostRate/BillRate, VAL-RATE | The rate must fit the native numeric precision and scale without silent rounding. | User corrects amount if genuinely outside native shape | Report the affected amount and precision/scale |
| MCC.CURRENCY_REQUIRED | MISSING_BUSINESS_INPUT / needs_input | Corresponding rate currency, VAL-PAIR | A populated rate needs its corresponding currency. | User supplies actual currency only when not resolved from authorized intent | Keep bill/cost associations separate |
| MCC.JOB_REQUIRED | MISSING_BUSINESS_INPUT / needs_input | JobBasedFlag/JobName, VAL-JOB | Select at least one job for a job-based condition. | User supplies intended job selection | Do not confuse missing selection with lookup failure |
| MCC.REF_UNAVAILABLE | LOOKUP_UNAVAILABLE / runtime failure | An invoked supported reference resolver, REF-UNAVAILABLE | The reference service request failed. | Implementation owner diagnoses the actual request; user action none for service access | Preserve actual service response and supplied values; do not infer absence |
| MCC.REF_INCOMPLETE | LOOKUP_INCOMPLETE / runtime failure | Invoked lookup paging/scope/fields, REF-INCOMPLETE | The reference service returned an incomplete result. | Implementation owner diagnoses actual pagination/scope response; user action none | Complete the real acquisition without converting failure into reference absence |
| MCC.REF_NOT_FOUND | REFERENCE_NOT_FOUND / scoped finding | Requested reference, REF-ZERO | No exact match was found in the verified authoritative scope. | Implementation owner verifies spelling, scope and prerequisites; ask user only for an actually missing choice | Retain successful complete lookup evidence |
| MCC.REF_AMBIGUOUS | REFERENCE_AMBIGUOUS / scoped finding | Requested reference, REF-MANY | Multiple distinct matching identities remain after complete scoped matching. | Implementation owner verifies keys; user supplies only a missing business discriminator | Show distinct business candidates; never select first ID |
| MCC.REF_INELIGIBLE | REFERENCE_INELIGIBLE / evidenced finding | Applicable rule/reference, REF-INELIGIBLE | The selected reference fails the named evidenced eligibility rule. | Functional/implementation owner explains actual rule; no fabricated invalid-input diagnosis | Retain exact identity and current rule evidence |
| MCC.COLUMN_UNSUPPORTED | input_validation / invalid source | Unexpected CSV field, VAL-COLUMN | The source contains a column outside this task's native template. | Source preparer corrects the actual extra column | Use the exact native column set; no invented schema fields |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Several established findings | Consolidate all independent causes into one report with fields/checks and next actions; do not ask one question at a time |
| One shared actual lookup failure | Emit the real root cause once with its affected fields; do not fabricate additional invalid-input errors |
| Malformed native package or truly missing required business input | Report the exact source/field issue; do not claim this is an external lookup error |
| Unknown/partial import result | Preserve the actual attempt and known successful condition identities; use the owner's status/reconciliation workflow before resubmission |
| Separate consumer process requested | Route to its owning sibling skill only when the active project workflow selects it; do not submit from condition save |
| Process timeout | Report environment, operation/task, process/request identity, last status, elapsed wait and next status-check path through the owner |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation result | Exact task/target, condition intent, native members, enabled/order/criteria/assignments and actual performed checks |
| Runtime preview | Core owner's exact immutable source, target, task-rule results, actual side effects and current approval state |
| Observed result | Created, updated, already_matches, partial, failed or unknown only from actual processing and independent current-state comparison |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Task import | No direct FSM/import endpoint, internal Python helper, copied adapter plumbing or direct ESS submission bypassing core.data-loader |
| Changed approved source | No silent rebuild or approval transfer; use core owner's validation and binding rules |
| Missing/malformed graph | No hand-edited readiness or fake resolver; correct source Markdown and regenerate through supported authoring workflow |
| Lost/uncertain response | No blind import replay; reconcile the actual attempt through the owner |
| Sensitive material | No token, credential, private key or customer payload in reusable task artifacts |
