# Target Utilization Reference Lookups

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TUP.LOOKUPS | step | 20 | reference_lookup | resolved->TUP.DEPENDENCIES;issues->TUP.RETURN_ISSUES | TUP.INPUT | stop | Supported job identity/date lookup when needed by the request |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_target_job | Job name/code translation or reference dates needed, or job suggestions requested | User job name/code/context; selected target and its current effective context | GET /hcmRestApi/resources/11.13.18.05/jobsLov?onlyData=true&limit=500 | JobId, JobCode, JobName, SetId, SetCode, SetName, ActiveStatus, EffectiveStartDate, EffectiveEndDate and complete paging metadata | Use target-current effective context, exact supplied selectors and all returned pages; deduplicate historical repeats by JobId and preserve one consistent current slice. Do not import rate-schedule active-status/exclusion rules. Same-name distinct JobIds remain ambiguous because the native override member carries no job-set column | Canonical JobName and same-slice EffectiveStartDate/EffectiveEndDate to the four-column member; retain JobId and set context only as reference evidence | Zero after verified complete scope is TUP.REF_NOT_FOUND, not invalid input. Multiple distinct identities are TUP.REF_AMBIGUOUS. An actual service/access/paging failure is reported separately from no-match; never select the first ID |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Supported acquisition selected | Use core.fusion-api.rest-api-client through its standard documented workflow and target configuration; do not import another task's Python helper |
| Business wording | Resolve the intended field and business identity, not merely a fuzzy text hit. Exact code/name reconciliation precedes serialization |
| Effective context | The source job selection is current-effective. Use the endpoint's current-effective context, or an explicitly selected supported effectiveDate; do not substitute override activation dates |
| Paging | Continue returned offset + returned limit until hasMore is false; failed, partial or nonadvancing pages cannot prove absence or uniqueness |
| Same-name jobs | Set/code context helps explain candidates but is not an extra native column. A name that still resolves to multiple current identities cannot be made safe by choosing a response row |
| Freshness and bulk | Reuse a completed collection only within the same validation run, target, identity and effective context; match every row separately |
| Actual acquisition failure | Consolidate the observed service/access/paging cause and retain supplied values; do not claim it proves reference absence or silently choose another job |

The common HCM jobs LOV contract is reusable; the date-only job-selection
predicate and no extra job-set import column are task-specific. Do not introduce
currencies, ledgers or project-role lookups: this percentage task has no such fields.

## Public References

- [HCM jobs LOV, current accessible guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-jobslov-get.html)
- [Manage Target Utilization Percentages, 26D implementation guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/getting-started-with-your-project-management-implementation.pdf)
- [Target precedence and scope, 26D Project Execution guide](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/implementing-project-execution-management.pdf)

The current unversioned HCM guide supplies the common read contract. The 26D
Project Management guides document target scope and precedence.
