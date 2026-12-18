# Source-bounded contracts

Public documentation reviewed against Oracle Financials 26D, the newest accessible
public release index during authoring. The next release's index and exact topic
were unavailable. Development-source review and exported schema do not establish
compatibility with every deployed release.

| Evidence | Supported claim | Boundary |
|---|---|---|
| [Mapping Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html) | Feed codes map to card expense types; program and expense-template assignments are separate setup steps | Business guidance, not a CSV import contract |
| [Get all standard lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-get.html) | Read-only type discovery and pagination | Live configured values must be refreshed |
| [Get all lookup codes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-standardlookups-lookuptype-child-lookupcodes-get.html) | Read-only codes and effective/enabled attributes | Not mutation authority |
| SRC-CODE-07, SRC-CODE-09 | Rule name/code precision 30, description 240, lookup validators and optional target code | Reviewed entity metadata; not live acceptance evidence |
| SRC-CODE-01 through SRC-CODE-06 | Setup UI field bindings, source type selection, default card type and mapping controls; source type is read-only on Edit | UI population does not prove import-side automatic child creation |
| SRC-CODE-11, SRC-CODE-12, SRC-CODE-14, SRC-CODE-21 | Import service VO chain, application short-name resolution, alternate-key matching and readXML import | Import routes remain exclusively owned by core Data Loader |
| SRC-CODE-15 through SRC-CODE-17, SRC-CODE-22, SRC-CODE-23 | Expenses-owned type domain; enabled/effective source-code validation and target card type selection | Current values and ownership require environment evidence |
| Exact-task template and current-data package metadata | Header order, parent-prefixed keys, child/translation members and node sequence | Retain actual exports privately; never ship baseline values |

Detailed source paths, source revision, backend/frontend excerpts, process IDs,
environment details and lookup captures belong in the authoring project's source
register. Portable evidence IDs retain traceability without publishing internal
URLs or repository-series locators.

Create builds the complete installed-language translation population and applies
each supplied Description to its selected language. Live Create reconciliations
verified this behavior for `EXM_FUEL_TYPE` and `EXM_MC_PRODUCT_CODE`. The
`EXM_MC_PRODUCT_CODE` default and existing mapping-target Update round trips
verified preservation of the original non-audit state. A separate round trip
verified an explicit-language Description update and its bounded inverse.
Physical deletion and end dating are outside workbook scope.
