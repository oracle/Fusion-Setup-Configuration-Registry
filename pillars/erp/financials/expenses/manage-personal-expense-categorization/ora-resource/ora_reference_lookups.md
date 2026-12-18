# Reference lookups

Use a read-only GET on `/fscmRestApi/resources/11.13.18.05/standardLookups/{LookupType}/child/lookupCodes`. Read `LookupCode`, `Meaning` and `EnabledFlag`, ordered by `LookupCode`, until `hasMore` is false. Resolve `ORA_EXM_MCC_CODES` and `EXM_CARD_EXPENSE_TYPE` by exact enabled type and code. Resolve the Personal flag against enabled `Y` and `N` values under `EXM_YES_NO`. Block incomplete, ambiguous, missing and disabled matches. Do not use workbook reference cells as proof of lookup membership. See [Oracle’s standard lookup codes API](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html).

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PE_LOOKUP | step | 3 | reference_lookup | success->PE_DEFAULT | PE_DEP | stop | Use a read-only GET on `/fscmRestApi/resources/11.13.18.05/standardLookups/{LookupType}/child/lookupCodes` |
