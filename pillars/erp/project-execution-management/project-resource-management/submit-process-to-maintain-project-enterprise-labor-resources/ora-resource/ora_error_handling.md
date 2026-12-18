# Maintain Labor Resources Errors and Handoff

## Mandatory accepted-request retention

Follow [the split Core ESS handoff](../references/ess-request-retention.md).
The validated approved envelope must use the supported public Python submit-once mapping first. Persist its
positive request ID and selected target before any status read. Resume only
through request-id tracking with no submission payload; polling authentication
refresh, timeout or receipt uncertainty must never replay a submission.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.GATE | step | 70 | execution_gate | prepared->MLR.PREPARED;invalid->MLR.ISSUES | MLR.DESIGN | stop | Verified request preparation; actual mutation requires the core owner's current exact-payload approval |
| MLR.PREPARED | terminal | 80 | terminal | none | MLR.GATE | stop | Return PREPARED; no job execution or business success implied |
| MLR.NO_ACTION | terminal | 90 | terminal | none | MLR.ACTIONS | stop | Return NO_ACTION with no scheduler request when all four choices are N |
| MLR.ISSUES | terminal | 100 | terminal | none | none | stop | Return established option/payload/request issues without claiming success |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing business input | Name the genuinely missing target or choice once; do not ask for APIs/internal IDs |
| Invalid choice or payload shape | Identify the option/argument and required Y/N STRING encoding; correct before submission |
| Actual request-status read failure | Report the runtime read error for the accepted request; do not infer no submission or issue another request |
| Requested resource read is incomplete | Report the actual acquisition/pagination error and retain its verified scope; do not infer absent resources |
| Requested identity read returns no/multiple matches | Report the actual verified-scope outcome or clarify the needed business discriminator; do not select the first identity |
| Accepted request queued/paused/running | Retain actual request identity and core's bounded monitoring; do not resubmit |
| Parent or report warning/error | Preserve actual successful/failed resource outcomes and native messages before a new corrective request is considered |
| No independent result check requested | Report the actual scheduler/report outcome without inventing full saved-field verification |
| Automatic index work | Inspect actual launched or already-running work when requested; do not infer a duplicate standalone submission |
| Timeout/unknown acceptance | Report target/job/request, last status, elapsed wait and owning recovery action; no automatic replay |

## Task Error Messages

