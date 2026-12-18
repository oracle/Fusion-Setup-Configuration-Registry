# Resource Management Options Reference Resolution

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRMIO.REFERENCES | step | 20 | reference_lookup | resolved->PRMIO.DEPENDENCIES;native->PRMIO.DEPENDENCIES;conflict->PRMIO.ISSUES | PRMIO.INPUT | stop | Requested code/meaning resolution through the supported standard lookup |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_option_domain | Actual-hours source, availability source or rejection reason needs current code/meaning resolution | ActHrsSrc => ORA_PJR_ACT_HRS_SRC; AvailabilityScoreSource => ORA_PJR_AVAILABILITY_SCORE_SRC; ResourceRejectReasonCode => ORA_PJR_RESOURCE_REJECT_REASON | GET /fscmRestApi/resources/11.13.18.05/standardLookups/{LookupType}/child/lookupCodes?onlyData=true&limit=500 | LookupCode, Meaning, Description, EnabledFlag, StartDateActive, EndDateActive and pagination | Use exact selected lookup type, all pages, distinct LookupCode and consistent code/meaning. Rejection reasons require EnabledFlag=Y and target date within start/end bounds, null end open-ended. Do not copy unrelated PFM task predicates | Canonical code to its same requested CSV column. When an existing source already provides a native code, preserve it and let native import validate membership | A complete verified contradictory or ambiguous result needs reconciliation; never choose first. If optional acquisition cannot resolve a supplied native code, retain that code without claiming lookup success. Meaning-only input still needs a unique native representation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Common lookup acquisition | Reuse the standard lookup read pattern through core.fusion-api.rest-api-client at the active workflow's declared read-only step; no task-local auth/transport or internal function call |
| Pagination | Follow returned offset + limit while hasMore=true; incomplete or nonadvancing pages cannot prove absence or uniqueness |
| Reuse | Fetch each applicable lookup type once per run/target/principal and reuse the returned values; never use a customer-specific static list |
| Supplied native code | Retain the explicit native representation and continue known static checks; native import remains authoritative for business eligibility beyond the completed reference checks |
| Meaning-only input | Resolve to one actual code through the supported lookup or obtain an explicit unambiguous source value; do not fabricate a code |
| Supplied verified state | Use existing target-bound source/before-state when available; no separate optional options-reader or feature-reader is required |
| Current-state export | Any separately requested Data Only acquisition remains with core.runbook/shared.setup-export.task-level-export; no browser, SQL or invented direct GET |
