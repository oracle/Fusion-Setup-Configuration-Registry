# Corporate card submission policy reference lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_financial_business_units | Before rendering and again before preflight | Selected environment | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV | BusinessUnitId, BusinessUnitName, ActiveFlag | Fetch all pages. Resolve one active unit by uniquely normalized name | Exact destination name for dropdown and BuName serialization | Block and report the affected row or failed collection |
| resolve_age_limit_enforcement | Before rendering and again before preflight | EXM_ENABLE_AGE_LIMIT standard lookup | GET /fscmRestApi/resources/11.13.18.05/standardLookups/EXM_ENABLE_AGE_LIMIT/child/lookupCodes | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Resolve an enabled date-effective code or unique meaning. Recognized semantics are D, N and Y | Destination dropdown meanings and workbook policy intent | Block unavailable, unknown or ambiguous choice values |

Capture complete destination evidence through the shared REST client.
Bind preflight evidence to the exact current export and selected environment.
Refresh references on new intake and before candidate preparation. Workbook
reference cells serve data entry only. Do not interpret their edits as setup.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_LOOKUP | step | 3 | reference_lookup | success->CCSP_DEFAULT | CCSP_DEP | stop | Verify both complete fresh reference collections for the active target |