| Code | Established Condition | Fields / Checks | Message | Owner and Next Action | User Action |
|---|---|---|---|---|---|
| MLR.MISSING_INPUT | Required target/choice absent | Target, ambiguous update branch, actual resume identity; INPUT | A required business choice is missing: {field}. | Implementer uses authorized context, then requests only that choice | Supply the named business choice only |
| MLR.INVALID_CHOICE | Choice cannot normalize uniquely to Y/N or conflicts | Four choices; INPUT | The {choice} setting is not an unambiguous Yes or No. | Identify conflicting wording/value and correct the candidate | Clarify the choice if genuinely ambiguous |
| MLR.PAYLOAD_MISMATCH | Fixed job/argument contract differs | Job/application/product and four arguments; INPUT/GATE | The request does not match this task's parameter contract. | Implementation owner corrects the request through the supported workflow | None—implementation owner corrects the payload |
| MLR.LOOKUP_UNAVAILABLE | Actually requested supported GET fails | Request-status or resource identity; LOOKUPS | The requested {lookup} read failed: {runtime_reason}. | Implementation/core owner diagnoses the actual route/access/service result | None—implementation owner handles the read error |
| MLR.LOOKUP_INCOMPLETE | Actual requested identity pages/scope/fields incomplete | Resource identity; LOOKUPS | The requested identity response is incomplete for its verified scope. | Complete the selected read using its actual paging contract | None—implementation owner completes acquisition |
| MLR.REFERENCE_NOT_FOUND | Successful complete scoped identity GET has no exact match | Resource identity; LOOKUPS | No matching resource identity was found in the verified scope. | Verify supplied selectors and actual target; do not infer global absence | Only a genuinely missing business selector, if established |
| MLR.REFERENCE_AMBIGUOUS | Complete supported read returns several identities | Resource identity; LOOKUPS | Several distinct identities match the supplied selectors. | Check exact scope/keys, then present actual alternatives if needed | Choose a business alternative only when needed |
| MLR.REFERENCE_INELIGIBLE | Native processing reports a specific applicable rule rejection | Native resource result; RESULT | The process reported that {resource} does not satisfy {native_rule}. | Functional owner explains the actual rule/result and correction | Review an actual functional correction if needed |
| MLR.VERIFICATION_UNAVAILABLE | An actually requested supported result read fails | Requested result identity; RESULT | The requested result identity could not be read: {runtime_reason}. | Report the actual scheduler/report result separately and diagnose the read | None—implementation owner handles the requested read |
| MLR.EXECUTION_UNSUPPORTED | Actual selected core/native route rejects job support | ESS handoff; GATE/RESULT | The selected execution service does not support this request: {runtime_reason}. | Implementation/core owner handles actual returned compatibility failure; no fallback | None—implementation owner resolves the runtime issue |
| MLR.REQUEST_CONFLICT | Actual accepted receipt/job/target conflicts | Request identity; RESULT | The receipt does not match the selected job or environment. | Reconcile actual acceptance and status before further action | None—implementation owner reconciles |
| MLR.PROCESS_UNSUCCESSFUL | Native terminal warning/error/resource exception | Parent/report/resource outcomes; RESULT | The process reported {native_status}; review its retained outcomes. | Review native report and successful/failed scope before a corrected approved attempt | Review an actual correction proposal if needed |
| MLR.PRIOR_OUTCOME_UNKNOWN | Actual submission response/receipt uncertain | Accepted attempt; RESULT | The prior request outcome is unknown; no replacement was submitted. | Use the supported core recovery path for the same attempt | None—implementation owner reconciles |

These are FSCR task codes, not Oracle error quotations. Retain actual native
messages separately. Consolidate observed independent causes into one report
and deduplicate an evidenced shared runtime cause, listing affected fields,
cases and actual checks. Do not turn a failed read into an invalid-input finding,
fabricated resource absence, or a new failed native rule.

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing/contradictory business choice or malformed payload | Correct the established input issue |
| catalog_or_metadata_mismatch | Actual task/job/target contract conflict | Reconcile exact native contract |
| auth_expired_or_invalid | Core reports rejected cached authentication | Core applies its documented recovery |
| authorization_or_privilege | Actual runtime permission failure | Diagnose returned evidence |
| transport_or_environment | Actual request/read failure or uncertain acceptance | Diagnose and reconcile |
| fusion_api_error | Native service rejects a request | Preserve actionable redacted response |
| process_timeout | Bounded core tracking ends before terminal result | Return actual state/identity and resume action |
| process_failed | Native terminal unsuccessful outcome | Inspect actual process/report/resource evidence |
| artifact_persistence | Required approval/receipt cannot persist | Preserve known state and reconcile |
| approval_blocker | Exact current runtime approval absent/mismatched | Use owning approval workflow after preparation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before runtime approval | Exact target/task/job, four normalized choices/defaults, broad native condition/removal/additional/provisioning effects, supplied business context and immutable request identity |
| Preparation result | PREPARED, NO_ACTION or established option/payload issues; no business success implied |
| Native result | Actual accepted request, terminal maintenance result, available native report/resource outcomes and observed index evidence as distinct claims |
| Requested identity result | Only the implemented returned identity fields and actual acquisition scope/error |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Authoring/preview | No scheduler submission to discover parameters or test shape; current core CLI has no validate-only option |
| Prior uncertainty | No automatic mutation retry or replacement request |
| Wrong route | No FBDI/FSM import, direct REST write, private Core call or invented CSV template |
| Submission preparation | No condition-population, worker-eligibility, calendar, pool, role or currency acquisition prerequisite; native processing owns those rules |
| Outcome reporting | No invented population, resource ID, successful read, native PASS or full-field result from an identity-only response |
| Secret handling | No credentials, tokens, authorization headers, private keys or protected payloads in reusable source/diagnostics |
