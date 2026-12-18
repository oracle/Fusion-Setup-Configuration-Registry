# Maintain Labor Resources Request and Result Reads

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLR.LOOKUPS | step | 40 | reference_lookup | resolved->MLR.DEPENDENCIES;not_required->MLR.DEPENDENCIES;invalid->MLR.ISSUES | MLR.ACTIONS | stop | Existing-request status or explicitly requested resource identity read; submission preparation itself needs no external lookup |

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_maintenance_request | Existing request, prior outcome or requested status review | Actual accepted request ID and exact target/job receipt | GET /ess/rest/scheduler/v1/requests/{requestId} | Request ID, job identity when returned, state/phase/cause, completion, errors and actual related request links | Delegate status acquisition to core.fusion-api.ess-job-submitter for the same accepted request; reconcile request/job/target with its acceptance receipt | Actual request status and reconciliation context; disclose missing returned status metadata without inventing it | A read error is a runtime acquisition error, not proof the request does not exist. A conflicting receipt is a separate request/target issue; do not resubmit |
| resolve_resource_identity | User requests an existing resource identity check or an observed result identifies a resource to inspect | PersonId, resource ID, exact resource name or email from the request/result context | GET /fscmRestApi/resources/11.13.18.05/projectEnterpriseResources?onlyData=true&limit=500 | ResourceId, PersonId, ResourceDisplayName, ResourceEmail, ResourceProjectPrimaryRole and pagination | Retrieve all applicable candidate pages and reconcile the supplied selectors to one distinct ResourceId; use a person relationship or stable identity, not display-name similarity alone | Only returned ResourceId, PersonId, ResourceDisplayName, ResourceEmail and ResourceProjectPrimaryRole; make no claim about fields not present in this response | Report zero identities only in the successfully read verified scope; report actual ambiguity or read failure separately. No identity-only read proves every requested resource effect |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| New submission preparation | No request-status, condition-population, worker-eligibility or reference acquisition is required merely to construct the four verified ESS arguments |
| Supplied condition context | Use it to describe intended impact when present; it is not a new job selector, a required export, or proof of current target population |
| Native condition processing | The ESS process applies enabled conditions, HCM eligibility and assigned attributes itself; the submission task does not add a separate population-reader gate |
| Existing request | Track the accepted ID through the core ESS workflow and selected target; no guessed ID or replacement submission |
| Resource identity read | Use core.fusion-api.rest-api-client through its declared read-only workflow and selected environment; report only the implemented identity fields |
| Pagination | Continue with returned offset + returned limit until hasMore is false; deduplicate by ResourceId and retain actual scope/principal |
| No requested read | Record not_required and continue preparation; do not manufacture a successful lookup result |
| Actual read error | Preserve the error and affected requested read; do not call the supplied business value invalid or infer absent resources/business effects |
| Runtime side effects | No direct REST submission, private Core invocation, browser substitution or implicit creation of related setup |

## Public References

- [Maintenance conditions, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/manage-maintenance-conditions-for-project-enterprise-labor.html)
- [HCM-person maintenance, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/set-up-conditions-and-import-hcm-person.html)
- [Enterprise resource identity read, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-projectenterpriseresources-get.html)
