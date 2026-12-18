# Employee matching lookup preflight

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_employee_matching_type | Before reading code inventory for a workbook or preflight | Selected Fusion environment and EXM_EMP_MATCH_RULE | GET /fscmRestApi/resources/11.13.18.05/standardLookups/EXM_EMP_MATCH_RULE with onlyData=true | LookupType, CustomizationLevel | Require one exact lookup and a recognized S, E, or U configuration level | Target level for workbook input and preflight | Block an unavailable lookup, mismatched type, or unknown level |
| read_employee_matching_codes | Generate an environment workbook or validate returned workbook rows before preview | Selected Fusion environment and fixed lookup type EXM_EMP_MATCH_RULE | GET /fscmRestApi/resources/11.13.18.05/standardLookups/EXM_EMP_MATCH_RULE/child/lookupCodes with onlyData=true and limit/offset paging | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive, Description, DisplaySequence, Tag | Read every page and match resulting LookupCode exactly. Include disabled and future or expired codes in the inventory because these identities can still collide. | Target existing codes for the workbook dropdown and code identity checks | An existing input must match once. A new input must match zero times in a complete successful inventory. Block duplicate, malformed, inaccessible or incomplete results. |

Use the selected workflow's shared Fusion REST client with REST-Framework-Version 9. Keep the collection bound to the selected environment and lookup type. Treat a failed read as unavailable. Fetch the inventory again for each preflight. Workbook reference cells provide guidance and carry no authority for validation.

The endpoints are documented in [Get a standard lookup](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-get.html) and [Get all lookup codes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html). See [Overview of Lookups](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/overview-of-lookups.html) for access and customization levels.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EMP_MATCH_LOOKUP | step | 3 | reference_lookup | success->EMP_MATCH_DEFAULTS | EMP_MATCH_DEPENDENCY | stop | Always |
