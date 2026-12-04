# Transfer Price Rule Reference Lookups

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Reference order | Resolve current calculation codes first; inspect the complete current-rule baseline next; resolve only the schedule required by the selected method for absent names |
| Live reads | Route every declared GET through core.fusion-api.rest-api-client with REST-Framework-Version 9. Use the selected environment and approved OAuth scope; never embed credentials |
| Pagination | Follow each collection independently until hasMore is false, including nested lookupCodes. Use returned next/child links on the same validated target when needed; never construct opaque item keys |
| Query values | Pass values through the client query arguments. Quote string expressions and escape embedded quotes according to the supported query grammar; do not concatenate untrusted URL fragments |
| Export context | Current data exports require explicit read-only scope, a terminal result, original package, task/target binding and complete members. A template, failed export or stale historical fixture is not current state |
| Read failure or ambiguity | Stop before packaging; distinguish failed access, missing evidence, zero matches, multiple matches and incompatible values |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_transfer_price_rule_codes | Before stored-code serialization | Explicit Type, Basis, resolved method and target current date | GET /fscmRestApi/resources/11.13.18.05/genericLookups; separately use q=LookupType='PJF_TP_RULE_TYPE_CODE', q=LookupType='PJF_TP_RULE_BASE_CODE', q=LookupType='PJF_TP_RULE_CALC_METHOD_CODE', expand=lookupCodes, onlyData=true and limit=100 | Parent LookupType/ViewApplicationId; child LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive; all paging metadata | Require one parent with ViewApplicationId 0 and one supported matching code/meaning enabled Y and active on the target current date. Types L/N; bases C/B/R; methods A/B/R. Labels are translated values, not arbitrary new codes | RuleTypeCode, MarkupCalcBaseCode, CalcMethodCode and the target labels | Stop on missing, disabled, expired, ambiguous or failed lookup; no guessed code |
| resolve_transfer_price_rate_schedule | Apply Rate Schedule only | Exact RateScheduleName and resolved RuleTypeCode | GET /fscmRestApi/resources/11.13.18.05/rateSchedules; q=RateScheduleName='<escaped exact name>', onlyData=true, limit=100, offset paging | RateScheduleId, RateScheduleName, ScheduleTypeCode, ProjectRatesSetId, ProjectRatesSetCode, CurrencyCode and paging metadata | Enumerate all returned matches and require exactly one exact name. Labor requires EMPLOYEE or JOB; Nonlabor requires NON-LABOR. Reject RESOURCE_CLASS, PROJECT_ROLE and arbitrary first matches. Reference data may come from any set | Exact RateScheduleName and verified type; ID stays in reference evidence, not CSV | Missing, multiple or incompatible results block; failed reads are not absence |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_transfer_price_rule_baseline | Before any create proposal | Complete current PJF_MANAGE_TRANSFER_PRICE_RULES data export from shared.setup-export.task-level-export; original ASM and PJF_TRANSFER_PRICE_RULE.csv; all ten intended normalized values | Bind task/target and terminal export result, inspect all rows and exact-match TpRuleName. Zero matches permits create validation. One match identical in all ten fields is a no-op. Compare percentages numerically and dates as calendar dates; keep text exact and distinguish actual blanks from literal null strings. A differing existing match is a change request, not a create | Name absence, no-op or conflict; baseline rows and digest for preservation/readback | Multiple matches or incomplete/failed evidence block. Never resubmit an existing rule |
| resolve_transfer_price_burden_schedule | Apply Burden Schedule only | Complete current standard header dataset from an explicitly authorized PJF_MANAGE_BURDEN_SCHEDULES data export, with original ASM and PJF_BURDEN_SCHEDULE.csv; exact IndSchName and verified target current date | Verify standard header ownership, not ORA_PROJECT_BURDEN_SCHEDULE_ACTUAL or other project-actual members. Require exactly one exact standard name; StartDateActive <= target current date and EndDateActive blank or >= that date. Use native IndSchName, IndRateScheduleType, StartDateActive and EndDateActive; schedules may come from any set. Hold if standard/global scope or dates cannot be established | Exact IndSchName, type and active-date evidence; no caller-supplied ID | Missing, ambiguous, inactive, project-specific or incomplete evidence blocks; do not create or compile a prerequisite |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTPR.REFERENCES | decision | 30 | reference_lookup | absent->PJFTPR.DEPENDENCIES;identical->PJFTPR.NOOP;issues->PJFTPR.ERROR | PJFTPR.DEFAULTS | stop | Resolve current codes, baseline and applicable schedule using the declared order |
