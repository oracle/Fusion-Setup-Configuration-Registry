# Search Index ESS Request Tracking

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIDX.REFERENCES | step | 20 | reference_lookup | resolved->SIDX.DEPENDENCIES;not_requested->SIDX.DEPENDENCIES;error->SIDX.RETURN_ISSUES | SIDX.INPUT | stop | Inspect a supplied known request; no request lookup is required for fixed-request preparation |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| inspect_index_request | Resume, known parent-linked index request, or explicit reconciliation request | Exact returned index requestId, selected target and expected job-set identity | GET /ess/rest/scheduler/v1/requests/{requestId} through core.fusion-api.ess-job-submitter tracking workflow | Actual request identity, state/status, phase/cause, completion/error data and returned hierarchy references | Inspect the same positive requestId in the same target. Compare returned job identity when present; retain returned child identities rather than constructing IDs. A known-request status is not a global active-request inventory | Actual accepted/nonterminal/terminal/failed/timeout/unknown process outcome and available native diagnostics | Report an actual failed status request as SIDX.LOOKUP_UNAVAILABLE, not nonexistent job. A malformed actual response is SIDX.LOOKUP_INCOMPLETE. A verified missing request is SIDX.REQUEST_NOT_FOUND |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Known request | Use the ESS owner's tracking workflow for the retained request; reading its status does not approve or submit another job |
| Recovery discovery | Use the core owner's documented recent-job recovery capability only when explicitly requested and selected by the active workflow |
| No known request | Prepare the fixed parameterless request without adding currencies, person, calendar, pool, expenditure-type or search-freshness lookups |
| Existing automatic refresh | Inspect the index request returned by labor-resource maintenance; parent acceptance alone does not prove index completion |
| Actual read failure | Preserve returned native error/status and known request identity; do not infer request absence or invent a replacement submission |
| Public REST semantics | ESS endpoints are not ADF collections; do not add ADF q grammar or framework headers by analogy |
| Credentials and target | Delegate authentication, target binding and transport to the ESS owner; never retain tokens or use a different target's receipt |

## Optional Business Comparison

When the user requests a business comparison and supplies an authorized search
observation, report that observation separately from the ESS process result.
This is not an executable lookup, submission prerequisite or automatic follow-up.
Do not infer search-content freshness, resource eligibility or qualification
scores from scheduler success.

## Public Product References

- [Search suitability prerequisites, 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapem/prerequisites-for-searching-for-suitable-resources.html)
- [Submit the index job set, accessible 26B guidance](https://docs.oracle.com/en/cloud/saas/project-management/26b/fapfm/submit-the-maintain-project-resource-search-index-job-set.html)

The 26B guide lists phases as separate processes. Evaluate the actual deployed
hierarchy and returned component outcomes rather than inventing request IDs to
reproduce that historical checklist.
