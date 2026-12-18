# Target Utilization Error Handling

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.GATE | step | 60 | execution_gate | prepared->TUP.RETURN_PREPARED;issues->TUP.RETURN_ISSUES | TUP.DESIGN | stop | Preparation and owning-workflow handoff; no task-local submission |
| TUP.RETURN_PREPARED | terminal | 80 | terminal | none | TUP.GATE | stop | Return prepared without claiming business success |
| TUP.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return established input/reference/route issues with owner and next action |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Static shape or percentage failure | Report exact member/row/field and observed rule failure; collect independent issues in one result |
| Multiple checks share an actual failed acquisition | Report the observed cause once with affected fields and real service/access/paging diagnostics rather than inventing invalid values |
| Enterprise change requested | Hand off through the implementation-options owner; do not create an enterprise column in the job member |
| Native import warning, failure or unknown response | Preserve real process identity and native diagnostic separately; use the core owner's reconciliation/status workflow before any retry |
| Partial or unverified state | Preserve verified successful observations and identify failed/unknown scope; do not replay the entire source or claim a whole-package transaction guarantee |
| Dashboard differs after save | Treat native setup/import outcome and dashboard refresh as separate observations; do not rewrite configuration to manufacture a dashboard result |

## Task Error Catalog

These are FSCR task codes, not fabricated Oracle message numbers. Preserve any
real native message/code separately when an owning workflow returns it.

| Code | Failure Class | Message | Fields / Checks | Owner and Next Action | User Action |
|---|---|---|---|---|---|
| TUP.INPUT_MISSING | MISSING_BUSINESS_INPUT | The requested job or enterprise/job business scope is missing. | Scope, JobName, requested change | Implementation owner consolidates genuinely missing choices and explains why needed | Supply the named business choice, not an internal ID |
| TUP.PERCENT_INVALID | input_validation | Target percentage must be a finite numeric value from 0 through 100; the value was not changed. | UtilizationPercentage or enterprise target | Implementation owner identifies row/value and exact range/type failure | Correct that percentage |
| TUP.SOURCE_SHAPE | input_validation | The native task member/header or row shape does not match the four-column contract. | Member/header/row | Implementation owner repairs preparation using the current native template | None unless original business intent is ambiguous |
| TUP.LOOKUP_UNAVAILABLE | LOOKUP_UNAVAILABLE | The supported lookup could not be acquired; the supplied job has not been declared invalid. | Job identity/default/current-state acquisition | Implementation owner diagnoses the actual authorization, service or transport response | None |
| TUP.LOOKUP_INCOMPLETE | LOOKUP_INCOMPLETE | The acquired collection or scope is incomplete, so identity/eligibility was not established. | Paging, target date/scope, required response fields | Implementation owner completes the same supported acquisition and scope | None |
| TUP.REF_NOT_FOUND | REFERENCE_NOT_FOUND | No exact job match was found in the verified complete scope. | JobName/code/context | Implementation owner verifies spelling, alias, target scope and prerequisites before requesting any missing business choice | None unless a genuine business choice remains |
| TUP.REF_AMBIGUOUS | REFERENCE_AMBIGUOUS | More than one distinct current job matches the native name; no first-row choice was made. | Job identity and native representation | Implementation owner verifies complete keys and representability; present business-readable alternatives only if useful | Supply a genuinely missing discriminator only when asked |
| TUP.REF_INELIGIBLE | REFERENCE_INELIGIBLE | The exact reference exists but the stated applicable rule is proven unsatisfied. | Specific eligibility check | Implementation/functional owner shows the failed rule and current evidence; no inference from a failed read | Choose a permissible business alternative if required |
| TUP.VERIFICATION_UNAVAILABLE | VERIFICATION_UNAVAILABLE | Identity may be known, but eligibility or saved-state comparison could not be established. | Job scope/dates, before-state, derived result | Implementation owner reports only the actual observed verification failure; preserve supplied values | None |
| TUP.EXECUTION_UNSUPPORTED | EXECUTION_UNSUPPORTED | The requested operation/release has no selected implemented execution contract. | Unsupported field/scope or owner handoff | Implementation owner repairs permitted task scope or hands the gap to its owner; no browser/direct API fallback | None; do not request different customer data as a workaround |
| TUP.CANDIDATE_CONFLICT | input_validation | Candidate rows request incompatible values for the same verified job identity. | JobName, UtilizationPercentage and row references | Implementation owner consolidates the exact conflicting rows | Confirm the intended business percentage |
| TUP.ENTERPRISE_ROUTE | EXECUTION_UNSUPPORTED | Enterprise percentage is not a field in this job-override member. | Enterprise target | Coordinate the implementation-options package through the active runbook and loader; preserve other options | None |
| TUP.APPROVAL_REQUIRED | approval_blocker | Exact source, target and Task Hook approval are not bound for submission. | Archive/task/target approval | Owning core workflow completes validation and its current approval process | Approve the concrete preview only when that workflow requires it |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Actual malformed source, nonnumeric/range failure or established candidate conflict | Correct precise row/field; do not rename a lookup failure as input invalidity |
| catalog_or_metadata_mismatch | Task/member/target binding differs | Resolve exact current task and native package contract |
| auth_expired_or_invalid | Owned service-managed authentication rejected | Let the core authentication owner apply its permitted recovery |
| authorization_or_privilege | Required target access denied | Implementation owner diagnoses access; do not claim reference absence |
| transport_or_environment | Acquisition unavailable or response uncertain | Preserve cause and run owner reconciliation when submission may have occurred |
| fusion_api_error | Native service returns an actionable error | Preserve redacted real diagnostic separately from the task code |
| process_failed | Terminal import failure or partial row errors | Owning status/diagnostic workflow obtains available logs and reconciles successful scope |
| process_timeout | Owner's bounded wait ends | Return target, task/job, request identity, last status, elapsed wait and next-check path; no replay |
| artifact_persistence | Required source or envelope cannot be retained safely | Stop dependent external action and report the persistence cause |
| approval_blocker | Exact current authorization binding missing/mismatched | Use the core owner's current approval process after validation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Consolidated preparation result | Every independent established issue; deduplicated observed cause with affected fields/cases/checks; owner and next action |
| Native source preview | Exact task/target, requested job changes, explicit/defaulted values, native member and preserved unrelated settings |
| Returned import/status result | Owning workflow's required report, actual identities/status and native messages; independent persisted comparison is still separate |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Missing required business choice | Do not invent the missing job, percentage or scope choice |
| Generic source change after approval | No silent archive rebuild; restart the owning validation/approval binding |
| Uncertain mutation outcome | No automatic repeat import, upload or process; reconcile through the owner |
| Missing supported route | No direct SOAP/REST/ESS/browser shortcut or internal Python helper call |
| Sensitive evidence | No credentials, tokens, private keys or sensitive source payload in reusable skill artifacts |
